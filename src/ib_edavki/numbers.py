"""Decimal arithmetic, number formatting and date helpers."""
from __future__ import annotations

import datetime as dt
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext

ZERO = Decimal(0)
TINY = Decimal("0.0001")   # positions smaller than this after a disposal are treated as zero (LED-50)


def dec(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if value is None or value == "":
        return ZERO
    try:
        return Decimal(str(value).replace(",", ""))
    except InvalidOperation as e:
        raise ValueError(f"not a number: {value!r}") from e


def div(a, b) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = 34
        return dec(a) / dec(b)


def round_to(value: Decimal, places: int) -> Decimal:
    return dec(value).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def fmt(value, min_places: int, max_places: int | None = None, signed: bool = False) -> str:
    """Format for eDavki: dot separator, no exponent or grouping, between min and max decimals,
    never '-0'. Negative numbers only when `signed`."""
    max_places = min_places if max_places is None else max_places
    v = round_to(dec(value), max_places)
    if v == 0:
        v = abs(v)
    if v < 0 and not signed:
        raise ValueError(f"negative value {value} where only positive values are allowed")
    s = format(v, "f")
    if "." not in s:
        s += "."
    intpart, frac = s.split(".")
    frac = frac.rstrip("0")
    frac = frac.ljust(min_places, "0")
    return intpart + ("." + frac if frac else "")


def money(value) -> str:
    return fmt(value, 2, 2)


def plain(value) -> str:
    """Shortest plain representation (for messages and the audit report)."""
    d = dec(value)
    s = format(d.quantize(Decimal(1)) if d == d.to_integral_value() else d.normalize(), "f")
    return "0" if s in ("-0", "") else s


def parse_date(s: str) -> dt.date:
    s = s.strip()
    return dt.date(int(s[0:4]), int(s[4:6]), int(s[6:8]))


def parse_datetime(value: str, default_time: str = "000000") -> dt.datetime:
    """IBKR default format: YYYYMMDD or YYYYMMDD;HHMMSS."""
    value = value.strip()
    day, _, time = value.partition(";")
    time = time or default_time
    d = parse_date(day)
    return dt.datetime(d.year, d.month, d.day, int(time[0:2]), int(time[2:4]), int(time[4:6]))


def iso_date(value) -> dt.date:
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def add_years(d: dt.date, years: int) -> dt.date:
    try:
        return d.replace(year=d.year + years)
    except ValueError:  # 29 February
        return d.replace(year=d.year + years, day=28)
