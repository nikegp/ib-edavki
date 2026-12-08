"""Bundled reference data: dividend payers, tax treaties, IB entities (IN-30 .. IN-33)."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from defusedxml import ElementTree as SafeET

from . import paths
from .messages import Messages, NetworkError
from .model import Security

FILES = ("companies.xml", "treaties.json", "ib_entities.json", "countries.json")


@dataclass(frozen=True)
class Payer:
    name: str
    tax_number: str
    address: str
    country: str
    isin: str = ""
    conid: str = ""
    symbol: str = ""


def _data_file(name: str) -> Path:
    override = paths.data_dir() / name
    return override if override.exists() else paths.PACKAGE_DATA / name


def _parse_companies_xml(data: bytes) -> list[dict]:
    root = SafeET.fromstring(data)
    out = []
    for c in root:
        out.append({child.tag: (child.text or "").strip() for child in c})
    return out


def _companies_from_dicts(items, messages: Messages, source: str) -> list[Payer]:
    out = []
    for item in items:
        name = (item.get("name") or "").strip()
        country = (item.get("country") or "").strip().upper()
        if not name or not country:
            messages.warn("IN-33", f"{source}: podjetje {item.get('symbol') or item.get('isin') or '?'} nima naziva "
                                   f"ali države in je izpuščeno.")
            continue
        out.append(Payer(name=name, tax_number=(item.get("taxNumber") or item.get("tax_number") or "").strip(),
                         address=(item.get("address") or "").strip(), country=country,
                         isin=(item.get("isin") or "").strip(), conid=str(item.get("conid") or "").strip(),
                         symbol=(item.get("symbol") or "").strip()))
    return out


class Reference:
    def __init__(self, local_companies: list[dict], messages: Messages):
        self.messages = messages
        self.local = _companies_from_dicts(local_companies, messages, "ib-edavki.toml")
        try:
            bundled = _parse_companies_xml(_data_file("companies.xml").read_bytes())
        except Exception:  # noqa: BLE001
            bundled = _parse_companies_xml((paths.PACKAGE_DATA / "companies.xml").read_bytes())
        self.bundled = _companies_from_dicts(bundled, Messages(), "companies.xml")
        self.treaties = self._json("treaties.json")
        self.entities = self._json("ib_entities.json")
        self.countries = self._json("countries.json")

    @staticmethod
    def _json(name: str) -> dict:
        try:
            return json.loads(_data_file(name).read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return json.loads((paths.PACKAGE_DATA / name).read_text(encoding="utf-8"))

    # --------------------------------------------------------------- payers (IN-32)
    def payer(self, sec: Security) -> Payer | None:
        sources = (self.local, self.bundled)
        if sec.isin:
            for src in sources:
                for p in src:
                    if p.isin and p.isin == sec.isin:
                        return p
        if sec.conid:
            for src in sources:
                for p in src:
                    if p.conid and p.conid == sec.conid:
                        return p
        if sec.symbol:
            for src in sources:
                for p in src:
                    if p.symbol and p.symbol == sec.symbol \
                            and (not p.isin or not sec.isin or p.isin == sec.isin) \
                            and (not p.conid or not sec.conid or p.conid == sec.conid):
                        return p
        return None

    # --------------------------------------------------------------- treaties
    def dividend_relief(self, country: str) -> str:
        t = self.treaties.get(country)
        return f"{t['mp']}, {t['dividend']}" if isinstance(t, dict) else ""

    def interest_relief(self, country: str) -> str:
        t = self.treaties.get(country)
        return f"{t['mp']}, 2. odstavek 11. člena" if isinstance(t, dict) else ""

    def dividend_rate(self, country: str) -> Decimal | None:
        t = self.treaties.get(country)
        return Decimal(t["dividend_rate"]) if isinstance(t, dict) and t.get("dividend_rate") else None

    def interest_rate(self, country: str) -> Decimal | None:
        t = self.treaties.get(country)
        return Decimal(t["interest_rate"]) if isinstance(t, dict) and t.get("interest_rate") else None

    # --------------------------------------------------------------- IB entities, issuers, countries
    def entity(self, code: str | None) -> Payer | None:
        e = self.entities.get(code or "")
        if not isinstance(e, dict) or code.startswith("_"):
            return None
        return Payer(name=e["name"], tax_number=e.get("id", ""), address=e.get("address", ""), country=e["country"])

    def government(self, country: str) -> Payer | None:
        e = self.entities.get("_government_issuers", {}).get(country)
        if not e:
            return None
        return Payer(name=e["name"], tax_number=e.get("id", ""), address=e.get("address", ""), country=e["country"])

    def country_name(self, code: str) -> str:
        return self.countries.get(code, code)


def update_data(messages: Messages) -> list[str]:
    """IN-31: replace the reference data with newer copies; a file is replaced only if it parses."""
    target = paths.data_dir()
    base = paths.data_url()
    fetched = {}
    for name in FILES:
        url = base + name
        try:
            from .rates import download
            data = download(url)
        except (OSError, urllib.error.URLError, ValueError) as e:
            raise NetworkError("IN-31", f"Podatkov ni bilo mogoče prenesti ({url}: {e}); obstoječi podatki so "
                                        f"ostali nespremenjeni.") from e
        try:
            if name.endswith(".xml"):
                _parse_companies_xml(data)
            else:
                json.loads(data.decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            raise NetworkError("IN-31", f"Prenesena datoteka {name} ni veljavna ({e}); obstoječi podatki so "
                                        f"ostali nespremenjeni.") from e
        fetched[name] = data
    target.mkdir(parents=True, exist_ok=True)
    for name, data in fetched.items():
        (target / name).write_bytes(data)
    return list(fetched)
