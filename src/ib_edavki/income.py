"""Doh-Div and Doh-Obr rows (docs/spec/05-doh-div.md, 06-doh-obr.md)."""
from __future__ import annotations

import datetime as dt
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from decimal import Decimal

from . import actions as A
from .config import Config
from .instruments import Registry
from .ledger import Ledger
from .messages import Messages
from .model import CashRow, Inputs, Security
from .numbers import ZERO, div, money, plain, round_to
from .rates import RateMissing, RateTable
from .reference import Payer, Reference

TAX_COUNTRY_RE = re.compile(r" - ([A-Z]{2}) TAX\s*$")
MONTH_RE = re.compile(r"FOR ([A-Z]{3}-\d{4})")
KIND_SUFFIX_RE = re.compile(r"\s*\((Ordinary Dividend|Bonus Dividend|Limited Partnership|Return of Capital|"
                            r"Mixed Income|Reversal|Interest)\)\s*$", re.I)


@dataclass
class Part:
    """One source amount behind an income row (for the audit report)."""
    date: dt.date
    amount: Decimal
    tax: Decimal
    currency: str
    rate: Decimal | None
    rate_date: dt.date | None
    eur: Decimal
    tax_eur: Decimal
    account: str
    tids: tuple
    notes: list = field(default_factory=list)


@dataclass
class IncomeRow:
    date: dt.date
    payer: Payer
    type: str
    value: Decimal               # EUR, unrounded until merged
    tax: Decimal
    source_country: str
    relief: str = ""
    label: str = ""
    parts: list = field(default_factory=list)

    def key(self):
        return (self.date, self.payer.tax_number or self.payer.name, self.type, self.source_country)


def _base(desc: str) -> str:
    d = TAX_COUNTRY_RE.sub("", desc.strip())
    d = KIND_SUFFIX_RE.sub("", d)
    d = d.replace(" - REVERSAL", "").replace(" PAYMENT IN LIEU OF DIVIDEND", "")
    return d.strip()


def _tax_country(desc: str) -> str:
    m = TAX_COUNTRY_RE.search(desc)
    return m.group(1) if m else ""


class Converter:
    def __init__(self, rates: RateTable):
        self.rates = rates

    def __call__(self, amount: Decimal, currency: str, day: dt.date):
        if currency in ("EUR", ""):
            return amount, None, None
        r = self.rates.lookup(day, currency)
        return div(amount, r.value), r.value, r.date


def _finish(rows: list[IncomeRow], messages: Messages, form: str) -> list[IncomeRow]:
    """Merge rows with the same date/payer/type (DIV-21, OBR-21), round, drop zero rows, cap the tax."""
    merged: dict = {}
    for r in rows:
        k = r.key()
        if k in merged:
            m = merged[k]
            m.value += r.value
            m.tax += r.tax
            m.parts.extend(r.parts)
            if not m.relief:
                m.relief = r.relief
        else:
            merged[k] = r
    out = []
    code = "DIV-22" if form == "div" else "OBR-22"
    for r in merged.values():
        r.value = round_to(r.value, 2)
        r.tax = round_to(r.tax, 2)
        if r.value <= 0:
            continue
        if r.tax > r.value:
            messages.warn(code, f"{r.payer.name} {r.date}: tuji davek {money(r.tax)} EUR presega znesek "
                                f"{money(r.value)} EUR in je omejen na znesek.")
            r.tax = r.value
        if r.tax <= 0:
            r.relief = ""
        out.append(r)
    out.sort(key=lambda r: (r.date, r.payer.name, r.type))
    return out


class IncomeBuilder:
    def __init__(self, inputs: Inputs, config: Config, registry: Registry, actions: list[A.Action],
                 ledger: Ledger, rates: RateTable, reference: Reference, messages: Messages, year: int):
        self.inputs = inputs
        self.config = config
        self.reg = registry
        self.actions = actions
        self.ledger = ledger
        self.conv = Converter(rates)
        self.ref = reference
        self.messages = messages
        self.year = year
        self.interest_extra: list[IncomeRow] = []

    def _in_year(self, d: dt.date) -> bool:
        return d.year == self.year

    # ------------------------------------------------------------------ payers
    def company(self, sec: Security) -> Payer:
        for candidate in [sec] + self.reg.members(sec):
            p = self.ref.payer(candidate)
            if p is not None:
                return p
        country = sec.issuer_country or (sec.isin[:2] if len(sec.isin) == 12 and sec.isin[:2].isalpha()
                                         and sec.isin[:2] not in ("XS", "EU") else "")
        info = self.inputs.securities.get(sec.conid)
        inst = self.reg.get(sec)
        name = (info.description if info else "") or inst.description or sec.description or sec.symbol or sec.isin
        if not country and info is not None:
            country = info.issuer_country
        self.messages.warn("DIV-42", f"{sec.symbol or '?'} ({sec.isin or 'ISIN ni znan'}, conid {sec.conid or '?'}): "
                                     f"podatkov o izplačevalcu ni v priloženih podatkih; dodajte vnos [[company]] v "
                                     f"ib-edavki.toml (naziv, naslov, davčna številka, država).")
        return Payer(name=name, tax_number="", address=self.ref.country_name(country) if country else name,
                     country=country)

    def entity(self, account: str) -> Payer:
        code = self.inputs.entity_of(account) or self.config.accounts.get(account)
        p = self.ref.entity(code) if code else None
        if p is not None:
            return p
        if code:
            self.messages.warn("OBR-12", f"Račun {account}: entiteta {code} ni znana; v Doh-Obr je kot izplačevalec "
                                         f"vpisana oznaka entitete. Popravite naziv in naslov v eDavkih.")
            country = code.split("-")[-1][:2].upper()
            return Payer(name=code, tax_number="", address=code, country=country)
        self.messages.warn("OBR-12", f"Račun {account}: entiteta IB ni znana (manjka razdelek Account Information); "
                                     f"dodajte jo v [accounts] v ib-edavki.toml.")
        return Payer(name="Interactive Brokers", tax_number="", address="", country="IE")

    def issuer(self, sec: Security) -> Payer:
        country = sec.issuer_country or (sec.isin[:2] if sec.isin[:2].isalpha() else "")
        if sec.sub.lower() == "govt" or sec.category == "BILL":
            gov = self.ref.government(country)
            if gov is not None:
                return gov
        p = self.ref.payer(sec)
        if p is not None:
            return p
        name = sec.issuer or sec.description or sec.symbol
        return Payer(name=name, tax_number="", address=self.ref.country_name(country), country=country)

    # ------------------------------------------------------------------ dividends
    def dividends(self) -> list[IncomeRow]:
        """DIV-10: rows sharing an actionID form one payment group, whatever their date or account (IBKR
        books some withholding corrections months later, with the original actionID and a new date)."""
        groups: dict = {}
        order = []

        def group(key):
            if key not in groups:
                groups[key] = {"div": [], "tax": [], "stock": []}
                order.append(key)
            return groups[key]

        def akey(action_id):
            return ("A", action_id)

        for c in self.inputs.cash:
            if not c.security or c.ctype not in ("Dividends", "Payment In Lieu Of Dividends"):
                continue
            if c.security.category in ("CFD", "FXCFD"):
                if self._in_year(c.date):
                    self.interest_extra.append(self._simple_interest(c, "8", self.entity(c.account), "OBR-40"))
                continue
            if "RETURN OF CAPITAL" in c.description.upper():
                if c.amount > 0 and self._in_year(c.date):
                    inst = self.reg.get(c.security)
                    self.messages.incomplete("LED-63", f"{inst.display}: izplačilo '{c.description}' z dne {c.date} je "
                                                       f"vračilo kapitala; ni dividenda. Obravnavo določite ročno.")
                continue
            key = akey(c.action_id) if c.action_id else ("D", c.account, self.reg.get(c.security).id, c.date,
                                                         _base(c.description))
            group(key)["div"].append(c)
        for a in self.actions:
            if a.kind == A.STOCK_DIVIDEND:
                key = akey(a.action_id) if a.action_id else ("S", a.account, a.body, a.date)
                group(key)["stock"].append(a)
        for t in self.inputs.cash:
            if not (t.security and t.security.conid and t.ctype == "Withholding Tax"):
                continue
            if t.action_id and akey(t.action_id) in groups:
                groups[akey(t.action_id)]["tax"].append(t)
                continue
            if not self._in_year(t.date):
                continue
            inst_id = self.reg.get(t.security).id
            cands = [k for k in order if k[0] == "D" and k[1] == t.account and k[2] == inst_id and k[3] == t.date]
            match = [k for k in cands if k[4] == _base(t.description)]
            target = (match or cands or [None])[0]
            if target is None:
                target = akey(t.action_id) if t.action_id else ("T", t.account, inst_id, t.date, _base(t.description))
            group(target)["tax"].append(t)

        rows: list[IncomeRow] = []
        for key in order:
            g = groups[key]
            if not g["div"] and not g["stock"]:
                for t in g["tax"]:
                    if t.amount != 0 and self._in_year(t.date):
                        self.messages.warn("DIV-13", f"{t.security.symbol} ({t.security.isin}): davčni odtegljaj "
                                                     f"{plain(t.amount)} {t.currency} z dne {t.date} nima pripadajoče "
                                                     f"dividende v poročilih ('{t.description}').")
                continue
            day = self._group_date(g)
            if not self._in_year(day):
                for t in g["tax"]:
                    if self._in_year(t.date) and t.amount != 0:
                        self.messages.warn("DIV-16", f"{t.security.symbol} ({t.security.isin}): popravek tujega davka "
                                                     f"{plain(t.amount)} {t.currency}, knjižen {t.date}, se nanaša na "
                                                     f"dividendo z dne {day} in je upoštevan v napovedi za leto "
                                                     f"{day.year}. Če je ta že oddana, preverite, ali je potreben "
                                                     f"popravek.")
                continue
            row = self._dividend_row(g)
            if row is not None:
                rows.append(row)
        if self.inputs.statements:
            last = max((s.to_date for s in self.inputs.statements if s.to_date), default=None)
            if (last is None or last.year <= self.year) and rows:
                self.messages.warn("DIV-15", f"Med vhodnimi datotekami ni poročila za leto {self.year + 1}; popravki "
                                             f"tujega davka, ki jih IBKR knjiži naknadno, morda manjkajo.")
        for r in rows:
            if r.type == "7":
                self.interest_extra.append(r)
        out = _finish([r for r in rows if r.type != "7"], self.messages, "div")
        self._treaty_check(out)
        return out

    @staticmethod
    def _group_date(g) -> dt.date:
        if g["div"]:
            positive = [c.date for c in g["div"] if c.amount > 0]
            return min(positive) if positive else min(c.date for c in g["div"])
        return g["stock"][0].date

    def _dividend_row(self, g) -> IncomeRow | None:
        day = self._group_date(g)
        if g["div"]:
            sec = sorted(g["div"], key=lambda c: (c.amount <= 0, c.dt))[0].security
        else:
            leg = g["stock"][0].incoming[0] if g["stock"][0].incoming else g["stock"][0].legs[0]
            sec = leg.security
        inst = self.reg.get(sec)
        stock_is_dividend = self.config.options.stock_dividend == "dividend"
        tax_share = Decimal(1)
        if g["stock"] and not stock_is_dividend:
            tax_share = self._zero_cost_stock_dividend(g, day, inst)
            if tax_share is None:
                return None
        parts = []
        value = tax = ZERO
        try:
            amounts = [(c.amount, c.currency, c.account, c.tid, c.description) for c in g["div"]]
            for a in g["stock"] if stock_is_dividend else ():
                for leg in a.incoming:
                    amounts.append((leg.value, leg.security.currency, a.account, a.action_id, "LED-55 " + a.label()))
            gross_by_cur: dict = defaultdict(lambda: ZERO)
            for amt, cur, *_ in amounts:
                gross_by_cur[cur] += amt
            if sum(gross_by_cur.values(), ZERO) <= 0:
                return None
            for amt, cur, acct, tid, desc in amounts:
                eur, rate, rdate = self.conv(amt, cur, day)
                value += eur
                parts.append(Part(day, amt, ZERO, cur, rate, rdate, eur, ZERO, acct, (tid,),
                                  ["LED-55 dividenda v delnicah"] if desc.startswith("LED-55") else []))
            for t in g["tax"]:
                amount = -t.amount * tax_share
                eur, rate, rdate = self.conv(amount, t.currency, day)
                tax += eur
                parts.append(Part(day, ZERO, amount, t.currency, rate, rdate, ZERO, eur, t.account, (t.tid,),
                                  [] if tax_share == 1 else ["LED-55 sorazmerni del davka"]))
        except RateMissing as e:
            self.messages.incomplete("IN-42", f"{inst.display}: za {e.currency} na dan {e.day} ni tečaja Banke "
                                              f"Slovenije; dividenda ni v napovedi.")
            return None
        if tax < 0:
            self.messages.warn("DIV-12", f"{inst.display} {day}: vračila tujega davka presegajo odtegnjeni davek; "
                                         f"tuji davek je vpisan kot 0.")
            tax = ZERO
        countries = Counter(_tax_country(t.description) for t in g["tax"] if _tax_country(t.description))
        payer = self.company(sec)
        source = countries.most_common(1)[0][0] if countries else payer.country
        typ = "4" if inst.is_fund else "1"
        if inst.distribution == "interest":
            typ = "7"
        row = IncomeRow(day, payer, typ, value, tax, source, label=inst.display, parts=parts)
        if typ != "7":
            row.relief = self.ref.dividend_relief(source) if tax > 0 else ""
        else:
            row.relief = self.ref.interest_relief(source) if tax > 0 else ""
        return row

    def _zero_cost_stock_dividend(self, g, day: dt.date, inst) -> Decimal | None:
        """OQ-09b zero_cost: shares received as a dividend are not a dividend; they enter the ledger at cost 0
        and are taxed when sold. Withholding tax booked against the group is split pro rata between the cash
        part (still a dividend) and the stock part (not creditable). Returns the cash part's share of the tax,
        or None when the group has no cash part."""
        legs = [leg for a in g["stock"] for leg in a.incoming]
        stock_value = sum((leg.value or ZERO for leg in legs), ZERO)
        cash_value = sum((c.amount for c in g["div"]), ZERO)
        total = stock_value + max(cash_value, ZERO)
        share = div(max(cash_value, ZERO), total) if total > 0 else ZERO
        stock_tax = -sum((t.amount for t in g["tax"]), ZERO) * (1 - share)
        cur = legs[0].security.currency if legs else ""
        qty = sum((leg.quantity for leg in legs), ZERO)
        text = (f"{inst.display}: dividenda v delnicah z dne {day} ({plain(qty)} delnic, tržna vrednost "
                f"{money(stock_value)} {cur}) ni v Doh-Div; nove delnice imajo nabavno vrednost 0 in se obdavčijo "
                f"ob prodaji (OQ-09b).")
        if stock_tax > 0:
            text += f" Tuji davek {money(stock_tax)} {cur}, odtegnjen od nje, se v Sloveniji ne uveljavlja."
        text += (" Če je družba ponudila celotno izplačilo v denarju in ste izbrali delnice, gre verjetneje za "
                 "dividendo; v tem primeru nastavite stock_dividend = \"dividend\".")
        self.messages.warn("LED-55", text)
        return share if cash_value > 0 else None

    def _treaty_check(self, rows: list[IncomeRow]):
        for r in rows:
            treaty = self.ref.dividend_rate(r.source_country)
            if r.tax > 0 and treaty is not None and r.tax > r.value * treaty / 100 + Decimal("0.01"):
                self.messages.warn("DIV-14", f"{r.label} {r.date}: odtegnjeni tuji davek {money(r.tax)} EUR je višji od "
                                             f"{plain(treaty)} % po mednarodni pogodbi ({r.source_country}); FURS prizna "
                                             f"največ {plain(treaty)} %, presežek uveljavljajte v tujini.")

    # ------------------------------------------------------------------ interest
    def _simple_interest(self, c: CashRow, typ: str, payer: Payer, note: str) -> IncomeRow:
        try:
            eur, rate, rdate = self.conv(c.amount, c.currency, c.date)
        except RateMissing:
            self.messages.incomplete("IN-42", f"Obresti {c.description} z dne {c.date}: za {c.currency} ni tečaja "
                                              f"Banke Slovenije.")
            eur, rate, rdate = ZERO, None, None
        return IncomeRow(c.date, payer, typ, eur, ZERO, payer.country, label=c.description,
                         parts=[Part(c.date, c.amount, ZERO, c.currency, rate, rdate, eur, ZERO, c.account, (c.tid,),
                                     [note])])

    def interest(self) -> list[IncomeRow]:
        rows: list[IncomeRow] = []
        index = []   # (row, cash, kind, month)
        for c in self.inputs.cash:
            if not self._in_year(c.date) or c.amount <= 0:
                continue
            up = c.description.upper()
            kind = None
            if c.ctype == "Broker Interest Received" and not (c.security and c.security.category in ("CFD", "FXCFD")):
                kind = "syep" if "SYEP" in up else "credit"
            elif c.ctype == "Broker Fees" and ("SYEP" in up or "CYEP" in up):
                kind = "syep"
            elif c.ctype == "Broker Interest Received":
                kind = "cfd"
            if kind is not None:
                payer = self.entity(c.account)
                typ = "8" if kind == "cfd" else "4"
                row = self._simple_interest(c, typ, payer, "OBR-40" if kind == "cfd" else
                                            ("OBR-02" if kind == "syep" else "OBR-01"))
                rows.append(row)
                m = MONTH_RE.search(up)
                index.append((row, c, kind, m.group(1) if m else None))
            elif c.ctype == "Bond Interest Received" and c.security is not None:
                payer = self.issuer(c.security)
                rows.append(self._simple_interest(c, "2", payer, "OBR-03"))
        # withholding tax on interest (OBR-10)
        for t in self.inputs.cash:
            if t.ctype != "Withholding Tax" or (t.security and t.security.conid) or not self._in_year(t.date):
                continue
            up = t.description.upper()
            m = MONTH_RE.search(up)
            month = m.group(1) if m else None
            want = "credit" if "CREDIT INT" in up else None
            cands = [x for x in index if x[1].account == t.account and x[1].currency == t.currency]
            target = None
            if month:
                same = [x for x in cands if x[3] == month and (want is None or x[2] == want)]
                target = same[0] if same else None
            if target is None:
                earlier = [x for x in cands if x[1].date <= t.date and (want is None or x[2] == want)]
                target = max(earlier, key=lambda x: x[1].date) if earlier else None
            if target is None:
                self.messages.warn("OBR-11", f"Davčni odtegljaj '{t.description}' ({plain(t.amount)} {t.currency}, "
                                             f"{t.date}) ni povezan z nobenimi obrestmi v poročilih.")
                continue
            row, cash, _, _ = target
            try:
                eur, rate, rdate = self.conv(-t.amount, t.currency, cash.date)
            except RateMissing:
                continue
            row.tax += eur
            row.parts.append(Part(cash.date, ZERO, -t.amount, t.currency, rate, rdate, ZERO, eur, t.account, (t.tid,),
                                  ["OBR-10"]))
        # accrued interest paid on bond purchases (OBR-08)
        paid = [c for c in self.inputs.cash if c.ctype == "Bond Interest Paid" and self._in_year(c.date)]
        paid_conids = {c.security.conid for c in paid if c.security}
        for c in paid:
            sec = c.security
            self.messages.warn("OBR-08", f"{sec.symbol if sec else '?'}: ob nakupu obveznice dne {c.date} plačane "
                                         f"natečene obresti {plain(abs(c.amount))} {c.currency} niso odštete od kupona "
                                         f"(vprašanje OQ-31 je odprto); po potrebi popravite ročno.")
        for t in self.inputs.trades:
            if t.security.category == "BOND" and t.quantity > 0 and t.accrued != 0 and self._in_year(t.date) \
                    and t.security.conid not in paid_conids:
                self.messages.warn("OBR-08", f"{t.security.symbol}: ob nakupu obveznice dne {t.date} plačane natečene "
                                             f"obresti {plain(abs(t.accrued))} {t.security.currency} niso odštete od "
                                             f"kupona (vprašanje OQ-31 je odprto); po potrebi popravite ročno.")
        bonds = [t for t in self.inputs.trades if t.security.category == "BOND" and t.date.year <= self.year]
        coupons = [c for c in self.inputs.cash if c.ctype == "Bond Interest Received"]
        if bonds and not coupons:
            self.messages.warn("OBR-09", "Poročila vsebujejo obveznice, nimajo pa vrstic 'Bond Interest Received'; "
                                         "kuponi morda manjkajo. V Flex poizvedbi pod Cash Transactions izberite "
                                         "Bond Interest Received in Bond Interest Paid.")
        rows.extend(self._discount_interest())
        rows.extend(self.interest_extra)
        rows = _finish(rows, self.messages, "obr")
        for r in rows:
            if r.tax > 0:
                treaty = self.ref.interest_rate(r.payer.country)
                r.relief = r.relief or self.ref.interest_relief(r.payer.country)
                if treaty is not None and r.tax > r.value * treaty / 100 + Decimal("0.01"):
                    self.messages.warn("OBR-13", f"{r.payer.name} {r.date}: odtegnjeni tuji davek {money(r.tax)} EUR "
                                                 f"je višji od {plain(treaty)} % po mednarodni pogodbi "
                                                 f"({r.payer.country}); FURS prizna največ {plain(treaty)} %, "
                                                 f"presežek uveljavljajte pri tujem davčnem organu.")
        return rows

    def _discount_interest(self) -> list[IncomeRow]:
        """OBR-30: T-bills sold or redeemed in the year: redemption/sale amount minus purchase price."""
        out = []
        for d in self.ledger.bill_events:
            if d.instrument.category != "BILL" or not self._in_year(d.dt.date()) or d.incomplete:
                continue
            gain = sum(((d.unit - lot.unit) * take for lot, take in d.consumed), ZERO)
            sec = d.instrument.security
            if gain <= 0:
                self.messages.warn("OBR-30", f"{d.instrument.display}: odsvojitev dne {d.dt.date()} brez pozitivne "
                                             f"razlike; obresti ni.")
                continue
            try:
                eur, rate, rdate = self.conv(gain, d.currency, d.dt.date())
            except RateMissing:
                self.messages.incomplete("IN-42", f"{d.instrument.display}: ni tečaja za {d.currency} na dan "
                                                  f"{d.dt.date()}.")
                continue
            payer = self.issuer(sec)
            out.append(IncomeRow(d.dt.date(), payer, "8", eur, ZERO, payer.country, label=d.instrument.display,
                                 parts=[Part(d.dt.date(), gain, ZERO, d.currency, rate, rdate, eur, ZERO, d.account,
                                             d.tids, ["OBR-30 razlika do dospelosti"])]))
        return out
