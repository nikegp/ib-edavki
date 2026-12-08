"""Group and classify IBKR corporate actions (docs/spec/02-ledger.md section 5)."""
from __future__ import annotations

import datetime as dt
import re
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal

from .model import CorpActionRow, Security
from .numbers import ZERO, dec

SPLIT = "split"
IDENTITY = "identity"
SPINOFF = "spinoff"
STOCK_DIVIDEND = "stock_dividend"
CASH_MERGER = "cash_merger"
STOCK_MERGER = "stock_merger"
RIGHTS_ISSUE = "rights_issue"
SUBSCRIBE = "subscribe"
DELIST = "delist"
MATURITY = "maturity"
UNKNOWN = "unknown"
UNPARSED = "unparsed"

SPLIT_RE = re.compile(r"SPLIT\s+([\d.]+)\s+FOR\s+([\d.]+)\s*$")


@dataclass
class Leg:
    security: Security
    quantity: Decimal = ZERO
    proceeds: Decimal = ZERO
    value: Decimal = ZERO
    rows: list = field(default_factory=list)


@dataclass
class Action:
    kind: str
    ctype: str
    account: str
    action_id: str
    description: str
    body: str
    dt: dt.datetime
    legs: list[Leg]
    ratio: Decimal | None = None

    @property
    def date(self) -> dt.date:
        return self.dt.date()

    @property
    def incoming(self) -> list[Leg]:
        return [l for l in self.legs if l.quantity > 0]

    @property
    def outgoing(self) -> list[Leg]:
        return [l for l in self.legs if l.quantity < 0]

    def label(self) -> str:
        return self.description[:160]


def split_tail(description: str) -> tuple[str, str]:
    """Split 'SRC(ID) ACTION TEXT (ROW SYMBOL, ROW NAME, ROW ID)' into body and tail, finding the
    tail's opening parenthesis from the right so names with parentheses or commas still work."""
    s = description.rstrip()
    if not s.endswith(")"):
        return s, ""
    depth = 0
    for i in range(len(s) - 1, -1, -1):
        if s[i] == ")":
            depth += 1
        elif s[i] == "(":
            depth -= 1
            if depth == 0:
                return s[:i].rstrip(), s[i:]
    return s, ""


def _classify(ctype: str, body: str, legs: list[Leg]) -> tuple[str, Decimal | None]:
    up = body.upper()
    if ctype in ("FS", "RS", "FI", "CS") or " SPLIT " in f" {up} ":
        m = SPLIT_RE.search(up)
        if not m:
            return UNPARSED, None
        try:
            new, old = dec(m.group(1)), dec(m.group(2))
        except ValueError:
            return UNPARSED, None
        if new <= 0 or old <= 0:
            return UNPARSED, None
        return SPLIT, new / old
    if ctype == "IC" or "CUSIP/ISIN CHANGE" in up or "NAME CHANGE" in up or "SYMBOL CHANGE" in up:
        return IDENTITY, None
    if ctype in ("TO", "TI") or "TENDERED TO" in up:
        return IDENTITY, None
    if ctype == "SO" or "SPINOFF" in up or "SPIN-OFF" in up:
        return SPINOFF, None
    if ctype in ("SD", "HI", "HD") or "STOCK DIVIDEND" in up:
        return STOCK_DIVIDEND, None
    if ctype in ("RI", "DI") or "RIGHTS ISSUE" in up:
        return RIGHTS_ISSUE, None
    if ctype == "SR" or "SUBSCRIBES TO" in up:
        return SUBSCRIBE, None
    if ctype == "DW" or "DELISTED" in up:
        return DELIST, None
    if ctype in ("TM", "BM") or "MATURITY" in up or "EARLY REDEMPTION" in up:
        return MATURITY, None
    if ctype == "TC" or "MERGED" in up or "ACQUIRED FOR" in up or "STOCK MERGER" in up:
        if any(l.quantity > 0 for l in legs):
            return STOCK_MERGER, None
        return CASH_MERGER, None
    return UNKNOWN, None


def group_actions(rows: list[CorpActionRow]) -> list[Action]:
    groups: dict = defaultdict(list)
    for r in rows:
        body, _ = split_tail(r.description)
        key = (r.account, "A", r.action_id) if r.action_id else (r.account, "D", body, r.dt)
        groups[key].append(r)
    actions = []
    for key, rs in groups.items():
        rs.sort(key=lambda r: (r.dt, r.tid))
        legs: dict[str, Leg] = {}
        for r in rs:
            k = r.security.key
            leg = legs.setdefault(k, Leg(r.security))
            leg.quantity += r.quantity
            leg.proceeds += r.proceeds
            leg.value += r.value
            leg.rows.append(r)
            if r.quantity > 0 and not r.security.symbol.endswith(".OLD"):
                leg.security = r.security
        live = [l for l in legs.values() if l.quantity != 0 or l.proceeds != 0 or l.value != 0]
        first = rs[0]
        body, _ = split_tail(first.description)
        ctype = next((r.ctype for r in rs if r.ctype), "")
        kind, ratio = _classify(ctype, body, live or list(legs.values()))
        actions.append(Action(kind=kind, ctype=ctype, account=first.account, action_id=first.action_id,
                              description=first.description, body=body, dt=min(r.dt for r in rs),
                              legs=live or list(legs.values()), ratio=ratio))
    actions.sort(key=lambda a: (a.dt, a.account, a.action_id, a.body))
    return actions
