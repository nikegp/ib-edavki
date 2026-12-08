"""Configuration file ib-edavki.toml (docs/spec/01-inputs.md section 2)."""
from __future__ import annotations

import datetime as dt
import re
import tomllib
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from .messages import InputError
from .numbers import dec

KDVP_METHODS = set("ABCDEFGHIJK")


@dataclass
class Taxpayer:
    tax_number: str
    name: str
    address: str
    city: str
    post_number: str
    post_name: str
    email: str = ""
    phone: str = ""
    resident: bool = True
    resident_country: str = "SI"


@dataclass
class Options:
    kdvp_rows: str = "full"                 # full | matched                  (OQ-12)
    option_expiry: str = "disposal"         # disposal | ignore               (OQ-02)
    option_exercise: str = "close_at_zero"  # close_at_zero | ignore | fold_premium (OQ-03)
    stock_dividend: str = "zero_cost"       # zero_cost | dividend        (OQ-09b)
    futures_leverage: bool = True           # OQ-04
    written_option_leverage: bool = False   # OQ-04
    certificate_leverage: bool = False      # IFI-24


@dataclass
class ConfigLot:
    isin: str
    conid: str
    date: dt.date
    quantity: Decimal
    unit_price: Decimal
    currency: str
    method: str
    gift_tax_eur: Decimal
    account: str


@dataclass
class Config:
    taxpayer: Taxpayer
    options: Options = field(default_factory=Options)
    accounts: dict = field(default_factory=dict)
    companies: list = field(default_factory=list)
    instruments: list = field(default_factory=list)
    lots: list = field(default_factory=list)
    bonds: list = field(default_factory=list)

    def instrument_override(self, isin: str, conid: str) -> dict:
        for item in self.instruments:
            if (isin and item.get("isin") == isin) or (conid and str(item.get("conid", "")) == conid):
                return item
        return {}


def _err(field_name: str, text: str):
    raise InputError("IN-20", f"ib-edavki.toml: polje '{field_name}': {text}")


def _str(table: dict, key: str, required: bool, section: str) -> str:
    v = table.get(key, "")
    if not isinstance(v, (str, int)):
        _err(f"{section}.{key}", "pričakovano je besedilo")
    v = str(v).strip()
    if required and not v:
        _err(f"{section}.{key}", "obvezen podatek manjka")
    return v


def load(path: Path) -> Config:
    if not path.exists():
        raise InputError("CLI-06", f"Konfiguracijska datoteka {path} ne obstaja. Ustvarite jo z ukazom "
                                   f"'ib-edavki init' in vpišite svoje podatke.")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise InputError("CLI-06", f"{path}: napaka v zapisu datoteke TOML ({e}).") from e
    tp = data.get("taxpayer")
    if not isinstance(tp, dict):
        _err("taxpayer", "manjka razdelek [taxpayer]")
    tax_number = _str(tp, "tax_number", True, "taxpayer")
    if not re.fullmatch(r"[0-9]{8}", tax_number):
        _err("taxpayer.tax_number", "davčna številka mora imeti natanko 8 števk")
    resident = tp.get("resident", True)
    if not isinstance(resident, bool):
        _err("taxpayer.resident", "vrednost mora biti true ali false")
    taxpayer = Taxpayer(
        tax_number=tax_number,
        name=_str(tp, "name", True, "taxpayer"),
        address=_str(tp, "address", True, "taxpayer"),
        city=_str(tp, "city", True, "taxpayer"),
        post_number=_str(tp, "post_number", True, "taxpayer"),
        post_name=_str(tp, "post_name", True, "taxpayer"),
        email=_str(tp, "email", False, "taxpayer"),
        phone=_str(tp, "phone", False, "taxpayer"),
        resident=resident,
        resident_country=_str(tp, "resident_country", True, "taxpayer").upper() if "resident_country" in tp else "SI",
    )
    if "resident_country" in tp and not taxpayer.resident_country:
        _err("taxpayer.resident_country", "obvezen podatek manjka")

    opts = Options()
    raw_opts = data.get("options", {}) or {}
    choices = {"kdvp_rows": ("full", "matched"), "option_expiry": ("disposal", "ignore"),
               "option_exercise": ("close_at_zero", "ignore", "fold_premium"),
               "stock_dividend": ("zero_cost", "dividend")}
    for key, value in raw_opts.items():
        if not hasattr(opts, key):
            _err(f"options.{key}", "neznana nastavitev")
        if key in choices and value not in choices[key]:
            _err(f"options.{key}", "dovoljene vrednosti so " + ", ".join(choices[key]))
        if key not in choices and not isinstance(value, bool):
            _err(f"options.{key}", "vrednost mora biti true ali false")
        setattr(opts, key, value)

    accounts = {str(k): str(v) for k, v in (data.get("accounts", {}) or {}).items()}

    lots = []
    for i, item in enumerate(data.get("lot", []) or []):
        where = f"lot[{i + 1}]"
        if not (item.get("isin") or item.get("conid")):
            _err(where, "navedite isin ali conid")
        try:
            day = dt.date.fromisoformat(str(item.get("date", "")))
        except ValueError:
            _err(f"{where}.date", "datum mora biti v obliki LLLL-MM-DD")
        try:
            qty, price = dec(item.get("quantity")), dec(item.get("unit_price"))
            gift = dec(item.get("gift_tax_eur", "0"))
        except ValueError:
            _err(where, "quantity, unit_price in gift_tax_eur morajo biti števila")
        if qty == 0:
            _err(f"{where}.quantity", "količina ne sme biti 0")
        method = str(item.get("method", "B")).upper()
        if method not in KDVP_METHODS:
            _err(f"{where}.method", "način pridobitve mora biti ena od črk A-K")
        lots.append(ConfigLot(isin=str(item.get("isin", "")), conid=str(item.get("conid", "")), date=day,
                              quantity=qty, unit_price=price, currency=str(item.get("currency", "EUR")).upper(),
                              method=method, gift_tax_eur=gift, account=str(item.get("account", ""))))

    companies = []
    for item in data.get("company", []) or []:
        companies.append({k: str(v) for k, v in item.items()})
    instruments = [dict(x) for x in (data.get("instrument", []) or [])]
    bonds = [dict(x) for x in (data.get("bond", []) or [])]
    return Config(taxpayer, opts, accounts, companies, instruments, lots, bonds)


TEMPLATE = """\
# ib-edavki - nastavitve
# Vpišite svoje podatke in shranite. Ostali razdelki so neobvezni.

[taxpayer]
tax_number = "12345678"            # davčna številka (8 števk)
name = "Janez Novak"
address = "Slovenska cesta 1"
city = "Ljubljana"
post_number = "1000"
post_name = "Ljubljana"
email = "janez.novak@example.si"
phone = "01 123 45 67"
resident = true                    # rezident Republike Slovenije
resident_country = "SI"

# [options]
# kdvp_rows = "full"               # "full": vse pridobitve in odsvojitve; "matched": le porabljene količine
# option_expiry = "disposal"       # potekle opcije: "disposal" (odsvojitev po 0) ali "ignore"
# option_exercise = "close_at_zero" # izvršene opcije: "close_at_zero", "ignore" ali "fold_premium"
# stock_dividend = "zero_cost"     # dividende v delnicah: "zero_cost" (ni dividenda; nabavna vrednost 0,
#                                  # obdavčeno ob prodaji) ali "dividend" (Doh-Div po tržni vrednosti)
# futures_leverage = true          # terminske pogodbe kot trgovanje z vzvodom (D-IFI F9)

# [accounts]                       # entiteta IB za račune brez razdelka Account Information
# "U1234567" = "IB-IE"

# [[lot]]                          # pridobitve, ki jih ni v poročilih (prenos, darilo, dediščina)
# isin = "US0378331005"
# date = "2019-05-06"
# quantity = "10"
# unit_price = "50.25"
# currency = "USD"
# method = "B"                     # B nakup, F dedovanje, G darilo, H drugo
# gift_tax_eur = "0"

# [[company]]                      # podatki o izplačevalcu dividend, ki jih ni v priloženih podatkih
# isin = "US0378331005"
# symbol = "AAPL"
# name = "Apple Inc."
# tax_number = "942404110"
# address = "One Apple Park Way, Cupertino, CA 95014"
# country = "US"

# [[instrument]]                   # ročna razvrstitev instrumenta
# isin = "DE000A0S9GB0"
# treat_as = "etn_etc"             # share, fund, etn_etc, certificate, warrant_equity, bond, money_market_fund, ignore
# distribution = "interest"        # izplačila sklada kot obresti (Doh-Obr) namesto dividend
"""
