"""Read the four eDavki XML forms into plain Python objects for assertions.

Parsing ignores namespaces, so the same view works for any generator. Numbers become Decimal,
dates stay ISO strings.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"
SCHEMAS = {"Doh-KDVP": "Doh_KDVP_9.xsd", "D-IFI": "D_IFI_4.xsd", "Doh-Div": "Doh_Div_3.xsd", "Doh-Obr": "Doh_Obr_2.xsd"}


def parse(data: bytes) -> ET.Element:
    root = ET.fromstring(data)
    for e in root.iter():
        if isinstance(e.tag, str) and "}" in e.tag:
            e.tag = e.tag.split("}", 1)[1]
    return root


def txt(el, path):
    if el is None:
        return None
    f = el.find(path)
    return None if f is None else (f.text or "")


def dnum(s):
    return None if s in (None, "") else Decimal(s)


def children_text(el) -> dict:
    return {} if el is None else {c.tag: (c.text or "") for c in el if len(c) == 0}


def taxpayer(root) -> dict:
    return children_text(root.find("Header/taxpayer"))


def schema_errors(form: str, data: bytes) -> list[str]:
    """Validate against the official XSD. Returns error strings; raises ImportError without lxml."""
    from lxml import etree  # noqa: PLC0415

    schema = etree.XMLSchema(etree.parse(str(SCHEMA_DIR / SCHEMAS[form])))
    doc = etree.fromstring(data)
    if schema.validate(doc):
        return []
    return [f"line {e.line}: {e.message}" for e in schema.error_log]


# ----------------------------------------------------------------------------- Doh-KDVP


@dataclass
class KRow:
    id: str
    kind: str            # "P" purchase / "S" sale
    date: str
    qty: Decimal
    value: Decimal | None
    code: str | None     # F2
    gift_tax: Decimal | None
    stock: Decimal | None
    f10: str | None
    f11: str | None


@dataclass
class KList:
    type: str            # PLVP, PLVPSHORT, ...
    item: dict           # KDVPItem flags (Name, HasForeignTax, ...)
    isin: str | None
    code: str | None
    name: str | None
    is_fond: str | None
    rows: list[KRow]

    @property
    def purchases(self):
        return [r for r in self.rows if r.kind == "P"]

    @property
    def sales(self):
        return [r for r in self.rows if r.kind == "S"]

    @property
    def final_stock(self):
        return self.rows[-1].stock if self.rows else None

    def summary(self):
        return [(r.kind, r.date, r.qty, r.value) for r in self.rows]


@dataclass
class Kdvp:
    root: ET.Element
    header: dict
    workflow: str | None
    lists: list[KList]
    taxpayer: dict

    def find(self, *, isin=None, code=None, name=None, type=None) -> list[KList]:
        out = []
        for l in self.lists:
            if isin is not None and l.isin != isin:
                continue
            if code is not None and l.code != code:
                continue
            if name is not None and name not in (l.name or "") and name not in (l.item.get("Name") or ""):
                continue
            if type is not None and l.type != type:
                continue
            out.append(l)
        return out

    def one(self, **kw) -> KList:
        found = self.find(**kw)
        assert len(found) == 1, f"expected one list for {kw}, found {len(found)}: {[(l.type, l.isin, l.code) for l in self.lists]}"
        return found[0]

    def long(self, isin) -> KList:
        return self.one(isin=isin, type="PLVP")

    def short(self, isin) -> KList:
        return self.one(isin=isin, type="PLVPSHORT")


def kdvp(data: bytes) -> Kdvp:
    root = parse(data)
    doc = root.find("body/Doh_KDVP")
    header = children_text(doc.find("KDVP"))
    lists = []
    for item in doc.findall("KDVPItem"):
        body = None
        for tag in ("Securities", "SecuritiesShort", "SecuritiesWithContract", "SecuritiesWithContractShort",
                    "Shares", "SecuritiesCapitalReduction"):
            body = item.find(tag)
            if body is not None:
                break
        rows = []
        for r in body.findall("Row") if body is not None else []:
            p, s = r.find("Purchase"), r.find("Sale")
            if p is not None:
                rows.append(KRow(txt(r, "ID"), "P", txt(p, "F1"), dnum(txt(p, "F3")), dnum(txt(p, "F4")),
                                 txt(p, "F2"), dnum(txt(p, "F5")), dnum(txt(r, "F8")), None, txt(p, "F11")))
            else:
                rows.append(KRow(txt(r, "ID"), "S", txt(s, "F6"), dnum(txt(s, "F7")), dnum(txt(s, "F9")), None,
                                 None, dnum(txt(r, "F8")), txt(s, "F10"), None))
        lists.append(KList(txt(item, "InventoryListType"), children_text(item), txt(body, "ISIN"),
                           txt(body, "Code"), txt(body, "Name"), txt(body, "IsFond"), rows))
    return Kdvp(root, header, header.get("DocumentWorkflowID"), lists, taxpayer(root))


# ----------------------------------------------------------------------------- D-IFI


@dataclass
class IRow:
    kind: str            # "P" acquisition / "S" disposal
    date: str
    qty: Decimal
    value: Decimal | None
    code: str | None
    leverage: str | None
    stock: Decimal | None


@dataclass
class IList:
    type_id: str
    type: str | None
    type_name: str | None
    name: str | None
    code: str | None
    isin: str | None
    item: dict
    rows: list[IRow]

    @property
    def purchases(self):
        return [r for r in self.rows if r.kind == "P"]

    @property
    def sales(self):
        return [r for r in self.rows if r.kind == "S"]

    @property
    def final_stock(self):
        return self.rows[-1].stock if self.rows else None


@dataclass
class Difi:
    root: ET.Element
    header: dict
    workflow: str | None
    lists: list[IList]
    taxpayer: dict

    def find(self, *, name=None, type_id=None, code=None) -> list[IList]:
        return [l for l in self.lists
                if (name is None or name in (l.name or ""))
                and (type_id is None or l.type_id == type_id)
                and (code is None or l.code == code)]

    def one(self, **kw) -> IList:
        found = self.find(**kw)
        assert len(found) == 1, f"expected one list for {kw}, found {[(l.type_id, l.name) for l in self.lists]}"
        return found[0]


def difi(data: bytes) -> Difi:
    root = parse(data)
    doc = root.find("body/D_IFI")
    lists = []
    for item in doc.findall("TItem"):
        rows = []
        for r in item.findall("TSubItem"):
            p, s = r.find("Purchase"), r.find("Sale")
            if p is not None:
                rows.append(IRow("P", txt(p, "F1"), dnum(txt(p, "F3")), dnum(txt(p, "F4")), txt(p, "F2"),
                                 txt(p, "F9"), dnum(txt(r, "F8"))))
            else:
                rows.append(IRow("S", txt(s, "F5"), dnum(txt(s, "F6")), dnum(txt(s, "F7")), None, None,
                                 dnum(txt(r, "F8"))))
        for r in item.findall("TShortSubItem"):
            p, s = r.find("Purchase"), r.find("Sale")
            if s is not None:
                rows.append(IRow("S", txt(s, "F1"), dnum(txt(s, "F2")), dnum(txt(s, "F3")), None, txt(s, "F9"),
                                 dnum(txt(r, "F8"))))
            else:
                rows.append(IRow("P", txt(p, "F4"), dnum(txt(p, "F6")), dnum(txt(p, "F7")), txt(p, "F5"), None,
                                 dnum(txt(r, "F8"))))
        lists.append(IList(txt(item, "TypeId"), txt(item, "Type"), txt(item, "TypeName"), txt(item, "Name"),
                           txt(item, "Code"), txt(item, "ISIN"), children_text(item), rows))
    workflow = txt(root, "Header/Workflow/DocumentWorkflowID")
    return Difi(root, children_text(doc), workflow, lists, taxpayer(root))


# ----------------------------------------------------------------------------- Doh-Div / Doh-Obr


@dataclass
class Income:
    rows: list[dict]
    header: dict
    workflow: str | None
    taxpayer: dict
    root: ET.Element

    def where(self, **kw) -> list[dict]:
        return [r for r in self.rows if all(r.get(k) == v for k, v in kw.items())]

    def one(self, **kw) -> dict:
        found = self.where(**kw)
        assert len(found) == 1, f"expected one row for {kw}, found {len(found)}: {self.rows}"
        return found[0]

    def total(self, field="Value") -> Decimal:
        return sum((Decimal(r[field]) for r in self.rows if r.get(field)), Decimal(0))


def _income_rows(elements) -> list[dict]:
    out = []
    for e in elements:
        d = {c.tag: (c.text or "") for c in e}
        for k in ("Value", "ForeignTax"):
            if k in d and d[k] != "":
                d[k + "_d"] = Decimal(d[k])
        out.append(d)
    return out


def div(data: bytes) -> Income:
    root = parse(data)
    body = root.find("body")
    return Income(_income_rows(body.findall("Dividend")), children_text(body.find("Doh_Div")),
                  txt(root, "Header/Workflow/DocumentWorkflowID"), taxpayer(root), root)


def obr(data: bytes) -> Income:
    root = parse(data)
    doc = root.find("body/Doh_Obr")
    header = children_text(doc)
    return Income(_income_rows(doc.findall("Interest")), header, header.get("DocumentWorkflowID"),
                  taxpayer(root), root)


PARSERS = {"Doh-KDVP": kdvp, "D-IFI": difi, "Doh-Div": div, "Doh-Obr": obr}
