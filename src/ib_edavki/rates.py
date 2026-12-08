"""Banka Slovenije exchange rates (docs/spec/01-inputs.md section 4)."""
from __future__ import annotations

import datetime as dt
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from defusedxml import ElementTree as SafeET

from . import paths
from .messages import InputError, NetworkError
from .numbers import dec

LOOKBACK_DAYS = 7  # IN-42
ALIASES = {"CNH": "CNY"}  # IN-43


class RateMissing(Exception):
    def __init__(self, currency: str, day: dt.date):
        super().__init__(f"{currency} {day}")
        self.currency = currency
        self.day = day


@dataclass(frozen=True)
class Rate:
    value: Decimal          # foreign units per 1 EUR
    date: dt.date           # date of the list used
    currency: str           # currency of the list used (CNY for CNH)


@dataclass
class RateTable:
    table: dict = field(default_factory=dict)   # date -> {currency: Decimal}

    @classmethod
    def from_xml(cls, data: bytes) -> "RateTable":
        root = SafeET.fromstring(data)
        table = {}
        for day in root:
            datum = day.attrib.get("datum")
            if not datum:
                continue
            d = dt.date.fromisoformat(datum)
            table[d] = {r.attrib["oznaka"]: dec(r.text) for r in day if r.attrib.get("oznaka") and r.text}
        if not table:
            raise ValueError("no exchange-rate lists in the file")
        return cls(table)

    def merge(self, other: "RateTable"):
        for d, cur in other.table.items():
            self.table.setdefault(d, {}).update(cur)

    @property
    def last_date(self) -> dt.date | None:
        return max(self.table) if self.table else None

    def lookup(self, day: dt.date, currency: str) -> Rate:
        """Rate of `day`, or of the most recent earlier list within LOOKBACK_DAYS."""
        cur = ALIASES.get(currency, currency)
        for back in range(LOOKBACK_DAYS + 1):
            d = day - dt.timedelta(days=back)
            rates = self.table.get(d)
            if rates and cur in rates:
                return Rate(rates[cur], d, cur)
        raise RateMissing(currency, day)


def _read_cached(cache: Path) -> RateTable:
    table = RateTable()
    if cache.is_dir():
        for f in sorted(cache.glob("bsrate-*.xml")):
            try:
                table.merge(RateTable.from_xml(f.read_bytes()))
            except Exception:  # noqa: BLE001 - a broken cache file is ignored
                continue
    return table


def download(url: str) -> bytes:
    """GET with an identifying User-Agent (Banka Slovenije refuses Python's default one)."""
    from . import __version__
    req = urllib.request.Request(url, headers={"User-Agent": f"ib-edavki/{__version__}"})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - https or file URL by design
        return resp.read()


def load(rates_file: Path | None, needed_until: dt.date | None, today: dt.date | None = None) -> RateTable:
    """Load rates from --rates, or from the cache, downloading when the cache does not reach the last
    foreign-currency event (IN-44, IN-47)."""
    if rates_file is not None:
        try:
            return RateTable.from_xml(Path(rates_file).read_bytes())
        except Exception as e:  # noqa: BLE001
            raise InputError("IN-45", f"Datoteke s tečaji {rates_file} ni mogoče prebrati ({e}).") from e
    if needed_until is None:
        return RateTable()
    today = today or dt.date.today()
    cache = paths.cache_dir()
    table = _read_cached(cache)
    target = min(needed_until, today - dt.timedelta(days=1))
    if table.last_date is not None and table.last_date >= target:
        return table
    try:
        data = download(paths.rates_url())
        fresh = RateTable.from_xml(data)
    except (OSError, urllib.error.URLError, ValueError, SafeET.ParseError) as e:
        if table.last_date is not None and table.last_date >= needed_until - dt.timedelta(days=LOOKBACK_DAYS):
            return table
        raise NetworkError("IN-44", f"Tečajev Banke Slovenije ni bilo mogoče prenesti ({e}), v predpomnilniku "
                                    f"{cache} pa jih ni do {needed_until}. Poskusite znova ali podajte --rates.") from e
    cache.mkdir(parents=True, exist_ok=True)
    (cache / f"bsrate-{today.isoformat()}.xml").write_bytes(data)
    table.merge(fresh)
    return table
