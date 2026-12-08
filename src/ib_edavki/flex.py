"""Read IBKR Activity Flex XML reports (docs/spec/01-inputs.md section 1).

Errors that make a report unusable raise InputError (rules IN-05, IN-07, IN-08, IN-13, CLI-31).
"""
from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path

from defusedxml import ElementTree as SafeET
from defusedxml.common import DefusedXmlException

from .actions import split_tail
from .messages import InputError
from .model import (CashRow, CorpActionRow, EaeRow, Inputs, LotRow, Security, Statement, TradeRow,
                    TransferRow)
from .numbers import dec, parse_date, parse_datetime

DATETIME_RE = re.compile(r"^\d{8}(;\d{6})?$")
DATE_RE = re.compile(r"^\d{8}$")

TRADE_REQUIRED = ("assetCategory", "symbol", "conid", "currency", "quantity", "tradePrice", "transactionID")
LOT_REQUIRED = ("transactionID", "quantity")
CASH_REQUIRED = ("type", "amount", "currency", "dateTime", "transactionID", "description")
CA_REQUIRED = ("description", "dateTime", "quantity", "conid")


def report_files(paths) -> list[Path]:
    out = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            out.extend(sorted(x for x in p.iterdir() if x.suffix.lower() == ".xml" and x.is_file()))
        else:
            out.append(p)
    return out


def _require(el, names, where: str, file: str):
    for n in names:
        if n not in el.attrib:
            raise InputError("IN-08", f"{file}: v razdelku {where} manjka atribut '{n}'. V Flex poizvedbi "
                                      f"za razdelek {where} izberite vse stolpce (Select All).")


def _datetime(value: str, file: str, where: str):
    if not DATETIME_RE.match(value or ""):
        raise InputError("IN-07", f"{file}: datum '{value}' v razdelku {where} ni v privzeti obliki "
                                  f"(yyyyMMdd;HHmmss). V nastavitvah Flex poizvedbe izberite privzeto obliko "
                                  f"datuma (yyyyMMdd), časa (HHmmss) in ločilo ';'.")
    return parse_datetime(value)


def _date(value: str, file: str, where: str):
    if not DATE_RE.match(value or ""):
        raise InputError("IN-07", f"{file}: datum '{value}' v razdelku {where} ni v obliki yyyyMMdd. "
                                  f"V nastavitvah Flex poizvedbe izberite privzeto obliko datuma.")
    return parse_date(value)


def _security(a) -> Security:
    g = a.get
    return Security(
        conid=g("conid", "") or "", isin=g("isin", "") or "", cusip=g("cusip", "") or "",
        security_id=g("securityID", "") or "", symbol=(g("symbol", "") or "").strip(),
        description=(g("description", "") or "").strip(), category=g("assetCategory", "") or "",
        sub=g("subCategory", "") or "", currency=g("currency", "") or "",
        multiplier=dec(g("multiplier", "1") or "1"), underlying_conid=g("underlyingConid", "") or "",
        underlying_symbol=g("underlyingSymbol", "") or "", put_call=g("putCall", "") or "",
        strike=g("strike", "") or "", expiry=g("expiry", "") or "", issuer_country=g("issuerCountryCode", "") or "",
        issuer=g("issuer", "") or "")


def _tail_name(description: str) -> str:
    """Security name from a corporate-action text '... (SYMBOL, NAME, ID)'."""
    _, tail = split_tail(description)
    parts = [p.strip() for p in tail[1:-1].split(",")] if tail else []
    return ", ".join(parts[1:-1]) if len(parts) >= 3 else ""


def _notes(value: str) -> frozenset:
    return frozenset(p.strip() for p in (value or "").split(";") if p.strip())


def parse_file(path: Path, inputs: Inputs):
    name = path.name
    try:
        data = path.read_bytes()
    except OSError as e:
        raise InputError("CLI-31", f"{name}: datoteke ni mogoče prebrati ({e.strerror}).") from e
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise InputError("IN-13", f"{name}: datoteka vsebuje DOCTYPE/ENTITY deklaracije, ki jih IBKR ne uporablja; "
                                  f"zaradi varnosti je zavrnjena.")
    try:
        root = SafeET.fromstring(data)
    except (SafeET.ParseError, DefusedXmlException, ValueError) as e:
        raise InputError("CLI-31", f"{name}: ni veljavna XML datoteka ({e}).") from e
    if root.tag != "FlexQueryResponse" or root.find("FlexStatements") is None:
        raise InputError("CLI-31", f"{name}: ni IBKR Activity Flex poročilo (pričakovan element FlexQueryResponse).")
    for st in root.find("FlexStatements"):
        if st.tag != "FlexStatement":
            continue
        _parse_statement(st, name, inputs)


def _parse_statement(st, file: str, inputs: Inputs):
    account = st.get("accountId", "")
    ai = st.find("AccountInformation")
    entity = ai.get("ibEntity") if ai is not None else None
    sections = {c.tag for c in st}
    from_d = parse_date(st.get("fromDate")) if DATE_RE.match(st.get("fromDate", "") or "") else None
    to_d = parse_date(st.get("toDate")) if DATE_RE.match(st.get("toDate", "") or "") else None
    inputs.statements.append(Statement(file, account, entity, from_d, to_d, sections))

    trades = st.find("Trades")
    if trades is not None:
        last = None
        for el in trades:
            a = el.attrib
            if el.tag == "Trade":
                lvl = a.get("levelOfDetail", "EXECUTION")
                if lvl not in ("EXECUTION", ""):
                    last = None
                    continue
                _require(el, TRADE_REQUIRED, "Trades", file)
                if a.get("dateTime"):
                    when = _datetime(a["dateTime"], file, "Trades")
                else:
                    _require(el, ("tradeDate",), "Trades", file)
                    when = parse_datetime(_date(a["tradeDate"], file, "Trades").strftime("%Y%m%d"),
                                          a.get("tradeTime", "") or "000000")
                if a.get("tradeDate"):
                    td = _date(a["tradeDate"], file, "Trades")
                    when = when.replace(year=td.year, month=td.month, day=td.day)
                last = TradeRow(
                    file=file, account=a.get("accountId", account), security=_security(a), dt=when,
                    quantity=dec(a["quantity"]), price=dec(a["tradePrice"]), tid=a["transactionID"],
                    trade_id=a.get("tradeID", ""), order_id=a.get("ibOrderID", "") or "",
                    open_close=a.get("openCloseIndicator", ""), notes=_notes(a.get("notes", "")),
                    ttype=a.get("transactionType", ""), orig_trade_id=a.get("origTradeID", "") or "",
                    accrued=dec(a.get("accruedInt", "0") or "0"))
                inputs.trades.append(last)
            elif el.tag == "Lot":
                if last is None:
                    raise InputError("IN-05", f"{file}: vrstica Lot (zaprti lot) brez predhodne vrstice Trade v "
                                              f"razdelku Trades. Poročilo je okrnjeno ali ročno spremenjeno.")
                _require(el, LOT_REQUIRED, "Trades/Lot", file)
                od = a.get("openDateTime", "") or ""
                open_dt = _datetime(od, file, "Trades/Lot") if od else None
                cost = a.get("cost", "")
                last.lots.append(LotRow(tid=a.get("transactionID", "") or "", open_dt=open_dt,
                                        quantity=dec(a["quantity"]), cost=dec(cost) if cost not in ("", None) else None,
                                        security=_security(a)))

    cas = st.find("CorporateActions")
    if cas is not None:
        for el in cas:
            a = el.attrib
            if el.tag != "CorporateAction" or a.get("levelOfDetail", "DETAIL") not in ("DETAIL", ""):
                continue
            _require(el, CA_REQUIRED, "CorporateActions", file)
            raw = a["dateTime"]
            if ";" in raw:
                when = _datetime(raw, file, "CorporateActions")
            else:  # date-only rows: IBKR's corporate actions take effect at 20:25
                when = parse_datetime(_date(raw, file, "CorporateActions").strftime("%Y%m%d"), "202500")
            inputs.corporate_actions.append(CorpActionRow(
                file=file, account=a.get("accountId", account),
                security=replace(_security(a), description=_tail_name(a.get("description", ""))),
                ctype=a.get("type", ""),
                description=a.get("description", ""), action_id=a.get("actionID", "") or "",
                tid=a.get("transactionID", "") or "", dt=when,
                quantity=dec(a["quantity"]), proceeds=dec(a.get("proceeds", "0") or "0"),
                value=dec(a.get("value", "0") or "0")))

    cash = st.find("CashTransactions")
    if cash is not None:
        for el in cash:
            a = el.attrib
            if el.tag != "CashTransaction":
                continue
            if a.get("levelOfDetail", "DETAIL") == "SUMMARY" or not a.get("transactionID"):
                continue
            _require(el, CASH_REQUIRED, "CashTransactions", file)
            sec = replace(_security(a), description="") if (a.get("conid") or a.get("isin") or a.get("symbol")) \
                else None
            rd = a.get("reportDate", "")
            inputs.cash.append(CashRow(
                file=file, account=a.get("accountId", account), security=sec, ctype=a["type"],
                description=a.get("description", ""), action_id=a.get("actionID", "") or "",
                tid=a["transactionID"], dt=_datetime(a["dateTime"], file, "CashTransactions"),
                report_date=parse_date(rd) if DATE_RE.match(rd or "") else None,
                amount=dec(a["amount"]), currency=a["currency"]))

    tr = st.find("Transfers")
    if tr is not None:
        for el in tr:
            a = el.attrib
            if el.tag != "Transfer":
                continue
            when = a.get("dateTime") or a.get("date") or ""
            inputs.transfers.append(TransferRow(
                file=file, account=a.get("accountId", account), security=_security(a), ttype=a.get("type", ""),
                direction=a.get("direction", ""), dt=_datetime(when, file, "Transfers"),
                quantity=dec(a.get("quantity", "0")), tid=a.get("transactionID", "") or "",
                company=a.get("company", "") or "", other_account=a.get("account", "") or ""))

    eae = st.find("OptionEAE")
    if eae is not None:
        for el in eae:
            a = el.attrib
            if el.tag != "OptionEAE":
                continue
            when = a.get("date", "")
            inputs.eae.append(EaeRow(
                file=file, account=a.get("accountId", account), security=_security(a),
                ttype=a.get("transactionType", ""), date=_date(when, file, "OptionEAE"),
                quantity=dec(a.get("quantity", "0")), price=dec(a.get("tradePrice", "0") or "0"),
                proceeds=dec(a.get("proceeds", "0") or "0"), trade_id=a.get("tradeID", "") or ""))

    infos = st.find("SecuritiesInfo")
    if infos is not None:
        for el in infos:
            if el.tag != "SecurityInfo":
                continue
            sec = _security(el.attrib)
            if sec.conid:
                inputs.securities.setdefault(sec.conid, sec)
                m = el.get("maturity", "")
                if DATE_RE.match(m or ""):
                    inputs.maturities.setdefault(sec.conid, parse_date(m))


def _dedupe(rows, key):
    seen = set()
    out = []
    for r in rows:
        k = key(r)
        if k in seen:
            continue
        seen.add(k)
        out.append(r)
    return out


def _remove_cancelled(trades: list[TradeRow]) -> list[TradeRow]:
    """IN-10: a cancellation row and the trade it cancels are both dropped."""
    cancels = [t for t in trades if t.cancelled_marker]
    if not cancels:
        return trades
    drop = set()
    for c in cancels:
        drop.add(id(c))
        for t in trades:
            if id(t) in drop or t.cancelled_marker:
                continue
            same = (c.orig_trade_id and t.trade_id == c.orig_trade_id) or (
                not c.orig_trade_id and t.account == c.account and t.security.conid == c.security.conid
                and t.quantity == -c.quantity and t.price == c.price)
            if same:
                drop.add(id(t))
                break
    return [t for t in trades if id(t) not in drop]


def read_reports(paths) -> Inputs:
    """Parse all reports, drop duplicates (IN-03) and cancelled trades (IN-10)."""
    inputs = Inputs()
    files = report_files(paths)
    if not files:
        raise InputError("CLI-31", "Ni podanih IBKR poročil.")
    for f in files:
        parse_file(f, inputs)
    inputs.trades = _remove_cancelled(_dedupe(inputs.trades, lambda t: (t.account, t.tid, t.security.conid)))
    inputs.cash = _dedupe(inputs.cash, lambda c: (c.account, c.tid))
    inputs.corporate_actions = _dedupe(
        inputs.corporate_actions,
        lambda c: (c.account, c.tid) if c.tid else (c.account, c.action_id, c.security.conid, c.dt, c.quantity))
    inputs.transfers = _dedupe(inputs.transfers,
                               lambda t: (t.account, t.tid) if t.tid else (t.account, t.security.conid, t.dt, t.quantity))
    inputs.eae = _dedupe(inputs.eae, lambda e: (e.account, e.security.conid, e.ttype, e.date, e.quantity, e.proceeds,
                                                e.trade_id))
    seen_st = set()
    stmts = []
    for s in inputs.statements:
        k = (s.account, s.from_date, s.to_date, s.file)
        if k not in seen_st:
            seen_st.add(k)
            stmts.append(s)
    inputs.statements = stmts
    return inputs
