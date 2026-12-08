"""Synthetic IBKR Activity Flex reports for tests.

`Book` simulates one IBKR account. Tests describe what happened (buy, sell, split, dividend,
option expiry, ...) and the book emits the rows IBKR would put in a Flex report: Trade rows with
IBKR-style per-account FIFO `Lot` rows, CorporateAction legs sharing an actionID, CashTransaction
rows, Transfers and OptionEAE rows. Row shapes follow real reports (see docs/research).

`Report` renders one Flex XML file from one or more statements (one statement per account).
"""
from __future__ import annotations

import datetime as dt
import itertools
from collections import deque
from dataclasses import dataclass, field, replace
from decimal import Decimal
from xml.sax.saxutils import quoteattr

# ----------------------------------------------------------------------------- numbers and dates


def dec(x) -> Decimal:
    return x if isinstance(x, Decimal) else Decimal(str(x))


def num(x) -> str:
    """Plain decimal as IBKR writes it: no exponent, no trailing zeros."""
    s = format(dec(x), "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def to_date(d) -> dt.date:
    if isinstance(d, dt.date):
        return d
    s = str(d).replace("-", "")
    return dt.date(int(s[0:4]), int(s[4:6]), int(s[6:8]))


def ymd(d) -> str:
    return to_date(d).strftime("%Y%m%d")


def iso(d) -> str:
    return to_date(d).isoformat()


MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def prev_month_label(d) -> str:
    d = to_date(d).replace(day=1) - dt.timedelta(days=1)
    return f"{MONTHS[d.month - 1]}-{d.year}"


def add_business_days(d, n) -> dt.date:
    d = to_date(d)
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def q4(x) -> Decimal:
    """IBKR books corporate-action quantities with 4 decimals."""
    d = dec(x).quantize(Decimal("0.0001"))
    return d.to_integral_value() if d == d.to_integral_value() else d.normalize()


def restate(lots, ratio) -> list:
    lots = list(lots)
    if not lots:
        return []
    total = q4(sum((l.qty for l in lots), Decimal(0)) * ratio)
    out = [Lot(q4(l.qty * ratio), l.tid, l.open_dt, l.unit_cost / ratio) for l in lots]
    out[-1].qty += total - sum((l.qty for l in out), Decimal(0))
    return out


# ----------------------------------------------------------------------------- id sequences

_tid = itertools.count(300_000_001)
_conid = itertools.count(800_001)
_order = itertools.count(5_000_001)
_action = itertools.count(140_000_001)
_isin = itertools.count(1)


def next_tid() -> str:
    return str(next(_tid))


def next_action() -> str:
    return str(next(_action))


def next_order() -> str:
    return str(next(_order))


# ----------------------------------------------------------------------------- instruments


@dataclass(frozen=True)
class Inst:
    symbol: str
    conid: str
    isin: str = ""
    cusip: str = ""
    description: str = ""
    category: str = "STK"
    sub: str = "COMMON"
    currency: str = "EUR"
    multiplier: str = "1"
    underlying: "Inst | None" = None
    strike: str = ""
    expiry: str = ""
    put_call: str = ""
    issuer_country: str = ""
    maturity: str = ""

    def attrs(self) -> dict:
        return {
            "currency": self.currency,
            "assetCategory": self.category,
            "subCategory": self.sub,
            "symbol": self.symbol,
            "description": self.description,
            "conid": self.conid,
            "securityID": self.isin,
            "securityIDType": "ISIN" if self.isin else "",
            "cusip": self.cusip,
            "isin": self.isin,
            "listingExchange": "NYSE",
            "underlyingConid": self.underlying.conid if self.underlying else "",
            "underlyingSymbol": self.underlying.symbol if self.underlying else "",
            "issuer": "",
            "issuerCountryCode": self.issuer_country,
            "multiplier": self.multiplier,
            "strike": self.strike,
            "expiry": self.expiry,
            "putCall": self.put_call,
            "principalAdjustFactor": "",
        }

    @property
    def value_factor(self) -> Decimal:
        """What one unit of quantity times price is worth (bonds are quoted in percent)."""
        if self.category in ("BOND", "BILL"):
            return Decimal("0.01")
        return dec(self.multiplier)


def fake_isin(country="US") -> str:
    return f"{country}{next(_isin):09d}0"


def stock(symbol, *, isin=None, country="US", currency="EUR", sub="COMMON", description=None,
          conid=None, cusip="", issuer_country="") -> Inst:
    return Inst(
        symbol=symbol,
        conid=conid or str(next(_conid)),
        isin=fake_isin(country) if isin is None else isin,
        cusip=cusip,
        description=description if description is not None else f"{symbol} CORP",
        currency=currency,
        sub=sub,
        issuer_country=issuer_country,
    )


def etf(symbol, **kw) -> Inst:
    kw.setdefault("description", f"{symbol} UCITS ETF")
    kw.setdefault("country", "IE")
    return stock(symbol, sub="ETF", **kw)


def fund(symbol, **kw) -> Inst:
    kw.setdefault("description", f"{symbol} FUND ACC")
    kw.setdefault("country", "LU")
    return replace(stock(symbol, **kw), category="FUND", sub="")


def option(under: Inst, expiry, strike, right, *, multiplier=100, currency=None) -> Inst:
    exp = to_date(expiry)
    strike_d = dec(strike)
    symbol = f"{under.symbol:<6}{exp:%y%m%d}{right}{int(strike_d * 1000):08d}"
    return Inst(
        symbol=symbol,
        conid=str(next(_conid)),
        description=f"{under.symbol} {exp:%d%b%y}".upper() + f" {num(strike_d)} {right}",
        category="OPT",
        sub=right,
        currency=currency or under.currency,
        multiplier=str(multiplier),
        underlying=under,
        strike=num(strike_d),
        expiry=ymd(exp),
        put_call=right,
    )


def future(root, expiry, *, multiplier, currency="USD", code="H6") -> Inst:
    exp = to_date(expiry)
    return Inst(
        symbol=f"{root}{code}",
        conid=str(next(_conid)),
        description=f"{root} {exp:%b%y}".upper(),
        category="FUT",
        sub="",
        currency=currency,
        multiplier=str(multiplier),
        expiry=ymd(exp),
        underlying=Inst(symbol=root, conid=str(next(_conid)), category="IND", sub=""),
    )


def future_option(fut: Inst, expiry, strike, right) -> Inst:
    o = option(fut.underlying or fut, expiry, strike, right, multiplier=fut.multiplier, currency=fut.currency)
    return replace(o, category="FOP", underlying=fut)


def cfd(under: Inst) -> Inst:
    return Inst(symbol=under.symbol + "n", conid=str(next(_conid)), description=f"{under.symbol} CFD",
                category="CFD", sub="", currency=under.currency, underlying=under)


def warrant(symbol, **kw) -> Inst:
    return replace(stock(symbol, **kw), category="WAR", sub="")


def structured(symbol, **kw) -> Inst:
    kw.setdefault("country", "DE")
    return replace(stock(symbol, **kw), category="IOPT", sub="")


def bond(symbol, *, isin=None, maturity, currency="USD", issuer_country="US", sub="Govt") -> Inst:
    return Inst(symbol=symbol, conid=str(next(_conid)), isin=isin or fake_isin(issuer_country),
                description=symbol, category="BOND", sub=sub, currency=currency,
                issuer_country=issuer_country, maturity=ymd(maturity))


def bill(cusip, *, isin=None, maturity, currency="USD", issuer_country="US") -> Inst:
    m = to_date(maturity)
    return Inst(symbol=cusip, conid=str(next(_conid)), isin=isin or fake_isin(issuer_country), cusip=cusip,
                description=f"B {m:%m/%d/%y}", category="BILL", sub="", currency=currency,
                issuer_country=issuer_country, maturity=ymd(m))


def fx(pair="EUR.USD") -> Inst:
    return Inst(symbol=pair, conid=str(next(_conid)), description=pair, category="CASH", sub="",
                currency=pair.split(".")[1])


# ----------------------------------------------------------------------------- rows


@dataclass
class Row:
    section: str
    tag: str
    attrs: dict
    year: int  # which yearly report IBKR puts the row in (year of reportDate)

    def xml(self) -> str:
        return "<%s %s/>" % (self.tag, " ".join(f"{k}={quoteattr(str(v))}" for k, v in self.attrs.items()))


@dataclass
class Lot:
    qty: Decimal          # signed: + long, - short
    tid: str              # opening transactionID ("" if not opened by a trade)
    open_dt: str          # YYYYMMDD;HHMMSS
    unit_cost: Decimal    # cost per unit of quantity (price * value_factor)


SECTION_ORDER = ["Trades", "OptionEAE", "CorporateActions", "Transfers", "CashTransactions"]


class Book:
    """One simulated IBKR account."""

    def __init__(self, account="U1000001", entity="IB-IE"):
        self.account = account
        self.entity = entity
        self.rows: list[Row] = []
        self.lots: dict[str, deque] = {}
        self.insts: dict[str, Inst] = {}

    # ---------------------------------------------------------------- positions
    def position(self, inst: Inst) -> Decimal:
        return sum((l.qty for l in self.lots.get(inst.conid, ())), Decimal(0))

    def _add(self, row: Row, inst: Inst | None = None) -> Row:
        self.rows.append(row)
        if inst is not None:
            self.insts[inst.conid] = inst
        return row

    # ---------------------------------------------------------------- trades
    def trade(self, inst: Inst, date, qty, price, *, time="100000", order=None, oc=None, notes="",
              ttype="ExchTrade", commission="-1", lots=True, accrued="0", exchange=None) -> Row:
        qty, price = dec(qty), dec(price)
        vf = inst.value_factor
        tid = next_tid()
        d = ymd(date)
        dtime = f"{d};{time}"
        book_lots = self.lots.setdefault(inst.conid, deque())
        pos = self.position(inst)
        closing: list[tuple[Lot, Decimal]] = []
        remaining = qty
        if pos and (pos > 0) != (qty > 0):
            left = min(abs(qty), abs(pos))
            remaining = qty + left if qty < 0 else qty - left
            while left > 0:
                lot = book_lots[0]
                take = min(abs(lot.qty), left)
                signed = take if lot.qty > 0 else -take
                closing.append((lot, signed))
                lot.qty -= signed
                if lot.qty == 0:
                    book_lots.popleft()
                left -= take
        if oc is None:
            oc = "C;O" if closing and remaining else ("C" if closing else "O")
        if remaining:
            book_lots.append(Lot(remaining, tid, dtime, price * vf))
        proceeds = -qty * price * vf
        commission = dec(commission)
        closed_cost = sum((s * l.unit_cost for l, s in closing), Decimal(0))
        closed_qty = -sum((s for _, s in closing), Decimal(0))
        realized = closed_qty * price * vf - (-closed_cost) if closing else Decimal(0)
        attrs = {
            "accountId": self.account,
            **inst.attrs(),
            "tradeID": next_tid(),
            "transactionID": tid,
            "reportDate": d,
            "dateTime": dtime,
            "tradeDate": d,
            "settleDateTarget": ymd(add_business_days(d, 1 if inst.category in ("STK", "OPT") else 2)),
            "transactionType": ttype,
            "exchange": exchange or ("--" if ttype == "BookTrade" else "NYSE"),
            "quantity": num(qty),
            "tradePrice": num(price),
            "tradeMoney": num(qty * price * vf),
            "proceeds": num(proceeds),
            "taxes": "0",
            "ibCommission": num(commission),
            "ibCommissionCurrency": inst.currency,
            "netCash": num(proceeds + commission),
            "closePrice": num(price),
            "openCloseIndicator": oc,
            "notes": notes,
            "cost": num(-proceeds) if not closing else num(-closed_cost),
            "fifoPnlRealized": num(realized),
            "buySell": "BUY" if qty > 0 else "SELL",
            "ibOrderID": next_order() if order is None else order,
            "ibExecID": f"0000e0d5.{tid}.01.01",
            "levelOfDetail": "EXECUTION",
            "origTradeID": "",
            "openDateTime": "",
            "holdingPeriodDateTime": "",
            "orderType": "LMT" if ttype == "ExchTrade" else "",
            "accruedInt": num(accrued),
        }
        row = self._add(Row("Trades", "Trade", attrs, to_date(d).year), inst)
        if lots:
            for lot, signed in closing:
                la = dict(attrs)
                la.update({
                    "transactionID": lot.tid,
                    "openDateTime": lot.open_dt,
                    "holdingPeriodDateTime": lot.open_dt,
                    "quantity": num(signed),
                    "levelOfDetail": "CLOSED_LOT",
                    "notes": "ST",
                    "openCloseIndicator": "C",
                    "cost": num(signed * lot.unit_cost),
                    "tradePrice": num(lot.unit_cost / vf),
                    "tradeID": "", "ibOrderID": "", "ibExecID": "", "transactionType": "", "proceeds": "",
                    "ibCommission": "", "netCash": "", "settleDateTarget": "", "orderType": "", "tradeMoney": "",
                    "fifoPnlRealized": "",
                })
                self._add(Row("Trades", "Lot", la, to_date(d).year))
        return row

    def lot_row(self, closing: Row, opening: Row | None, qty, *, open_dt=None, unit_cost=None) -> Row:
        """Append a hand-made Lot row under `closing` (for IBKR matching that differs from FIFO, or
        lots whose opening trade is unknown). Does not change the simulated positions."""
        a = dict(closing.attrs)
        price = dec(opening.attrs["tradePrice"]) if opening is not None else dec(unit_cost or 0)
        vf = dec(a["multiplier"]) if a["assetCategory"] not in ("BOND", "BILL") else Decimal("0.01")
        a.update({
            "transactionID": opening.attrs["transactionID"] if opening is not None else "",
            "openDateTime": open_dt or opening.attrs["dateTime"],
            "holdingPeriodDateTime": open_dt or opening.attrs["dateTime"],
            "quantity": num(qty), "levelOfDetail": "CLOSED_LOT", "notes": "ST", "openCloseIndicator": "C",
            "cost": num(dec(qty) * price * vf), "tradePrice": num(price), "tradeID": "", "ibOrderID": "",
            "ibExecID": "", "transactionType": "", "proceeds": "", "ibCommission": "", "netCash": "",
            "settleDateTarget": "", "orderType": "", "tradeMoney": "", "fifoPnlRealized": "",
        })
        row = Row("Trades", "Lot", a, closing.year)
        pos = self.rows.index(closing) + 1
        while pos < len(self.rows) and self.rows[pos].tag == "Lot":
            pos += 1
        self.rows.insert(pos, row)
        return row

    def cancel(self, trade: Row, date=None) -> Row:
        """IBKR trade cancellation: an opposite row with notes 'Ca' pointing at the original tradeID."""
        a = dict(trade.attrs)
        qty = -dec(a["quantity"])
        d = ymd(date or a["tradeDate"])
        a.update({"quantity": num(qty), "proceeds": num(-dec(a["proceeds"])), "netCash": num(-dec(a["netCash"])),
                  "notes": "Ca", "transactionType": "TradeCancel", "origTradeID": a["tradeID"], "tradeID": next_tid(),
                  "transactionID": next_tid(), "buySell": ("BUY" if qty > 0 else "SELL") + " (Ca.)",
                  "reportDate": d})
        inst = self.insts[a["conid"]]
        lots = self.lots.get(inst.conid, deque())
        for lot in list(lots):
            if lot.tid == trade.attrs["transactionID"]:
                lots.remove(lot)
        return self._add(Row("Trades", "Trade", a, to_date(d).year))

    def raw_trade_row(self, tag, base: Row, **changes) -> Row:
        """Add a non-execution row (Order, SymbolSummary, ...) derived from an execution row."""
        a = dict(base.attrs)
        a.update(changes)
        return self._add(Row("Trades", tag, a, base.year))

    def buy(self, inst, date, qty, price, **kw) -> Row:
        return self.trade(inst, date, abs(dec(qty)), price, **kw)

    def sell(self, inst, date, qty, price, **kw) -> Row:
        return self.trade(inst, date, -abs(dec(qty)), price, **kw)

    # ---------------------------------------------------------------- corporate actions
    def _ca(self, inst, date, ctype, desc, qty, *, action, proceeds="0", value="0", time="202500",
            report_date=None) -> Row:
        d = ymd(date)
        qty = q4(qty)
        rd = ymd(report_date or add_business_days(d, 1))
        attrs = {
            "accountId": self.account,
            **inst.attrs(),
            "reportDate": rd,
            "dateTime": f"{d};{time}" if time else d,
            "actionDescription": desc,
            "description": desc,
            "amount": num(-dec(proceeds)),
            "proceeds": num(proceeds),
            "value": num(value),
            "quantity": num(qty),
            "fifoPnlRealized": "0",
            "mtmPnl": "0",
            "code": "",
            "type": ctype,
            "transactionID": next_tid(),
            "actionID": action,
            "levelOfDetail": "DETAIL",
        }
        return self._add(Row("CorporateActions", "CorporateAction", attrs, to_date(rd).year), inst)

    @staticmethod
    def _src(inst: Inst) -> str:
        return f"{inst.symbol}({inst.isin or inst.conid})"

    @staticmethod
    def _tail(inst: Inst) -> str:
        return f"({inst.symbol}, {inst.description}, {inst.isin})"

    def _move_lots(self, old: Inst, new: Inst, ratio=Decimal(1)):
        moved = self.lots.pop(old.conid, deque())
        target = self.lots.setdefault(new.conid, deque())
        for lot in restate(moved, ratio):
            target.append(lot)

    def split(self, inst: Inst, date, new, old, *, new_inst: Inst | None = None, action=None, ctype=None,
              desc_override=None) -> list[Row]:
        """IBKR 'SPLIT <new> FOR <old>'. Without new_inst the conid stays (one row adding shares);
        with new_inst the old line is renamed SYMBOL.OLD and two legs are booked."""
        ratio = dec(new) / dec(old)
        pos = self.position(inst)
        action = action or next_action()
        ctype = ctype or ("FS" if ratio > 1 else "RS")
        core = desc_override or f"{self._src(inst)} SPLIT {new} FOR {old} "
        if new_inst is None:
            row = self._ca(inst, date, ctype, core + self._tail(inst), q4(pos * ratio) - pos, action=action)
            self.lots[inst.conid] = deque(restate(self.lots.get(inst.conid, ()), ratio))
            return [row]
        old_leg = replace(inst, symbol=inst.symbol + ".OLD")
        r1 = self._ca(new_inst, date, ctype, core + self._tail(new_inst), pos * ratio, action=action)
        r2 = self._ca(old_leg, date, ctype, core + self._tail(old_leg), -pos, action=action)
        self._move_lots(inst, new_inst, ratio)
        return [r1, r2]

    def isin_change(self, old: Inst, new: Inst, date, *, action=None) -> list[Row]:
        pos = self.position(old)
        action = action or next_action()
        core = f"{self._src(old)} CUSIP/ISIN CHANGE TO ({new.isin}) "
        old_leg = replace(old, symbol=old.symbol + ".OLD")
        r1 = self._ca(new, date, "IC", core + self._tail(new), pos, action=action)
        r2 = self._ca(old_leg, date, "IC", core + self._tail(old_leg), -pos, action=action)
        self._move_lots(old, new)
        return [r1, r2]

    def tender_round_trip(self, inst: Inst, date_out, date_back) -> list[Row]:
        tmp = replace(inst, symbol=inst.symbol + ".TEN", conid=str(next(_conid)), sub="TENDER",
                      description=inst.description + " - TENDER", isin=fake_isin())
        pos = self.position(inst)
        core = f"{self._src(inst)} TENDERED TO {tmp.isin} 1 FOR 1 "
        a1, a2 = next_action(), next_action()
        rows = [self._ca(inst, date_out, "TO", core + self._tail(inst), -pos, action=a1, time="194500"),
                self._ca(tmp, date_out, "TO", core + self._tail(tmp), pos, action=a1, time="194500")]
        self._move_lots(inst, tmp)
        rows += [self._ca(inst, date_back, "TO", core + self._tail(inst), pos, action=a2, time="194500"),
                 self._ca(tmp, date_back, "TO", core + self._tail(tmp), -pos, action=a2, time="194500")]
        self._move_lots(tmp, inst)
        return rows

    def spinoff(self, parent: Inst, child: Inst, date, new, old, *, legs=1) -> list[Row]:
        """'SPINOFF  <new> FOR <old>': child shares arrive; IBKR carries the parent's open dates to the
        child lots and leaves their transactionID empty."""
        pos = self.position(parent)
        qty = pos * dec(new) / dec(old)
        action = next_action()
        desc = f"{self._src(parent)} SPINOFF  {new} FOR {old} {self._tail(child)}"
        rows = []
        part = qty / legs
        for _ in range(legs):
            rows.append(self._ca(child, date, "SO", desc, part, action=action))
        target = self.lots.setdefault(child.conid, deque())
        for lot in self.lots.get(parent.conid, ()):
            target.append(Lot(lot.qty * dec(new) / dec(old), "", lot.open_dt, lot.unit_cost * Decimal("0.1")))
        return rows

    def stock_dividend(self, inst: Inst, date, new, old, *, value, tax=None, ctype="HI", action=None) -> list[Row]:
        pos = self.position(inst)
        qty = pos * dec(new) / dec(old)
        action = action or next_action()
        core = f"{inst.symbol} ({inst.isin}) STOCK DIVIDEND {inst.isin} {new} FOR {old}"
        rows = [self._ca(inst, date, ctype, f"{core} {self._tail(inst)}", qty, action=action, value=value,
                         time="202000")]
        self.lots.setdefault(inst.conid, deque()).append(Lot(qty, "", f"{ymd(date)};202000", dec(value) / qty))
        if tax is not None:
            rows.append(self._cash("Withholding Tax", date, -dec(tax), inst=inst, desc=f"{core} - US TAX",
                                   action=action))
        return rows

    def cash_merger(self, inst: Inst, date, price, *, kind="Acquisition") -> Row:
        pos = self.position(inst)
        desc = f"{self._src(inst)} MERGED({kind}) FOR {inst.currency} {num(price)} PER SHARE {self._tail(inst)}"
        row = self._ca(inst, date, "TC", desc, -pos, action=next_action(), proceeds=pos * dec(price),
                       value=-pos * dec(price))
        self.lots.pop(inst.conid, None)
        return row

    def stock_merger(self, old: Inst, new: Inst, date, a, b, *, new_price) -> list[Row]:
        pos = self.position(old)
        qty = pos * dec(a) / dec(b)
        value = qty * dec(new_price)
        action = next_action()
        core = f"{self._src(old)} MERGED(Acquisition) WITH {new.isin} {a} FOR {b} "
        rows = [self._ca(old, date, "TC", core + self._tail(old), -pos, action=action, value=-value),
                self._ca(new, date, "TC", core + self._tail(new), qty, action=action, value=value)]
        self._move_lots(old, new, dec(a) / dec(b))
        return rows

    def cash_and_stock_merger(self, old: Inst, new: Inst, date, a, b, *, cash, new_price) -> list[Row]:
        pos = self.position(old)
        qty = pos * dec(a) / dec(b)
        action = next_action()
        core = (f"{self._src(old)} CASH and STOCK MERGER (Acquisition) {new.isin} {a} FOR {b} AND "
                f"{old.currency} {num(cash)} ")
        rows = [self._ca(old, date, "TC", core + self._tail(old), -pos, action=action, proceeds=pos * dec(cash),
                         value=-(qty * dec(new_price))),
                self._ca(new, date, "TC", core + self._tail(new), qty, action=action, value=qty * dec(new_price))]
        self._move_lots(old, new, dec(a) / dec(b))
        return rows

    def rights_issue(self, parent: Inst, rights: Inst, date, new, old) -> Row:
        pos = self.position(parent)
        qty = pos * dec(new) / dec(old)
        desc = f"{self._src(parent)} SUBSCRIBABLE RIGHTS ISSUE  {new} FOR {old} {self._tail(rights)}"
        row = self._ca(rights, date, "RI", desc, qty, action=next_action())
        self.lots.setdefault(rights.conid, deque()).append(Lot(qty, "", f"{ymd(date)};202500", Decimal(0)))
        return row

    def subscribe_rights(self, rights: Inst, shares: Inst, date, price) -> list[Row]:
        pos = self.position(rights)
        action = next_action()
        core = f"{self._src(rights)} SUBSCRIBES TO ({shares.isin}) 1 FOR 1 "
        rows = [self._ca(rights, date, "SR", core + self._tail(rights), -pos, action=action),
                self._ca(shares, date, "SR", core + self._tail(shares), pos, action=action,
                         proceeds=-pos * dec(price))]
        self.lots.pop(rights.conid, None)
        self.lots.setdefault(shares.conid, deque()).append(Lot(pos, "", f"{ymd(date)};202500", dec(price)))
        return rows

    def delist(self, inst: Inst, date) -> Row:
        pos = self.position(inst)
        row = self._ca(inst, date, "DW", f"({inst.isin}) DELISTED {self._tail(inst)}", -pos, action=next_action())
        self.lots.pop(inst.conid, None)
        return row

    def other_action(self, inst: Inst, date, ctype="GV", text="GENERIC VOLUNTARY ELECTION", qty="0") -> Row:
        return self._ca(inst, date, ctype, f"{self._src(inst)} {text} {self._tail(inst)}", qty,
                        action=next_action())

    def bill_maturity(self, inst: Inst, date) -> Row:
        pos = self.position(inst)
        desc = f"({inst.isin}) TBILL MATURITY ({inst.cusip}, {inst.description}, {inst.isin})"
        cost = sum((l.qty * l.unit_cost for l in self.lots.get(inst.conid, ())), Decimal(0))
        row = self._ca(inst, date, "TM", desc, -pos, action=next_action(), proceeds=pos, value="0")
        row.attrs["fifoPnlRealized"] = num(pos - cost)
        self.lots.pop(inst.conid, None)
        return row

    def bond_maturity(self, inst: Inst, date, price_pct="100") -> Row:
        pos = self.position(inst)
        desc = f"({inst.isin}) BOND MATURITY FOR {inst.currency} {num(dec(price_pct) / 100)} PER BOND {self._tail(inst)}"
        row = self._ca(inst, date, "BM", desc, -pos, action=next_action(), proceeds=pos * dec(price_pct) / 100)
        self.lots.pop(inst.conid, None)
        return row

    # ---------------------------------------------------------------- transfers
    def _transfer(self, inst, date, qty, *, ttype, direction, company="--", account="", position_amount="0") -> Row:
        d = ymd(date)
        attrs = {
            "accountId": self.account, **inst.attrs(), "reportDate": d, "date": d, "dateTime": f"{d};120000",
            "settleDate": d, "type": ttype, "direction": direction, "company": company, "account": account,
            "accountName": "", "deliveringBroker": "", "quantity": num(qty), "transferPrice": "0",
            "positionAmount": num(position_amount), "positionAmountInBase": num(position_amount), "pnlAmount": "0",
            "pnlAmountInBase": "0", "cashTransfer": "0", "code": "", "transactionID": next_tid(),
            "levelOfDetail": "TRANSFER",
        }
        return self._add(Row("Transfers", "Transfer", attrs, to_date(d).year), inst)

    def transfer_in(self, inst, date, qty, *, ttype="ACATS", company="Other Broker LLC", open_dt=None,
                    unit_cost="0") -> Row:
        self.lots.setdefault(inst.conid, deque()).append(
            Lot(dec(qty), "", open_dt or f"{ymd(date)};120000", dec(unit_cost)))
        return self._transfer(inst, date, dec(qty), ttype=ttype, direction="IN", company=company)

    def transfer_out(self, inst, date, qty, *, ttype="ACATS", company="Other Broker LLC") -> Row:
        left = dec(qty)
        lots = self.lots.get(inst.conid, deque())
        while left > 0 and lots:
            take = min(lots[0].qty, left)
            lots[0].qty -= take
            left -= take
            if lots[0].qty == 0:
                lots.popleft()
        return self._transfer(inst, date, -dec(qty), ttype=ttype, direction="OUT", company=company)

    def internal_transfer(self, other: "Book", inst, date, qty) -> list[Row]:
        """Move shares to another account of the same person; lots keep their ids and dates."""
        rows = [self._transfer(inst, date, -dec(qty), ttype="INTERNAL", direction="OUT", account=other.account)]
        left = dec(qty)
        src = self.lots.get(inst.conid, deque())
        dst = other.lots.setdefault(inst.conid, deque())
        while left > 0 and src:
            take = min(src[0].qty, left)
            dst.append(Lot(take, src[0].tid, src[0].open_dt, src[0].unit_cost))
            src[0].qty -= take
            left -= take
            if src[0].qty == 0:
                src.popleft()
        rows.append(other._transfer(inst, date, dec(qty), ttype="INTERNAL", direction="IN", account=self.account))
        return rows

    def migrate_to(self, other: "Book"):
        """IBKR entity migration: all lots move to the new account, keeping ids and open dates.
        No rows are produced (as in the real reports, which have no Transfers section)."""
        for conid, lots in self.lots.items():
            dst = other.lots.setdefault(conid, deque())
            dst.extend(Lot(l.qty, l.tid, l.open_dt, l.unit_cost) for l in lots)
            if conid in self.insts:
                other.insts[conid] = self.insts[conid]
        self.lots = {}

    # ---------------------------------------------------------------- options life cycle
    def _eae(self, inst, date, ttype, qty, price="0", proceeds="0", trade_id="") -> Row:
        d = ymd(date)
        attrs = {"accountId": self.account, **inst.attrs(), "date": d, "transactionType": ttype,
                 "quantity": num(qty), "tradePrice": num(price), "markPrice": "0", "proceeds": num(proceeds),
                 "commisionsAndTax": "0", "costBasis": "0", "realizedPnl": "0", "fxPnl": "0", "mtmPnl": "0",
                 "tradeID": trade_id}
        return self._add(Row("OptionEAE", "OptionEAE", attrs, to_date(d).year), inst)

    def expire(self, opt: Inst, date) -> Row:
        pos = self.position(opt)
        row = self.trade(opt, date, -pos, 0, time="162000", ttype="BookTrade", notes="Ep", commission=0, order="")
        self._eae(opt, date, "Expiration", -pos, trade_id=row.attrs["tradeID"])
        return row

    def exercise(self, opt: Inst, date, *, cash_settlement=None) -> list[Row]:
        pos = self.position(opt)
        rows = [self.trade(opt, date, -pos, 0, time="162000", ttype="BookTrade", notes="Ex", commission=0, order="")]
        self._eae(opt, date, "Exercise", -pos, trade_id=rows[0].attrs["tradeID"])
        if cash_settlement is not None:
            self._eae(opt, date, "Cash Settlement", 0, proceeds=cash_settlement)
            return rows
        shares = pos * dec(opt.multiplier)
        signed = shares if opt.put_call == "C" else -shares
        rows.append(self.trade(opt.underlying, date, signed, opt.strike, time="162000", ttype="BookTrade",
                               notes="Ex", commission=0, order=""))
        self._eae(opt.underlying, date, "Buy" if signed > 0 else "Sell", signed, price=opt.strike,
                  trade_id=rows[1].attrs["tradeID"])
        return rows

    def assign(self, opt: Inst, date) -> list[Row]:
        pos = self.position(opt)  # negative
        rows = [self.trade(opt, date, -pos, 0, time="162000", ttype="BookTrade", notes="A", commission=0, order="")]
        self._eae(opt, date, "Assignment", -pos, trade_id=rows[0].attrs["tradeID"])
        shares = -pos * dec(opt.multiplier)
        signed = -shares if opt.put_call == "C" else shares
        rows.append(self.trade(opt.underlying, date, signed, opt.strike, time="162000", ttype="BookTrade",
                               notes="A", commission=0, order=""))
        self._eae(opt.underlying, date, "Buy" if signed > 0 else "Sell", signed, price=opt.strike,
                  trade_id=rows[1].attrs["tradeID"])
        return rows

    # ---------------------------------------------------------------- cash
    def _cash(self, ctype, date, amount, *, inst=None, currency=None, desc="", action="", report_date=None,
              time="202000", date_only=False, tid=None) -> Row:
        d = ymd(date)
        rd = ymd(report_date) if report_date else d
        ident = inst.attrs() if inst else {
            "currency": currency or "EUR", "assetCategory": "", "subCategory": "", "symbol": "", "description": "",
            "conid": "", "securityID": "", "securityIDType": "", "cusip": "", "isin": "", "listingExchange": "",
            "underlyingConid": "", "underlyingSymbol": "", "issuer": "", "issuerCountryCode": "", "multiplier": "0",
            "strike": "", "expiry": "", "putCall": "", "principalAdjustFactor": ""}
        if currency:
            ident = dict(ident, currency=currency)
        attrs = {"accountId": self.account, **ident, "description": desc,
                 "dateTime": d if date_only else f"{d};{time}", "settleDate": d, "reportDate": rd,
                 "amount": num(amount), "type": ctype, "tradeID": "", "code": "",
                 "transactionID": next_tid() if tid is None else tid, "actionID": action,
                 "levelOfDetail": "DETAIL", "exDate": ""}
        return self._add(Row("CashTransactions", "CashTransaction", attrs, to_date(rd).year), inst)

    def dividend(self, inst: Inst, date, amount, *, tax=None, tax_country="US", per_share="0.24", action=None,
                 kind="Ordinary Dividend", currency=None, report_date=None, use_action=True) -> str:
        action = action or next_action()
        ccy = currency or inst.currency
        base = f"{inst.symbol}({inst.isin}) CASH DIVIDEND {ccy} {per_share} PER SHARE"
        self._cash("Dividends", date, amount, inst=inst, currency=ccy, desc=f"{base} ({kind})",
                   action=action if use_action else "", report_date=report_date)
        if tax is not None:
            self._cash("Withholding Tax", date, -dec(tax), inst=inst, currency=ccy,
                       desc=f"{base} - {tax_country} TAX", action=action if use_action else "",
                       report_date=report_date)
        return action

    def dividend_reversal(self, inst: Inst, date, amount, *, action, per_share="0.24", report_date=None) -> Row:
        base = f"{inst.symbol}({inst.isin}) CASH DIVIDEND {inst.currency} {per_share} PER SHARE"
        return self._cash("Dividends", date, -abs(dec(amount)), inst=inst, desc=f"{base} - REVERSAL (Ordinary Dividend)",
                          action=action, report_date=report_date)

    def withholding(self, inst: Inst, date, amount, *, action="", country="US", per_share="0.24", report_date=None,
                    pil=False) -> Row:
        """amount is signed as IBKR books it: negative = tax withheld, positive = refund."""
        base = (f"{inst.symbol}({inst.isin}) PAYMENT IN LIEU OF DIVIDEND" if pil else
                f"{inst.symbol}({inst.isin}) CASH DIVIDEND {inst.currency} {per_share} PER SHARE")
        return self._cash("Withholding Tax", date, amount, inst=inst, desc=f"{base} - {country} TAX", action=action,
                          report_date=report_date)

    def payment_in_lieu(self, inst: Inst, date, amount, *, tax=None, action=None) -> str:
        action = action or next_action()
        self._cash("Payment In Lieu Of Dividends", date, amount, inst=inst,
                   desc=f"{inst.symbol}({inst.isin}) PAYMENT IN LIEU OF DIVIDEND (Ordinary Dividend)", action=action)
        if tax is not None:
            self.withholding(inst, date, -dec(tax), action=action, pil=True)
        return action

    def dividend_fee(self, inst: Inst, date, amount, *, action="") -> Row:
        return self._cash("Other Fees", date, -abs(dec(amount)), inst=inst,
                          desc=f"{inst.symbol}({inst.isin}) CASH DIVIDEND {inst.currency} 0.24 PER SHARE - FEE",
                          action=action)

    def return_of_capital(self, inst: Inst, date, amount) -> Row:
        return self._cash("Dividends", date, amount, inst=inst,
                          desc=f"{inst.symbol}({inst.isin}) CASH DIVIDEND {inst.currency} 0.10 PER SHARE (Return of Capital)",
                          action=next_action())

    def interest(self, date, amount, currency="EUR", *, month=None) -> Row:
        m = month or prev_month_label(date)
        return self._cash("Broker Interest Received", date, amount, currency=currency,
                          desc=f"{currency} CREDIT INT FOR {m}", date_only=True)

    def syep_interest(self, date, amount, currency="USD", *, month=None) -> Row:
        m = month or prev_month_label(date)
        return self._cash("Broker Interest Received", date, amount, currency=currency,
                          desc=f"{currency} IBKR MANAGED SECURITIES (SYEP) INTEREST FOR {m}", date_only=True)

    def cyep_income(self, date, amount, currency="USD", *, month=None) -> Row:
        m = month or prev_month_label(date)
        return self._cash("Broker Fees", date, amount, currency=currency, desc=f"{currency} CYEP INCOME FOR {m}",
                          date_only=True)

    def broker_fee(self, date, amount, currency="USD", desc="USD MARKET DATA FEE FOR NOV-2026") -> Row:
        return self._cash("Broker Fees", date, amount, currency=currency, desc=desc, date_only=True)

    def interest_paid(self, date, amount, currency="USD", *, month=None) -> Row:
        m = month or prev_month_label(date)
        return self._cash("Broker Interest Paid", date, -abs(dec(amount)), currency=currency,
                          desc=f"{currency} DEBIT INT FOR {m}", date_only=True)

    def interest_tax(self, date, amount, currency="EUR", *, month=None, rate="20") -> Row:
        """amount signed as IBKR books it (negative = withheld)."""
        m = month or prev_month_label(date)
        return self._cash("Withholding Tax", date, amount, currency=currency,
                          desc=f"WITHHOLDING @ {rate}% ON CREDIT INT FOR {m}", date_only=True)

    def bond_coupon(self, inst: Inst, date, amount) -> Row:
        return self._cash("Bond Interest Received", date, amount, inst=inst,
                          desc=f"BOND COUPON PAYMENT ({inst.symbol}, {inst.description}, {inst.isin})")

    def bond_accrued_paid(self, inst: Inst, date, amount) -> Row:
        return self._cash("Bond Interest Paid", date, -abs(dec(amount)), inst=inst,
                          desc=f"PURCHASE ACCRUED INT {inst.symbol}")

    def cfd_dividend(self, cfd_inst: Inst, date, amount) -> Row:
        return self._cash("Payment In Lieu Of Dividends", date, amount, inst=cfd_inst,
                          desc=f"{cfd_inst.symbol}({cfd_inst.conid}) CASH DIVIDEND USD 0.50 PER SHARE (Ordinary Dividend)",
                          action=next_action())

    def cash_row(self, ctype, date, amount, **kw) -> Row:
        return self._cash(ctype, date, amount, **kw)

    # ---------------------------------------------------------------- rendering helpers
    def statement(self, year: int | None = None, **kw) -> "Statement":
        return Statement(self, year, **kw)

    def report(self, year: int | None = None, **kw) -> "Report":
        return Report(self.statement(year, **kw))


@dataclass
class Statement:
    book: Book
    year: int | None = None
    account_info: bool = True
    entity: str | None = None
    sections: tuple = tuple(SECTION_ORDER)
    rows_filter: object = None

    def rows(self) -> list[Row]:
        rows = [r for r in self.book.rows if self.year is None or r.year == self.year]
        if self.rows_filter:
            rows = [r for r in rows if self.rows_filter(r)]
        return rows

    def xml(self) -> str:
        rows = self.rows()
        if self.year:
            from_d, to_d = f"{self.year}0101", f"{self.year}1231"
        else:
            years = sorted({r.year for r in rows}) or [2026]
            from_d, to_d = f"{years[0]}0101", f"{years[-1]}1231"
        out = [f'<FlexStatement accountId="{self.book.account}" fromDate="{from_d}" toDate="{to_d}" period="" '
               f'whenGenerated="{to_d};120000">']
        if self.account_info:
            out.append(f'<AccountInformation accountId="{self.book.account}" ibEntity="{self.entity or self.book.entity}"/>')
        for section in self.sections:
            sec_rows = [r for r in rows if r.section == section]
            out.append(f"<{section}>" + "".join(r.xml() for r in sec_rows) + f"</{section}>")
        conids = {r.attrs.get("conid") for r in rows if r.attrs.get("conid")}
        infos = []
        for conid in sorted(conids):
            inst = self.book.insts.get(conid)
            if inst is None:
                continue
            a = inst.attrs()
            a["maturity"] = inst.maturity
            a["issueDate"] = ""
            infos.append(Row("SecuritiesInfo", "SecurityInfo", a, 0).xml())
        out.append("<SecuritiesInfo>" + "".join(infos) + "</SecuritiesInfo>")
        out.append("</FlexStatement>")
        return "".join(out)


class Report:
    def __init__(self, *statements: Statement):
        self.statements = statements

    def xml(self) -> str:
        body = "".join(s.xml() for s in self.statements)
        return (f'<FlexQueryResponse queryName="tax" type="AF"><FlexStatements count="{len(self.statements)}">'
                f"{body}</FlexStatements></FlexQueryResponse>")


def yearly_reports(*books: Book, years) -> list[Report]:
    """One Report per year, each with one statement per book (like a query over all accounts)."""
    return [Report(*(b.statement(y) for b in books)) for y in years]


# ----------------------------------------------------------------------------- exchange rates

DEFAULT_RATES = {"USD": "1.25", "GBP": "0.8", "HKD": "10", "CAD": "1.5", "CHF": "1", "CNY": "8", "JPY": "160"}
_HOLIDAYS = {(1, 1), (5, 1), (12, 25), (12, 26)}


@dataclass
class Rates:
    """Banka Slovenije daily rates (foreign units per 1 EUR) for weekdays except fixed TARGET holidays."""
    start: dt.date = dt.date(2018, 1, 1)
    end: dt.date = dt.date(2027, 12, 31)
    base: dict = field(default_factory=lambda: dict(DEFAULT_RATES))
    overrides: dict = field(default_factory=dict)   # {"2026-03-02": {"USD": "1.1"}}
    missing: set = field(default_factory=set)       # {"2026-03-02"} days without a list

    def table(self) -> dict:
        out = {}
        d = self.start
        while d <= self.end:
            key = d.isoformat()
            if d.weekday() < 5 and (d.month, d.day) not in _HOLIDAYS and key not in self.missing:
                out[key] = dict(self.base)
            d += dt.timedelta(days=1)
        for day, cur in self.overrides.items():
            out.setdefault(iso(day), dict(self.base)).update(cur)
        return out

    def xml(self) -> str:
        parts = ['<?xml version="1.0" encoding="UTF-8"?><DtecBS xmlns="http://www.bsi.si">']
        for day, cur in sorted(self.table().items()):
            parts.append(f'<tecajnica datum="{day}">')
            parts.extend(f'<tecaj oznaka="{c}" sifra="000">{v}</tecaj>' for c, v in cur.items())
            parts.append("</tecajnica>")
        parts.append("</DtecBS>")
        return "".join(parts)

    def rate(self, day, currency) -> Decimal:
        return dec(self.table()[iso(day)][currency])

    def without(self, *days) -> "Rates":
        return replace(self, missing=set(self.missing) | {iso(d) for d in days})

    def with_rate(self, day, **cur) -> "Rates":
        o = {k: dict(v) for k, v in self.overrides.items()}
        o.setdefault(iso(day), {}).update({k: str(v) for k, v in cur.items()})
        return replace(self, overrides=o)
