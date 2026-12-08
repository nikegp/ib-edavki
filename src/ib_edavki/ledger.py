"""The tax ledger: one FIFO position per instrument for the taxpayer as a whole
(docs/spec/02-ledger.md sections 3-7).

All IBKR rows become operations on a single timeline. Processing them yields, per instrument:
lots (acquisitions and short sales), disposals (sales and short covers) with the lots they
consumed, removals (transfers out, delistings), and splits for restating quantities.
"""
from __future__ import annotations

import datetime as dt
import itertools
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal

from . import actions as A
from .config import Config
from .instruments import DEBT, IGNORE, Instrument, Registry
from .messages import Messages
from .model import Inputs, LotRow, Security, TradeRow
from .numbers import TINY, ZERO, div, plain, round_to

_seq = itertools.count()


@dataclass
class Lot:
    instrument: Instrument
    qty: Decimal                 # remaining, signed (+ long, - short), current units
    orig_qty: Decimal            # at creation, signed, units at creation
    unit: Decimal                # value per unit at creation (original currency)
    currency: str
    dt: dt.datetime
    method: str                  # KDVP code for long lots (B, H, E, C, F, G, ...)
    tids: tuple
    account: str
    source: str                  # trade | config | ibkr_lot | action
    notes: list = field(default_factory=list)
    gift_tax: Decimal = ZERO
    seq: int = field(default_factory=lambda: next(_seq))
    consumptions: list = field(default_factory=list)   # [(when, qty current units, kind)]
    unit_original: Decimal | None = None               # price before premium folding

    @property
    def long(self) -> bool:
        return self.orig_qty > 0


@dataclass
class Disposal:
    instrument: Instrument
    side: str                    # long (sale) | short (cover)
    dt: dt.datetime
    qty: Decimal                 # positive, units at disposal
    unit: Decimal                # value per unit (original currency)
    currency: str
    consumed: list               # [(Lot, qty>0)]
    tids: tuple
    account: str
    notes: list = field(default_factory=list)
    incomplete: str = ""         # reason (rule code + text) when the disposal cannot be valued
    ib_lots: list = field(default_factory=list)
    remaining_after: dict = field(default_factory=dict)   # lot seq -> remaining qty right after
    origin: str = "trade"        # trade | action
    seq: int = field(default_factory=lambda: next(_seq))


@dataclass
class Split:
    dt: dt.datetime
    ratio: Decimal
    note: str


@dataclass
class Op:
    dt: dt.datetime
    prio: int
    key: tuple
    kind: str
    data: object


@dataclass
class Position:
    instrument: Instrument
    lots: list = field(default_factory=list)          # open lots, FIFO order
    all_lots: list = field(default_factory=list)
    disposals: list = field(default_factory=list)
    splits: list = field(default_factory=list)
    manual_from: dt.datetime | None = None
    manual_reason: str = ""
    removals: list = field(default_factory=list)      # (dt, qty, reason)
    snapshot_start: dict = field(default_factory=dict)  # lot seq -> remaining qty at tax-year start
    snapshot_end: dict = field(default_factory=dict)    # lot seq -> remaining qty at tax-year end
    transfers_in: list = field(default_factory=list)

    @property
    def qty(self) -> Decimal:
        return sum((l.qty for l in self.lots), ZERO)

    def factor(self, since: dt.datetime, until: dt.datetime) -> Decimal:
        f = Decimal(1)
        for s in self.splits:
            if since < s.dt <= until:
                f *= s.ratio
        return f


@dataclass
class MergedTrade:
    """One or more fills of one order on one day (LED-23)."""
    rows: list
    security: Security
    account: str
    dt: dt.datetime
    quantity: Decimal
    price: Decimal
    notes: frozenset
    ttype: str
    open_close: str

    @property
    def tids(self) -> tuple:
        return tuple(r.tid for r in self.rows)

    @property
    def lots(self) -> list[LotRow]:
        return [l for r in self.rows for l in r.lots]

    @property
    def date(self) -> dt.date:
        return self.dt.date()


def merge_fills(trades: list[TradeRow]) -> list[MergedTrade]:
    groups: dict = defaultdict(list)
    singles = []
    for t in trades:
        if t.order_id and t.order_id not in ("0",):
            groups[(t.account, t.security.conid, t.order_id, t.date, t.quantity > 0, t.ttype)].append(t)
        else:
            singles.append([t])
    out = []
    for rows in list(groups.values()) + singles:
        rows.sort(key=lambda r: (r.dt, _tid_key(r.tid)))
        qty = sum((r.quantity for r in rows), ZERO)
        price = rows[0].price if len(rows) == 1 or qty == 0 else div(sum((r.quantity * r.price for r in rows), ZERO), qty)
        notes = frozenset().union(*(r.notes for r in rows))
        oc = ";".join(sorted({p for r in rows for p in r.open_close.split(";") if p}))
        out.append(MergedTrade(rows, rows[-1].security, rows[0].account, rows[0].dt, qty, price, notes,
                               rows[0].ttype, oc))
    return out


def _tid_key(tid: str):
    return (0, int(tid)) if tid.isdigit() else (1, tid)


class Ledger:
    def __init__(self, inputs: Inputs, config: Config, registry: Registry, actions: list[A.Action],
                 year: int, messages: Messages):
        self.inputs = inputs
        self.config = config
        self.reg = registry
        self.actions = actions
        self.year = year
        self.messages = messages
        self.year_start = dt.datetime(year, 1, 1)
        self.year_end = dt.datetime(year, 12, 31, 23, 59, 59)
        self.positions: dict[str, Position] = {}
        self.accounts = {s.account for s in inputs.statements}
        self._applied_splits: set = set()
        self._fold: dict = {}            # underlying trade id(row) -> premium to fold
        self._skip_rows: set = set()
        self.bill_events: list = []      # (Disposal) for debt instruments

    # ------------------------------------------------------------------ helpers
    def pos(self, inst: Instrument) -> Position:
        p = self.positions.get(inst.id)
        if p is None:
            p = Position(inst)
            self.positions[inst.id] = p
        return p

    def _in_year(self, when: dt.datetime) -> bool:
        return self.year_start <= when <= self.year_end

    # ------------------------------------------------------------------ build operations
    def _ops(self) -> list[Op]:
        ops: list[Op] = []
        merged = merge_fills(self.inputs.trades)
        eae_cash = defaultdict(list)
        for e in self.inputs.eae:
            if e.ttype.lower().startswith("cash"):
                eae_cash[(e.account, e.date)].append(e)
        underlying_rows = defaultdict(list)
        for m in merged:
            if m.ttype == "BookTrade" and m.notes & {"Ex", "A"} and m.security.category not in ("OPT", "FOP"):
                underlying_rows[(m.account, m.date, m.security.conid)].append(m)
        for m in merged:
            prio = 1
            if m.security.category in ("OPT", "FOP") and m.notes & {"Ex", "A", "Ep"}:
                prio = 0  # option leg before the stock leg of the same exercise
            link = None
            if m.security.category in ("OPT", "FOP") and m.notes & {"Ex", "A"}:
                cands = underlying_rows.get((m.account, m.date, m.security.underlying_conid), [])
                link = cands[0] if cands else None
                cash = None
                if link is None:
                    for e in eae_cash.get((m.account, m.date), []):
                        if e.security.conid in (m.security.conid, m.security.underlying_conid, ""):
                            cash = e
                            break
                m.link = link
                m.cash = cash
            ops.append(Op(m.dt, prio, (_tid_key(m.rows[0].tid),), "trade", m))
        for a in self.actions:
            ops.append(Op(a.dt, -1, (a.action_id, a.body), "action", a))  # before same-second trades
        for t in self.inputs.transfers:
            ops.append(Op(t.dt, 1, (_tid_key(t.tid),), "transfer", t))
        for lot in self.config.lots:
            ops.append(Op(dt.datetime.combine(lot.date, dt.time()), -2, (lot.isin, lot.conid), "config_lot", lot))
        ops.sort(key=lambda o: (o.dt, o.prio, o.key))
        return ops

    # ------------------------------------------------------------------ run
    def run(self):
        ops = self._ops()
        start_done = end_done = False
        for op in ops:
            if not start_done and op.dt >= self.year_start:
                self._snapshot("snapshot_start")
                start_done = True
            if not end_done and op.dt > self.year_end:
                self._snapshot("snapshot_end")
                end_done = True
            getattr(self, "_op_" + op.kind)(op.data)
        if not start_done:
            self._snapshot("snapshot_start")
        if not end_done:
            self._snapshot("snapshot_end")
        return self

    def _snapshot(self, attr: str):
        for p in self.positions.values():
            setattr(p, attr, {l.seq: l.qty for l in p.lots})

    # ------------------------------------------------------------------ lots
    def _open(self, p: Position, qty, unit, currency, when, method, tids, account, source, notes=(), gift=ZERO):
        lot = Lot(p.instrument, qty, qty, unit, currency, when, method, tuple(tids), account, source, list(notes), gift)
        p.lots.append(lot)
        p.lots.sort(key=lambda l: (l.dt, l.seq))
        p.all_lots.append(lot)
        return lot

    def _consume(self, p: Position, qty: Decimal, long_side: bool, when, kind: str) -> tuple[list, Decimal]:
        """Take `qty` (positive) from the oldest lots of one side. Returns (consumed, missing)."""
        consumed = []
        left = qty
        for lot in list(p.lots):
            if left <= 0:
                break
            if (lot.qty > 0) != long_side or lot.qty == 0:
                continue
            take = min(abs(lot.qty), left)
            lot.qty -= take if long_side else -take
            lot.consumptions.append((when, take, kind))
            consumed.append((lot, take))
            left -= take
            if abs(lot.qty) < TINY:
                lot.qty = ZERO
        p.lots = [l for l in p.lots if l.qty != 0]
        return consumed, left

    def _dispose(self, p: Position, qty: Decimal, long_side: bool, unit, currency, when, tids, account, notes=(),
                 ib_lots=(), recover: TradeRow | MergedTrade | None = None, origin: str = "trade") -> Disposal:
        consumed, missing = self._consume(p, qty, long_side, when, "disposal")
        d = Disposal(p.instrument, "long" if long_side else "short", when, qty, unit, currency, consumed, tuple(tids),
                     account, list(notes), ib_lots=list(ib_lots), origin=origin)
        if missing > TINY:
            got = self._recover(p, missing, long_side, when, ib_lots, d) if recover is not None else ZERO
            if missing - got > TINY:
                d.incomplete = (f"LED-26|Za odsvojitev {plain(qty)} enot dne {when.date()} manjka podatek o "
                                f"pridobitvi {plain(missing - got)} enot. Dodajte vnos [[lot]] v ib-edavki.toml "
                                f"ali poročila za leta nakupa.")
        d.remaining_after = {l.seq: l.qty for l in p.lots}
        p.disposals.append(d)
        return d

    def _recover(self, p: Position, missing: Decimal, long_side: bool, when, ib_lots, d: Disposal) -> Decimal:
        """LED-26: acquisitions missing from the reports are taken from IBKR's closed-lot rows."""
        known = {t for lot in p.all_lots for t in lot.tids}
        got = ZERO
        for lr in sorted(ib_lots, key=lambda l: (l.open_dt or when)):
            if got >= missing:
                break
            if lr.tid and lr.tid in known:
                continue
            q = min(abs(lr.quantity), missing - got)
            if q <= 0:
                continue
            unit = div(abs(lr.cost), abs(lr.quantity)) if lr.cost not in (None, ZERO) else ZERO
            open_dt = lr.open_dt or when
            sign = 1 if long_side else -1
            lot = Lot(p.instrument, ZERO, sign * q, unit, lr.security.currency or d.currency, open_dt, "B",
                      (lr.tid,) if lr.tid else (), d.account, "ibkr_lot", ["LED-26 IBKR cost basis"])
            lot.consumptions.append((when, q, "disposal"))
            p.all_lots.append(lot)
            d.consumed.append((lot, q))
            got += q
        if got:
            d.notes.append("LED-26 IBKR cost basis")
        if got and self._in_year(when):
            self.messages.warn("LED-26", f"{p.instrument.display}: pridobitev za odsvojitev dne {when.date()} ni v "
                                         f"poročilih; uporabljeni so podatki zaprtih lotov IBKR (datum in nabavna "
                                         f"vrednost s provizijo). Preverite ali dodajte vnos [[lot]].")
        return got

    def _remove(self, p: Position, qty: Decimal, when, reason: str):
        long_side = p.qty > 0
        consumed, _ = self._consume(p, abs(qty), long_side, when, "removal")
        p.removals.append((when, abs(qty), reason))
        return consumed

    # ------------------------------------------------------------------ operations
    def _op_config_lot(self, lot):
        inst = self.reg.find_by_ids(lot.isin, lot.conid)
        if inst is None:
            sec = Security(conid=lot.conid, isin=lot.isin, cusip="", security_id="", symbol=lot.isin or lot.conid,
                           description="", category="STK", sub="COMMON", currency=lot.currency, multiplier=Decimal(1))
            self.reg._register(sec)
            inst = self.reg.get(sec)
            inst.isin = inst.isin or lot.isin
        p = self.pos(inst)
        self._open(p, lot.quantity, lot.unit_price, lot.currency, dt.datetime.combine(lot.date, dt.time()),
                   lot.method, (), lot.account, "config", ["IN-22 vnos [[lot]]"], lot.gift_tax_eur)

    def _op_trade(self, m: MergedTrade):
        inst = self.reg.get(m.security)
        if inst.kind == IGNORE:
            return
        p = self.pos(inst)
        sec = m.security
        vf = sec.value_factor
        unit = m.price * vf
        qty = m.quantity
        notes = []
        if qty == 0:
            return
        is_option = sec.category in ("OPT", "FOP")
        # options life cycle (LED-82 .. LED-84)
        if is_option and "Ep" in m.notes and self.config.options.option_expiry == "ignore":
            self._remove(p, abs(qty), m.dt, "expiry ignored")
            return
        if is_option and m.notes & {"Ex", "A"}:
            link = getattr(m, "link", None)
            cash = getattr(m, "cash", None)
            policy = self.config.options.option_exercise
            if link is None:
                if cash is not None:
                    unit = div(abs(cash.proceeds), abs(qty))
                    notes.append("LED-84 cash settlement")
                else:
                    long_side = p.qty > 0
                    d = self._dispose(p, abs(qty), long_side, ZERO, sec.currency, m.dt, m.tids, m.account,
                                      notes=["LED-84"], ib_lots=m.lots)
                    d.incomplete = (f"LED-84|Opcija {inst.display} je bila dne {m.date} izvršena z denarno "
                                    f"poravnavo, znesek poravnave pa ni v poročilu (razdelek Option Exercises, "
                                    f"Assignments and Expirations).")
                    return
            elif policy in ("ignore", "fold_premium"):
                consumed = self._remove(p, abs(qty), m.dt, "exercise " + policy)
                if policy == "fold_premium":
                    premium = sum((lot.unit * (q if lot.long else -q) for lot, q in consumed), ZERO)
                    self._fold[id(link)] = self._fold.get(id(link), ZERO) + premium
                return
            else:
                notes.append("LED-83 izvršitev/dodelitev")
        if id(m) in self._fold:
            premium = self._fold.pop(id(m))
            unit = unit + div(premium, qty)
            notes.append("OQ-03 premija vključena v ceno")
        pos = p.qty
        opposite = (pos > 0 and qty < 0) or (pos < 0 and qty > 0)
        avail = abs(pos) if opposite else ZERO
        parts = [x for x in m.open_close.split(";") if x]
        if m.lots:
            ib_close = sum((abs(l.quantity) for l in m.lots), ZERO)
            closing = max(min(abs(qty), avail), min(abs(qty), ib_close))
        elif parts == ["C"] and (opposite or pos == 0):
            closing = abs(qty)          # IBKR: a pure close, but the reports never opened it (LED-26)
        else:
            closing = min(abs(qty), avail)
        if closing > 0:
            d = self._dispose(p, closing, qty < 0, unit, sec.currency, m.dt, m.tids, m.account, notes, m.lots,
                              recover=m)
            self._note_debt(d)
        rest = abs(qty) - closing
        if rest > TINY:
            sign = 1 if qty > 0 else -1
            self._open(p, sign * rest, unit, sec.currency, m.dt, "B", m.tids, m.account, "trade", notes)

    def _op_transfer(self, t):
        inst = self.reg.get(t.security)
        p = self.pos(inst)
        own = t.other_account in self.accounts or t.ttype.upper() in ("INTERCOMPANY",) and not t.other_account
        if t.direction.upper() == "IN":
            if not own:
                p.transfers_in.append(t)
            return
        if t.direction.upper() == "OUT" and not own:
            self._remove(p, abs(t.quantity), t.dt, "transfer out")
            if self._in_year(t.dt):
                self.messages.warn("LED-72", f"{inst.display}: {plain(abs(t.quantity))} enot je bilo dne "
                                             f"{t.date} preneseno na drug račun ({t.company or t.ttype}). Prenos ni "
                                             f"odsvojitev; če ste delnice podarili ali prenesli na drugo osebo, "
                                             f"jo morate napovedati sami.")

    def _op_action(self, a: A.Action):
        kind = a.kind
        if kind == A.SPLIT:
            self._split(a)
        elif kind == A.IDENTITY:
            return
        elif kind == A.SPINOFF:
            for leg in a.incoming:
                p = self.pos(self.reg.get(leg.security))
                self._open(p, leg.quantity, ZERO, leg.security.currency, a.dt, "H", (), a.account, "action",
                           ["LED-54 odcepitev (spin-off)"])
        elif kind == A.STOCK_DIVIDEND:
            as_dividend = self.config.options.stock_dividend == "dividend"
            for leg in a.incoming:
                p = self.pos(self.reg.get(leg.security))
                if as_dividend:
                    unit = div(leg.value, leg.quantity) if leg.value else ZERO
                    self._open(p, leg.quantity, unit, leg.security.currency, a.dt, "H", (), a.account, "action",
                               ["LED-55 dividenda v delnicah po tržni vrednosti"])
                else:
                    self._open(p, leg.quantity, ZERO, leg.security.currency, a.dt, "D", (), a.account, "action",
                               ["LED-55 dividenda v delnicah, nabavna vrednost 0"])
        elif kind == A.CASH_MERGER:
            for leg in a.outgoing:
                p = self.pos(self.reg.get(leg.security))
                q = abs(leg.quantity)
                unit = div(leg.proceeds, q) if q else ZERO
                d = self._dispose(p, q, True, unit, leg.security.currency, a.dt, tuple(r.tid for r in leg.rows),
                                  a.account, ["LED-56 prevzem za denar"], origin="action")
                self._note_debt(d)
        elif kind == A.STOCK_MERGER:
            self._stock_merger(a)
        elif kind == A.RIGHTS_ISSUE:
            for leg in a.incoming:
                inst = self.reg.get(leg.security)
                inst.is_rights = True
                p = self.pos(inst)
                self._open(p, leg.quantity, ZERO, leg.security.currency, a.dt, "H", (), a.account, "action",
                           ["LED-59 pravice"])
        elif kind == A.SUBSCRIBE:
            for leg in a.outgoing:
                p = self.pos(self.reg.get(leg.security))
                self._remove(p, abs(leg.quantity), a.dt, "rights subscribed")
            for leg in a.incoming:
                p = self.pos(self.reg.get(leg.security))
                unit = div(abs(leg.proceeds), leg.quantity) if leg.proceeds else ZERO
                self._open(p, leg.quantity, unit, leg.security.currency, a.dt, "C", (), a.account, "action",
                           ["LED-60 vpis s pravicami"])
        elif kind == A.DELIST:
            for leg in a.outgoing or a.legs:
                inst = self.reg.get(leg.security)
                p = self.pos(inst)
                if p.qty == 0:
                    continue
                self._remove(p, abs(p.qty), a.dt, "delisted")
                if inst.is_rights:
                    continue
                if self._in_year(a.dt):
                    self.messages.incomplete("LED-62", f"{inst.display}: pozicija je bila dne {a.date} odstranjena "
                                                       f"brez izplačila ({a.label()}). Opustitev ni odsvojitev; če "
                                                       f"gre za stečaj z izplačilom, odsvojitev vpišite ročno.")
        elif kind == A.MATURITY:
            for leg in a.outgoing:
                p = self.pos(self.reg.get(leg.security))
                q = abs(leg.quantity)
                unit = div(leg.proceeds, q) if q else ZERO
                when = a.dt
                maturity = self.inputs.maturities.get(leg.security.conid)
                if maturity is not None and 0 <= (maturity - a.date).days <= 7:
                    when = dt.datetime.combine(maturity, dt.time(12))
                d = self._dispose(p, q, True, unit, leg.security.currency, when, tuple(r.tid for r in leg.rows),
                                  a.account, ["LED-64 dospelost"], origin="action")
                self._note_debt(d)
        else:
            for leg in a.legs:
                inst = self.reg.get(leg.security)
                p = self.pos(inst)
                if p.manual_from is None:
                    p.manual_from = a.dt
                    p.manual_reason = a.label()
                if kind == A.UNPARSED:
                    self.messages.warn("LED-67", f"{inst.display}: korporacijskega dogodka ni mogoče razbrati: "
                                                 f"'{a.label()}'.")

    def _note_debt(self, d: Disposal):
        if d.instrument.kind == DEBT:
            self.bill_events.append(d)

    def _split(self, a: A.Action):
        ratio = a.ratio
        insts = {}
        for leg in a.legs:
            inst = self.reg.get(leg.security)
            insts.setdefault(inst.id, (inst, ZERO))
            insts[inst.id] = (inst, insts[inst.id][1] + leg.quantity)
        for inst, delta in insts.values():
            key = (inst.id, a.date, ratio)
            p = self.pos(inst)
            if key in self._applied_splits:
                continue
            self._applied_splits.add(key)
            same_key_delta = delta
            for other in self.actions:
                if other is a or other.kind != A.SPLIT or other.ratio != ratio or other.date != a.date:
                    continue
                for leg in other.legs:
                    if self.reg.get(leg.security).id == inst.id and other.account != a.account:
                        same_key_delta += leg.quantity
            old_total = p.qty
            note = f"LED-50 delitev {plain(ratio)}:1" if ratio >= 1 else f"LED-50 združitev 1:{plain(1 / ratio)}"
            p.splits.append(Split(a.dt, ratio, note))
            if old_total == 0:
                continue
            new_total = old_total + same_key_delta
            exact = old_total * ratio
            if (new_total > 0) != (old_total > 0) or abs(new_total - exact) > max(Decimal(1), abs(exact) * Decimal("0.001")):
                new_total = exact
            computed = ZERO
            for lot in p.lots:
                lot.qty = round_to(lot.qty * ratio, 8)
                computed += lot.qty
                lot.notes.append(note)
            if p.lots:
                p.lots[-1].qty += round_to(new_total, 8) - computed

    def _stock_merger(self, a: A.Action):
        received_value = sum((l.value for l in a.incoming), ZERO)
        cash = sum((l.proceeds for l in a.outgoing), ZERO)
        for leg in a.outgoing:
            inst = self.reg.get(leg.security)
            p = self.pos(inst)
            q = abs(leg.quantity)
            if q == 0:
                continue
            total = received_value + cash
            if total <= 0:
                p.manual_from = p.manual_from or a.dt
                p.manual_reason = p.manual_reason or a.label()
                if self._in_year(a.dt):
                    self.messages.incomplete("LED-57", f"{inst.display}: združitev '{a.label()}' nima vrednosti "
                                                       f"prejetih delnic; odsvojitev vpišite ročno.")
                continue
            self._dispose(p, q, True, div(total, q), leg.security.currency, a.dt, tuple(r.tid for r in leg.rows),
                          a.account, ["LED-57 zamenjava ob združitvi" if received_value else "LED-58"], origin="action")
        for leg in a.incoming:
            p = self.pos(self.reg.get(leg.security))
            unit = div(leg.value, leg.quantity) if leg.quantity else ZERO
            self._open(p, leg.quantity, unit, leg.security.currency, a.dt, "E", (), a.account, "action",
                       ["LED-57 pridobljeno z zamenjavo"])
