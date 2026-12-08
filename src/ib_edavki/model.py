"""Rows read from IBKR Activity Flex reports (docs/spec/01-inputs.md section 1.3)."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class Security:
    """Identification attributes carried by every security-related row."""
    conid: str
    isin: str
    cusip: str
    security_id: str
    symbol: str
    description: str
    category: str
    sub: str
    currency: str
    multiplier: Decimal
    underlying_conid: str = ""
    underlying_symbol: str = ""
    put_call: str = ""
    strike: str = ""
    expiry: str = ""
    issuer_country: str = ""
    issuer: str = ""

    @property
    def key(self) -> str:
        """LED-01: conid first, then ISIN, CUSIP, securityID, symbol."""
        for prefix, value in (("C", self.conid), ("I", self.isin), ("U", self.cusip), ("S", self.security_id),
                              ("Y", self.symbol)):
            if value:
                return f"{prefix}:{value}"
        return "Y:?"

    @property
    def value_factor(self) -> Decimal:
        """Value of quantity x price: bonds and bills are quoted in percent of face (LED-20a)."""
        if self.category in ("BOND", "BILL"):
            return Decimal("0.01")
        return self.multiplier or Decimal(1)


@dataclass
class Statement:
    file: str
    account: str
    entity: str | None
    from_date: dt.date | None
    to_date: dt.date | None
    sections: set[str]


@dataclass
class LotRow:
    tid: str
    open_dt: dt.datetime | None
    quantity: Decimal
    cost: Decimal | None
    security: Security


@dataclass
class TradeRow:
    file: str
    account: str
    security: Security
    dt: dt.datetime
    quantity: Decimal
    price: Decimal
    tid: str
    trade_id: str
    order_id: str
    open_close: str
    notes: frozenset
    ttype: str
    orig_trade_id: str
    accrued: Decimal
    lots: list[LotRow] = field(default_factory=list)

    @property
    def date(self) -> dt.date:
        return self.dt.date()

    @property
    def cancelled_marker(self) -> bool:
        return "Ca" in self.notes or self.ttype == "TradeCancel"


@dataclass
class CorpActionRow:
    file: str
    account: str
    security: Security
    ctype: str
    description: str
    action_id: str
    tid: str
    dt: dt.datetime
    quantity: Decimal
    proceeds: Decimal
    value: Decimal

    @property
    def date(self) -> dt.date:
        return self.dt.date()


@dataclass
class CashRow:
    file: str
    account: str
    security: Security | None
    ctype: str
    description: str
    action_id: str
    tid: str
    dt: dt.datetime
    report_date: dt.date | None
    amount: Decimal
    currency: str

    @property
    def date(self) -> dt.date:
        return self.dt.date()


@dataclass
class TransferRow:
    file: str
    account: str
    security: Security
    ttype: str
    direction: str
    dt: dt.datetime
    quantity: Decimal
    tid: str
    company: str
    other_account: str

    @property
    def date(self) -> dt.date:
        return self.dt.date()


@dataclass
class EaeRow:
    file: str
    account: str
    security: Security
    ttype: str
    date: dt.date
    quantity: Decimal
    price: Decimal
    proceeds: Decimal
    trade_id: str


@dataclass
class Inputs:
    statements: list[Statement] = field(default_factory=list)
    trades: list[TradeRow] = field(default_factory=list)
    corporate_actions: list[CorpActionRow] = field(default_factory=list)
    cash: list[CashRow] = field(default_factory=list)
    transfers: list[TransferRow] = field(default_factory=list)
    eae: list[EaeRow] = field(default_factory=list)
    securities: dict[str, Security] = field(default_factory=dict)   # conid -> SecurityInfo
    maturities: dict[str, dt.date] = field(default_factory=dict)    # conid -> maturity

    @property
    def last_date(self) -> dt.date | None:
        dates = [t.date for t in self.trades] + [c.date for c in self.cash] + [c.date for c in self.corporate_actions]
        return max(dates) if dates else None

    def entity_of(self, account: str) -> str | None:
        for s in self.statements:
            if s.account == account and s.entity:
                return s.entity
        return None
