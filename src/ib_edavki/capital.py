"""Popisni listi for Doh-KDVP and D-IFI (docs/spec/03-doh-kdvp.md, 04-d-ifi.md).

Rows are taken from the ledger. All quantities and unit values of one list are expressed in the
units valid at the end of the tax year (earlier rows restated by later splits), so the running
stock is consistent.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from decimal import Decimal

from .config import Options
from .instruments import DERIVATIVE, FUND, MANUAL, SHARE, IFI_TYPES, Instrument
from .ledger import Disposal, Ledger, Lot, Position
from .messages import Messages
from .numbers import TINY, ZERO, add_years, div, plain
from .rates import RateMissing, RateTable

IFI_START = dt.date(2008, 7, 15)          # IFI-03
IFI_CODES = {"B": "A", "F": "B", "G": "C"}  # KDVP acquisition codes -> D-IFI codes (IFI-22)


@dataclass
class Row:
    kind: str                  # P purchase / S sale
    dt: dt.datetime
    qty: Decimal               # positive, year-end units
    unit: Decimal              # original currency, year-end units
    currency: str
    code: str | None = None
    gift_tax: Decimal = ZERO
    leverage: bool | None = None
    account: str = ""
    tids: tuple = ()
    notes: list = field(default_factory=list)
    seq: int = 0
    eur: Decimal | None = None
    rate: Decimal | None = None
    rate_date: dt.date | None = None
    stock: Decimal = ZERO

    @property
    def date(self) -> dt.date:
        return self.dt.date()


@dataclass
class CapitalList:
    form: str                  # KDVP | IFI
    instrument: Instrument
    side: str                  # long | short
    rows: list
    name: str = ""
    code: str | None = None
    isin: str | None = None

    @property
    def type_id(self) -> str:
        if self.form == "KDVP":
            return "PLVP" if self.side == "long" else "PLVPSHORT"
        return "PLIFI" if self.side == "long" else "PLIFIShort"

    @property
    def ifi_type(self) -> str:
        return self.instrument.ifi_type or "04"

    @property
    def ifi_type_name(self) -> str:
        return IFI_TYPES[self.ifi_type]


class CapitalBuilder:
    def __init__(self, ledger: Ledger, rates: RateTable, options: Options, messages: Messages):
        self.L = ledger
        self.rates = rates
        self.options = options
        self.messages = messages
        self.year = ledger.year
        self.ys = ledger.year_start
        self.ye = ledger.year_end
        self.last_input_date = ledger.inputs.last_date

    # ------------------------------------------------------------------ public
    def build(self) -> tuple[list[CapitalList], list[CapitalList]]:
        kdvp, ifi = [], []
        for p in sorted(self.L.positions.values(), key=lambda p: p.instrument.id):
            inst = p.instrument
            year_disp = [d for d in p.disposals if self.ys <= d.dt <= self.ye]
            if inst.kind == MANUAL:
                if year_disp:
                    self.messages.incomplete("LED-10", f"{inst.display}: vrsta instrumenta {inst.category or '?'} ni "
                                                       f"podprta; {len(year_disp)} odsvojitev v letu {self.year} "
                                                       f"vpišite ročno.")
                continue
            if inst.kind not in (SHARE, FUND, DERIVATIVE):
                continue
            form = "KDVP" if inst.kind in (SHARE, FUND) else "IFI"
            for side in ("long", "short"):
                disp = [d for d in year_disp if d.side == side]
                if not disp:
                    continue
                lst = self._list(p, form, side, disp)
                if lst is not None:
                    (kdvp if form == "KDVP" else ifi).append(lst)
            if form == "KDVP":
                self._wash_sales(p)
            self._cross_check(p, year_disp)
        self._finish_labels(kdvp, ifi)
        return kdvp, ifi

    # ------------------------------------------------------------------ helpers
    def _f(self, p: Position, since: dt.datetime) -> Decimal:
        return p.factor(since, self.ye)

    def _excluded(self, form: str, lot: Lot, when: dt.datetime) -> bool:
        """Lot portion that is not on the return: 15+ years (KDVP long) or before 15 July 2008 (IFI)."""
        if form == "KDVP":
            return lot.long and when.date() >= add_years(lot.dt.date(), 15)
        return lot.dt.date() < IFI_START

    def _list(self, p: Position, form: str, side: str, disp: list[Disposal]) -> CapitalList | None:
        inst = p.instrument
        long_side = side == "long"
        if p.manual_from is not None and any(d.dt >= p.manual_from for d in disp):
            self.messages.incomplete("LED-66", f"{inst.display}: korporacijski dogodek '{p.manual_reason}' "
                                               f"({p.manual_from.date()}) ni podprt; popisni list za leto "
                                               f"{self.year} sestavite ročno.")
            return None
        for d in disp:
            if d.incomplete:
                code, _, text = d.incomplete.partition("|")
                self.messages.incomplete(code, f"{inst.display}: {text}")
                return None

        rows: list[Row] = []
        excluded_qty = ZERO
        # disposals
        for d in disp:
            taxable = ZERO
            for lot, take in d.consumed:
                if self._excluded(form, lot, d.dt):
                    excluded_qty += take * self._f(p, d.dt)
                else:
                    taxable += take
            if taxable <= TINY:
                continue
            f = self._f(p, d.dt)
            rows.append(Row("S" if long_side else "P", d.dt, taxable * f, div(d.unit, f), d.currency,
                            code=None if long_side else self._code(form, "B", False), account=d.account,
                            tids=d.tids, notes=list(d.notes), seq=d.seq))
        if not rows:
            if excluded_qty:
                self._excluded_message(form, inst, excluded_qty)
            return None
        if excluded_qty:
            self._excluded_message(form, inst, excluded_qty)

        lots = [l for l in p.all_lots if l.long == long_side]
        if self.options.kdvp_rows == "matched":
            per_lot: dict = {}
            for d in disp:
                for lot, take in d.consumed:
                    if self._excluded(form, lot, d.dt):
                        continue
                    per_lot[lot.seq] = (lot, per_lot.get(lot.seq, (lot, ZERO))[1] + take * self._f(p, d.dt))
            for lot, q in per_lot.values():
                rows.append(self._opening_row(p, form, lot, q, long_side))
        else:
            for lot in lots:
                q = self._listed_qty(p, form, lot)
                if q > TINY:
                    rows.append(self._opening_row(p, form, lot, q, long_side))

        rows.sort(key=lambda r: (r.dt, 0 if (r.kind == "P") == long_side else 1, r.seq))
        if not self._convert(inst, rows):
            return None
        stock = ZERO
        for r in rows:
            stock += r.qty if r.kind == "P" else -r.qty
            if abs(stock) < TINY:
                stock = ZERO
            r.stock = stock
        return CapitalList(form, inst, side, rows)

    def _listed_qty(self, p: Position, form: str, lot: Lot) -> Decimal:
        """Quantity of a lot listed on the year's list (full mode), in year-end units."""
        if lot.dt > self.ye:
            return ZERO
        in_year_cons = [(w, q) for (w, q, kind) in lot.consumptions if self.ys <= w <= self.ye]
        if lot.dt >= self.ys:
            start = abs(lot.orig_qty) * self._f(p, lot.dt)
        elif lot.seq in p.snapshot_start:
            start = abs(p.snapshot_start[lot.seq]) * self._f(p, self.ys)
        elif lot.source == "ibkr_lot":
            start = sum((q * self._f(p, w) for w, q in in_year_cons), ZERO)
        else:
            return ZERO
        excluded = sum((q * self._f(p, w) for w, q in in_year_cons if self._excluded(form, lot, w)), ZERO)
        end_rem = abs(p.snapshot_end.get(lot.seq, ZERO))
        if self._excluded(form, lot, self.ye):
            excluded += end_rem
        return start - excluded

    def _opening_row(self, p: Position, form: str, lot: Lot, qty: Decimal, long_side: bool) -> Row:
        f = self._f(p, lot.dt)
        inst = p.instrument
        lev = self._leverage(inst, long_side) if form == "IFI" else None
        if long_side:
            return Row("P", lot.dt, qty, div(lot.unit, f), lot.currency, code=self._code(form, lot.method, True),
                       gift_tax=lot.gift_tax, leverage=lev, account=lot.account, tids=lot.tids, notes=list(lot.notes),
                       seq=lot.seq)
        return Row("S", lot.dt, qty, div(lot.unit, f), lot.currency, leverage=lev, account=lot.account,
                   tids=lot.tids, notes=list(lot.notes), seq=lot.seq)

    @staticmethod
    def _code(form: str, method: str, long_side: bool) -> str:
        if form == "IFI":
            return IFI_CODES.get(method, "A" if method in ("B", "E", "C", "H") else "D")
        if long_side:
            return method
        return {"F": "B", "G": "C"}.get(method, "A")   # KDVP-17: short-list codes

    def _leverage(self, inst: Instrument, long_side: bool) -> bool:
        cat = inst.category
        if cat in ("CFD", "FXCFD"):
            return True
        if cat == "FUT":
            return bool(self.options.futures_leverage)
        if cat in ("OPT", "FOP") and not long_side:
            return bool(self.options.written_option_leverage)
        if cat == "IOPT" or inst.treat_as == "certificate":
            return bool(self.options.certificate_leverage)
        return False

    def _excluded_message(self, form: str, inst: Instrument, qty: Decimal):
        if form == "KDVP":
            self.messages.warn("LED-27", f"{inst.display}: {plain(qty)} enot, odsvojenih po 15 letih imetništva, je "
                                         f"oproščenih in jih ni v popisnem listu.")
        else:
            self.messages.warn("IFI-03", f"{inst.display}: {plain(qty)} enot, pridobljenih pred 15. 7. 2008, ni "
                                         f"predmet ZDDOIFI in jih ni v popisnem listu.")

    def _convert(self, inst: Instrument, rows: list[Row]) -> bool:
        for r in rows:
            if r.currency in ("EUR", ""):
                r.eur = r.unit
                continue
            try:
                rate = self.rates.lookup(r.date, r.currency)
            except RateMissing as e:
                self.messages.incomplete("IN-42", f"{inst.display}: za {e.currency} na dan {e.day} ni tečaja Banke "
                                                  f"Slovenije (niti v 7 dneh pred tem); popisni list ni sestavljen.")
                return False
            r.rate, r.rate_date = rate.value, rate.date
            r.eur = div(r.unit, rate.value)
            if rate.date != r.date:
                r.notes.append(f"IN-42 tečaj z dne {rate.date}")
            if rate.currency != r.currency:
                r.notes.append(f"IN-43 tečaj {rate.currency} za {r.currency}")
        return True

    # ------------------------------------------------------------------ labels
    def _finish_labels(self, kdvp: list[CapitalList], ifi: list[CapitalList]):
        for lst in kdvp + ifi:
            inst = lst.instrument
            lst.name = (inst.description or inst.symbol or inst.isin or inst.id)[:100]
            lst.isin = inst.isin if len(inst.isin or "") == 12 else None
        for lst in kdvp:
            lst.code = (lst.instrument.symbol or "")[:10] or None
        names: dict = {}
        for lst in kdvp:
            names.setdefault(lst.name, []).append(lst)
        for same in names.values():
            if len({l.instrument.id for l in same}) > 1:
                for lst in same:
                    suffix = f" ({lst.instrument.isin or lst.instrument.symbol})"
                    lst.name = (lst.name[:100 - len(suffix)] + suffix)
        symbols = [l.instrument.symbol for l in ifi]
        for lst in ifi:
            sym = lst.instrument.symbol or ""
            lst.code = sym if sym and len(sym) <= 10 and symbols.count(sym) == 1 else None
        kdvp.sort(key=lambda l: (l.side != "long", l.name, l.instrument.id))
        ifi.sort(key=lambda l: (l.side != "long", l.name, l.instrument.id))

    # ------------------------------------------------------------------ checks
    def _wash_sales(self, p: Position):
        """KDVP-40: losses with substantially identical purchases within 30 days (reported only)."""
        inst = p.instrument
        acquisitions = sorted((l for l in p.all_lots if l.long and l.source != "ibkr_lot"), key=lambda l: (l.dt, l.seq))
        used: dict = {}
        losses = []
        for d in sorted(p.disposals, key=lambda d: (d.dt, d.seq)):
            if d.side != "long" or not (self.ys <= d.dt <= self.ye) or d.incomplete:
                continue
            gain = self._gain_eur(d)
            if gain is None or gain >= 0:
                continue
            losses.append(d)
            window_lo = d.dt.date() - dt.timedelta(days=30)
            window_hi = d.dt.date() + dt.timedelta(days=30)
            capacity = ZERO
            for lot in acquisitions:
                ld = lot.dt.date()
                if not (window_lo <= ld <= window_hi):
                    continue
                if lot.dt <= d.dt:
                    avail = abs(d.remaining_after.get(lot.seq, ZERO))
                else:
                    avail = abs(lot.orig_qty)
                avail -= used.get(lot.seq, ZERO)
                if avail <= 0:
                    continue
                take = min(avail, d.qty - capacity)
                used[lot.seq] = used.get(lot.seq, ZERO) + take
                capacity += take
                if capacity >= d.qty:
                    break
            if capacity > 0:
                self.messages.warn("KDVP-40", f"{inst.display}: odsvojitev z izgubo dne {d.dt.date()} "
                                              f"({plain(d.qty)} enot) - v 30 dneh pred ali po odsvojitvi je "
                                              f"pridobljenih {plain(capacity)} istovrstnih enot; izguba za "
                                              f"{plain(capacity)} enot se ne prizna (pravilo navidezne odsvojitve, "
                                              f"5. odstavek 97. člena ZDoh-2), za {plain(d.qty - capacity)} enot se "
                                              f"prizna.")
        if any(d.dt.date() > self.ye.date() - dt.timedelta(days=30) for d in losses):
            if self.last_input_date is None or self.last_input_date <= self.ye.date():
                self.messages.warn("KDVP-41", f"{inst.display}: izguba decembra {self.year}; nakupov v januarju "
                                              f"{self.year + 1} ni bilo mogoče preveriti, ker poročila za "
                                              f"{self.year + 1} ni med vhodnimi datotekami.")

    def _gain_eur(self, d: Disposal) -> Decimal | None:
        try:
            sale = div(d.unit, self._rate(d.dt.date(), d.currency))
            total = ZERO
            for lot, take in d.consumed:
                cost = div(lot.unit, self._rate(lot.dt.date(), lot.currency))
                factor = self.L.positions[d.instrument.id].factor(lot.dt, d.dt)
                total += take * (sale - div(cost, factor))
            return total
        except RateMissing:
            return None

    def _rate(self, day, currency) -> Decimal:
        if currency in ("EUR", ""):
            return Decimal(1)
        return self.rates.lookup(day, currency).value

    def _cross_check(self, p: Position, year_disp: list[Disposal]):
        """LED-40 / IN-09: compare our FIFO with IBKR's closed lots."""
        inst = p.instrument
        for d in year_disp:
            if d.origin != "trade":
                continue
            if not d.ib_lots:
                self.messages.warn("IN-09", f"{inst.display}: odsvojitev dne {d.dt.date()} nima vrstic zaprtih lotov "
                                            f"(Closed Lots); primerjava z IBKR ni bila mogoča.")
                continue
            ib_tids = {lr.tid for lr in d.ib_lots if lr.tid}
            if not ib_tids:
                continue
            ours = [lot for lot, _ in d.consumed if lot.source == "trade"]
            differs = [lot for lot in ours if not (set(lot.tids) & ib_tids)]
            if differs:
                mine = ", ".join(sorted({str(l.dt.date()) for l in ours}))
                theirs = ", ".join(sorted({str(lr.open_dt.date()) for lr in d.ib_lots if lr.open_dt}))
                self.messages.warn("LED-40", f"{inst.display}: odsvojitev dne {d.dt.date()} je po FIFO za vse račune "
                                             f"skupaj pokrita z nakupi z dne {mine}, IBKR pa navaja nakupe z dne "
                                             f"{theirs}. V napovedi je uporabljen FIFO (103. člen ZDoh-2).")
