"""Instrument identity and classification (docs/spec/02-ledger.md sections 1-2)."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field

from . import actions as A
from .config import Config
from .model import Inputs, Security

SHARE = "share"
FUND = "fund"
DERIVATIVE = "derivative"
DEBT = "debt"
IGNORE = "ignore"
MANUAL = "manual"

IFI_TYPES = {"01": "terminska pogodba", "02": "finančne pogodbe na razliko", "03": "opcija in certifikat",
             "04": "drugo"}


class UnionFind:
    def __init__(self):
        self.parent: dict[str, str] = {}

    def find(self, x: str) -> str:
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


@dataclass
class Instrument:
    id: str
    category: str = ""
    sub: str = ""
    kind: str = SHARE
    ifi_type: str | None = None
    is_fund: bool = False
    is_rights: bool = False
    distribution: str = "dividend"
    treat_as: str = ""
    # label (LED-03)
    isin: str = ""
    symbol: str = ""
    description: str = ""
    conids: set = field(default_factory=set)
    _label_dt: dt.datetime | None = None
    _symbol_dt: dt.datetime | None = None
    security: Security | None = None

    @property
    def name(self) -> str:
        return self.description or self.symbol or self.isin or self.id

    @property
    def display(self) -> str:
        parts = [self.symbol or self.description or self.id]
        if self.isin:
            parts.append(self.isin)
        return " / ".join(parts)


def _node(sec: Security) -> str:
    return sec.key


def classify(category: str, sub: str, treat_as: str) -> tuple[str, str | None, bool]:
    """LED-10: (kind, D-IFI type, is_fund)."""
    if treat_as:
        return {
            "share": (SHARE, None, False), "fund": (FUND, None, True), "money_market_fund": (FUND, None, True),
            "etn_etc": (DERIVATIVE, "04", False), "certificate": (DERIVATIVE, "03", False),
            "warrant_equity": (DERIVATIVE, "04", False), "bond": (DEBT, None, False),
            "discount_bond": (DEBT, None, False), "ignore": (IGNORE, None, False),
        }.get(treat_as, (MANUAL, None, False))
    if category == "STK":
        if sub in ("ETN", "ETC"):
            return DERIVATIVE, "04", False
        if sub == "ETF":
            return FUND, None, True
        return SHARE, None, False
    if category == "FUND":
        return FUND, None, True
    if category in ("OPT", "FOP", "IOPT"):
        return DERIVATIVE, "03", False
    if category == "FUT":
        return DERIVATIVE, "01", False
    if category in ("CFD", "FXCFD"):
        return DERIVATIVE, "02", False
    if category == "WAR":
        return DERIVATIVE, "04", False
    if category in ("BOND", "BILL"):
        return DEBT, None, False
    if category == "CASH":
        return IGNORE, None, False
    return MANUAL, None, False


class Registry:
    """Resolves every security to one instrument per taxpayer (LED-01, LED-02, LED-04, LED-65)."""

    def __init__(self, inputs: Inputs, actions: list[A.Action], config: Config):
        self.uf = UnionFind()
        self.config = config
        secs: list[Security] = [t.security for t in inputs.trades]
        secs += [lot.security for t in inputs.trades for lot in t.lots]
        secs += [c.security for c in inputs.corporate_actions]
        secs += [c.security for c in inputs.cash if c.security]
        secs += [t.security for t in inputs.transfers]
        secs += [e.security for e in inputs.eae]
        secs += list(inputs.securities.values())
        for s in secs:
            self._register(s)
        for a in actions:
            linking = a.kind == A.IDENTITY or (a.kind == A.SPLIT and len(a.legs) > 1)
            if linking:
                keys = [_node(l.security) for l in a.legs]
                for k in keys[1:]:
                    self.uf.union(keys[0], k)
        self.instruments: dict[str, Instrument] = {}
        self.inputs = inputs
        self._secs = secs
        self._build(secs)

    def _register(self, s: Security):
        node = _node(s)
        self.uf.find(node)
        if s.conid and s.isin and s.category not in ("OPT", "FOP", "FUT", "CFD", "FXCFD", "CASH"):
            self.uf.union(node, "I:" + s.isin)

    def _build(self, secs):
        for s in secs:
            inst = self.get(s)
            if s.conid:
                inst.conids.add(s.conid)
        # classification from the most informative security of each instrument
        for s in secs:
            inst = self.get(s)
            if inst.security is None or (s.category and not inst.security.category):
                inst.security = s
        for inst in self.instruments.values():
            s = inst.security
            override = {}
            for conid in inst.conids:
                override = override or self.config.instrument_override("", conid)
            if not override and s is not None and s.isin:
                override = self.config.instrument_override(s.isin, "")
            if not override:
                for other in secs:
                    if self.get(other) is inst and other.isin:
                        override = self.config.instrument_override(other.isin, "")
                        if override:
                            break
            inst.treat_as = override.get("treat_as", "") if override else ""
            inst.category = s.category if s else ""
            inst.sub = s.sub if s else ""
            inst.kind, inst.ifi_type, inst.is_fund = classify(inst.category, inst.sub, inst.treat_as)
            inst.is_rights = inst.sub == "RIGHT"
            dist = (override or {}).get("distribution", "")
            if dist == "interest" or inst.treat_as == "money_market_fund":
                inst.distribution = "interest"

    def get(self, sec: Security) -> Instrument:
        root = self.uf.find(_node(sec))
        inst = self.instruments.get(root)
        if inst is None:
            inst = Instrument(id=root)
            self.instruments[root] = inst
        return inst

    def members(self, sec: Security) -> list[Security]:
        """Other securities of the same instrument (older ISINs, other listings), newest first."""
        inst = self.get(sec)
        seen, out = {sec.key}, []
        for s in reversed(self._secs):
            if s.key not in seen and (s.isin or s.conid) and self.get(s) is inst:
                seen.add(s.key)
                out.append(s)
        return out

    def find_by_ids(self, isin: str = "", conid: str = "") -> Instrument | None:
        for node in ((f"C:{conid}" if conid else None), (f"I:{isin}" if isin else None)):
            if node and node in self.uf.parent:
                return self.instruments.get(self.uf.find(node))
        return None

    def update_labels(self, until: dt.datetime, trades, actions):
        """LED-03: ISIN/description of the latest member up to `until`; symbol of the latest trade."""
        for t in trades:
            if t.dt > until:
                continue
            inst = self.get(t.security)
            s = t.security
            if inst._symbol_dt is None or t.dt >= inst._symbol_dt:
                inst._symbol_dt = t.dt
                inst.symbol = s.symbol
            self._label(inst, s, t.dt)
        for a in actions:
            if a.dt > until:
                continue
            for leg in a.incoming:
                s = leg.security
                if s.symbol.endswith(".OLD"):
                    continue
                inst = self.get(s)
                self._label(inst, s, a.dt)
                if not inst.symbol:
                    inst.symbol = s.symbol
        for conid, info in self.inputs.securities.items():
            inst = self.instruments.get(self.uf.find("C:" + conid))
            if inst is not None and not inst.description:
                inst.description = info.description
        for inst in self.instruments.values():
            s = inst.security
            if s is not None:
                inst.isin = inst.isin or s.isin
                inst.description = inst.description or s.description
                inst.symbol = inst.symbol or s.symbol.removesuffix(".OLD")

    @staticmethod
    def _label(inst: Instrument, s: Security, when: dt.datetime):
        if inst._label_dt is None or when >= inst._label_dt:
            inst._label_dt = when
            if s.isin:
                inst.isin = s.isin
            if s.description:
                inst.description = s.description
