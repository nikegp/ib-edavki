"""Write the four eDavki XML documents and validate them against the official schemas."""
from __future__ import annotations

import datetime as dt
from functools import lru_cache
from typing import Callable

from lxml import etree

from . import paths
from .capital import CapitalList
from .config import Taxpayer
from .income import IncomeRow
from .numbers import fmt, money

EDP = "http://edavki.durs.si/Documents/Schemas/EDP-Common-1.xsd"
NS = {
    "Doh-KDVP": "http://edavki.durs.si/Documents/Schemas/Doh_KDVP_9.xsd",
    "D-IFI": "http://edavki.durs.si/Documents/Schemas/D_IFI_4.xsd",
    "Doh-Div": "http://edavki.durs.si/Documents/Schemas/Doh_Div_3.xsd",
    "Doh-Obr": "http://edavki.durs.si/Documents/Schemas/Doh_Obr_2.xsd",
}
XSD = {"Doh-KDVP": "Doh_KDVP_9.xsd", "D-IFI": "D_IFI_4.xsd", "Doh-Div": "Doh_Div_3.xsd", "Doh-Obr": "Doh_Obr_2.xsd"}

DateShift = Callable[[dt.date], dt.date]


def qty(v) -> str:
    return fmt(v, 4, 8)


def unit(v) -> str:
    return fmt(v, 4, 8)


def stock(v) -> str:
    return fmt(v, 4, 8, signed=True)


def bool_(v: bool) -> str:
    return "true" if v else "false"


class Doc:
    def __init__(self, form: str):
        self.ns = NS[form]
        self.form = form
        self.root = etree.Element(self.q("Envelope"), nsmap={None: self.ns, "edp": EDP})

    def q(self, tag):
        return f"{{{self.ns}}}{tag}"

    @staticmethod
    def e(tag):
        return f"{{{EDP}}}{tag}"

    def sub(self, parent, tag, text=None, edp=False):
        el = etree.SubElement(parent, self.e(tag) if edp else self.q(tag))
        if text is not None:
            el.text = str(text)
        return el

    def header(self, tp: Taxpayer, workflow: bool):
        h = self.sub(self.root, "Header", edp=True)
        t = self.sub(h, "taxpayer", edp=True)
        self.sub(t, "taxNumber", tp.tax_number, edp=True)
        self.sub(t, "taxpayerType", "FO", edp=True)
        self.sub(t, "name", tp.name, edp=True)
        self.sub(t, "address1", tp.address, edp=True)
        self.sub(t, "city", tp.city, edp=True)
        self.sub(t, "postNumber", tp.post_number, edp=True)
        self.sub(t, "postName", tp.post_name, edp=True)
        if workflow:
            w = self.sub(h, "Workflow", edp=True)
            self.sub(w, "DocumentWorkflowID", "O", edp=True)
        self.sub(self.root, "AttachmentList", edp=True)
        self.sub(self.root, "Signatures", edp=True)

    def bytes(self) -> bytes:
        return etree.tostring(self.root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


@lru_cache(maxsize=None)
def _schema(form: str):
    return etree.XMLSchema(etree.parse(str(paths.SCHEMAS / XSD[form])))


def validate(form: str, data: bytes) -> list[str]:
    schema = _schema(form)
    doc = etree.fromstring(data)
    if schema.validate(doc):
        return []
    return [f"{e.line}: {e.message}" for e in schema.error_log]


def _d(day: dt.date, shift: DateShift) -> str:
    return shift(day).isoformat()


def kdvp(tp: Taxpayer, year: int, lists: list[CapitalList], shift: DateShift) -> bytes:
    doc = Doc("Doh-KDVP")
    doc.header(tp, workflow=False)
    body = doc.sub(doc.root, "body")
    doc.sub(body, "bodyContent", edp=True)
    main = doc.sub(body, "Doh_KDVP")
    k = doc.sub(main, "KDVP")
    y = shift(dt.date(year, 1, 1)).year
    doc.sub(k, "DocumentWorkflowID", "O")
    doc.sub(k, "Year", y)
    doc.sub(k, "PeriodStart", f"{y}-01-01")
    doc.sub(k, "PeriodEnd", f"{y}-12-31")
    doc.sub(k, "IsResident", bool_(tp.resident))
    if tp.phone:
        doc.sub(k, "TelephoneNumber", tp.phone)
    doc.sub(k, "SecurityCount", sum(1 for l in lists if l.side == "long"))
    doc.sub(k, "SecurityShortCount", sum(1 for l in lists if l.side == "short"))
    doc.sub(k, "SecurityWithContractCount", 0)
    doc.sub(k, "SecurityWithContractShortCount", 0)
    doc.sub(k, "ShareCount", 0)
    if tp.email:
        doc.sub(k, "Email", tp.email)
    for lst in lists:
        item = doc.sub(main, "KDVPItem")
        doc.sub(item, "InventoryListType", lst.type_id)
        doc.sub(item, "Name", lst.name)
        for flag in ("HasForeignTax", "HasLossTransfer", "ForeignTransfer", "TaxDecreaseConformance"):
            doc.sub(item, flag, "false")
        sec = doc.sub(item, "Securities" if lst.side == "long" else "SecuritiesShort")
        if lst.isin:
            doc.sub(sec, "ISIN", lst.isin)
        if lst.code:
            doc.sub(sec, "Code", lst.code)
        doc.sub(sec, "Name", lst.name)
        doc.sub(sec, "IsFond", bool_(lst.instrument.is_fund))
        for i, r in enumerate(lst.rows):
            row = doc.sub(sec, "Row")
            doc.sub(row, "ID", i)
            if r.kind == "P":
                p = doc.sub(row, "Purchase")
                doc.sub(p, "F1", _d(r.date, shift))
                doc.sub(p, "F2", r.code or ("B" if lst.side == "long" else "A"))
                doc.sub(p, "F3", qty(r.qty))
                doc.sub(p, "F4", unit(r.eur))
                doc.sub(p, "F5", fmt(r.gift_tax, 4, 4))
            else:
                s = doc.sub(row, "Sale")
                doc.sub(s, "F6", _d(r.date, shift))
                doc.sub(s, "F7", qty(r.qty))
                doc.sub(s, "F9", unit(r.eur))
            doc.sub(row, "F8", stock(r.stock))
    return doc.bytes()


def difi(tp: Taxpayer, year: int, lists: list[CapitalList], shift: DateShift) -> bytes:
    doc = Doc("D-IFI")
    doc.header(tp, workflow=True)
    body = doc.sub(doc.root, "body")
    doc.sub(body, "bodyContent", edp=True)
    main = doc.sub(body, "D_IFI")
    y = shift(dt.date(year, 1, 1)).year
    doc.sub(main, "PeriodStart", f"{y}-01-01")
    doc.sub(main, "PeriodEnd", f"{y}-12-31")
    if tp.phone:
        doc.sub(main, "TelephoneNumber", tp.phone)
    if tp.email:
        doc.sub(main, "Email", tp.email)
    for lst in lists:
        item = doc.sub(main, "TItem")
        doc.sub(item, "TypeId", lst.type_id)
        doc.sub(item, "Type", lst.ifi_type)
        doc.sub(item, "TypeName", lst.ifi_type_name)
        doc.sub(item, "Name", lst.name)
        if lst.code:
            doc.sub(item, "Code", lst.code)
        if lst.isin:
            doc.sub(item, "ISIN", lst.isin)
        doc.sub(item, "HasForeignTax", "false")
        long_side = lst.side == "long"
        for r in lst.rows:
            sub = doc.sub(item, "TSubItem" if long_side else "TShortSubItem")
            if long_side:
                if r.kind == "P":
                    p = doc.sub(sub, "Purchase")
                    doc.sub(p, "F1", _d(r.date, shift))
                    doc.sub(p, "F2", r.code or "A")
                    doc.sub(p, "F3", qty(r.qty))
                    doc.sub(p, "F4", unit(r.eur))
                    doc.sub(p, "F9", bool_(bool(r.leverage)))
                else:
                    s = doc.sub(sub, "Sale")
                    doc.sub(s, "F5", _d(r.date, shift))
                    doc.sub(s, "F6", qty(r.qty))
                    doc.sub(s, "F7", unit(r.eur))
            else:
                if r.kind == "S":
                    s = doc.sub(sub, "Sale")
                    doc.sub(s, "F1", _d(r.date, shift))
                    doc.sub(s, "F2", qty(r.qty))
                    doc.sub(s, "F3", unit(r.eur))
                    doc.sub(s, "F9", bool_(bool(r.leverage)))
                else:
                    p = doc.sub(sub, "Purchase")
                    doc.sub(p, "F4", _d(r.date, shift))
                    doc.sub(p, "F5", r.code or "A")
                    doc.sub(p, "F6", qty(r.qty))
                    doc.sub(p, "F7", unit(r.eur))
            doc.sub(sub, "F8", stock(r.stock))
    return doc.bytes()


def div(tp: Taxpayer, year: int, rows: list[IncomeRow], shift: DateShift) -> bytes:
    doc = Doc("Doh-Div")
    doc.header(tp, workflow=True)
    body = doc.sub(doc.root, "body")
    main = doc.sub(body, "Doh_Div")
    doc.sub(main, "Period", shift(dt.date(year, 1, 1)).year)
    if tp.email:
        doc.sub(main, "EmailAddress", tp.email)
    if tp.phone:
        doc.sub(main, "PhoneNumber", tp.phone)
    doc.sub(main, "ResidentCountry", tp.resident_country)
    doc.sub(main, "IsResident", bool_(tp.resident))
    doc.sub(main, "SelfReport", "false")
    doc.sub(main, "WfTypeU", "false")
    for r in rows:
        d = doc.sub(body, "Dividend")
        doc.sub(d, "Date", _d(r.date, shift))
        if r.payer.tax_number:
            doc.sub(d, "PayerIdentificationNumber", r.payer.tax_number)
        doc.sub(d, "PayerName", r.payer.name)
        doc.sub(d, "PayerAddress", r.payer.address or r.payer.name)
        doc.sub(d, "PayerCountry", r.payer.country)
        doc.sub(d, "Type", r.type)
        doc.sub(d, "Value", money(r.value))
        doc.sub(d, "ForeignTax", money(r.tax))
        doc.sub(d, "SourceCountry", r.source_country or r.payer.country)
        doc.sub(d, "ReliefStatement", r.relief[:100] if r.relief else "")
    return doc.bytes()


def obr(tp: Taxpayer, year: int, rows: list[IncomeRow], shift: DateShift) -> bytes:
    doc = Doc("Doh-Obr")
    doc.header(tp, workflow=False)
    body = doc.sub(doc.root, "body")
    doc.sub(body, "bodyContent", edp=True)
    main = doc.sub(body, "Doh_Obr")
    doc.sub(main, "SelfReport", "false")
    doc.sub(main, "WfTypeU", "false")
    doc.sub(main, "Period", shift(dt.date(year, 1, 1)).year)
    doc.sub(main, "DocumentWorkflowID", "O")
    if tp.email:
        doc.sub(main, "Email", tp.email)
    if tp.phone:
        doc.sub(main, "TelephoneNumber", tp.phone)
    doc.sub(main, "ResidentOfRepublicOfSlovenia", bool_(tp.resident))
    doc.sub(main, "Country", tp.resident_country)
    for r in rows:
        i = doc.sub(main, "Interest")
        doc.sub(i, "Date", _d(r.date, shift))
        if r.payer.tax_number:
            doc.sub(i, "IdentificationNumber", r.payer.tax_number[:30])
        doc.sub(i, "Name", r.payer.name)
        doc.sub(i, "Address", r.payer.address or r.payer.name)
        doc.sub(i, "Country", r.payer.country)
        doc.sub(i, "Type", r.type)
        doc.sub(i, "Value", money(r.value))
        doc.sub(i, "ForeignTax", money(r.tax))
        doc.sub(i, "Country2", r.source_country or r.payer.country)
        if r.relief:
            doc.sub(i, "ReliefStatement", r.relief[:100])
    return doc.bytes()
