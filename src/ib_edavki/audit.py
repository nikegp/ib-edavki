"""Audit report porocilo.csv / porocilo.html (CLI-20, CLI-20a): one line per XML row."""
from __future__ import annotations

import csv
import html
import io

from .capital import CapitalList
from .income import IncomeRow
from .numbers import plain, round_to

COLUMNS = ["form", "list", "kind", "date", "quantity", "unit_price", "currency", "rate", "rate_date",
           "unit_value_eur", "account", "transaction_ids", "notes"]


def _n(v, places=8) -> str:
    return "" if v is None else plain(round_to(v, places))


def rows(kdvp: list[CapitalList], ifi: list[CapitalList], div: list[IncomeRow], obr: list[IncomeRow], shift) -> list[dict]:
    out = []
    for form, lists in (("Doh-KDVP", kdvp), ("D-IFI", ifi)):
        for lst in lists:
            for r in lst.rows:
                out.append({
                    "form": form, "list": f"{lst.type_id} {lst.name}", "kind": "purchase" if r.kind == "P" else "sale",
                    "date": shift(r.date).isoformat(), "quantity": _n(r.qty), "unit_price": _n(r.unit),
                    "currency": r.currency, "rate": _n(r.rate, 6), "rate_date": r.rate_date.isoformat() if r.rate_date else "",
                    "unit_value_eur": _n(r.eur), "account": r.account, "transaction_ids": " ".join(t for t in r.tids if t),
                    "notes": "; ".join(dict.fromkeys(r.notes)),
                })
    for form, kind, items in (("Doh-Div", "dividend", div), ("Doh-Obr", "interest", obr)):
        for r in items:
            currencies = {p.currency for p in r.parts}
            single = len(currencies) == 1 and len({p.rate for p in r.parts}) == 1
            p0 = r.parts[0] if r.parts else None
            gross = sum((p.amount for p in r.parts), 0)
            tax = sum((p.tax for p in r.parts), 0)
            notes = [f"izplačevalec {r.payer.name} ({r.payer.country})", f"tuji davek {plain(round_to(tax, 8))}"]
            for p in r.parts:
                notes.extend(p.notes)
            out.append({
                "form": form, "list": r.label, "kind": kind, "date": shift(r.date).isoformat(), "quantity": "",
                "unit_price": _n(gross) if single else "", "currency": p0.currency if single and p0 else "EUR",
                "rate": _n(p0.rate, 6) if single and p0 else "",
                "rate_date": p0.rate_date.isoformat() if single and p0 and p0.rate_date else "",
                "unit_value_eur": plain(r.value), "account": " ".join(sorted({p.account for p in r.parts})),
                "transaction_ids": " ".join(t for p in r.parts for t in p.tids if t),
                "notes": "; ".join(dict.fromkeys(notes)),
            })
    return out


def to_csv(items: list[dict]) -> bytes:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(items)
    return buf.getvalue().encode("utf-8")


def to_html(items: list[dict], title: str, messages: list[str]) -> bytes:
    esc = html.escape
    head = "".join(f"<th>{esc(c)}</th>" for c in COLUMNS)
    body = "".join("<tr>" + "".join(f"<td>{esc(str(r[c]))}</td>" for c in COLUMNS) + "</tr>" for r in items)
    msgs = "".join(f"<li>{esc(m)}</li>" for m in messages) or "<li>Ni sporočil.</li>"
    page = f"""<!doctype html>
<html lang="sl"><head><meta charset="utf-8"><title>{esc(title)}</title>
<style>
body{{font-family:system-ui,sans-serif;margin:24px;color:#1b2422;background:#fff}}
table{{border-collapse:collapse;font-size:13px}} th,td{{border:1px solid #ccd5d2;padding:4px 6px;text-align:left}}
th{{background:#eef3f1}} td{{font-variant-numeric:tabular-nums}} h1{{font-size:20px}} h2{{font-size:16px;margin-top:28px}}
</style></head><body>
<h1>{esc(title)}</h1>
<h2>Sporočila</h2><ul>{msgs}</ul>
<h2>Vrstice napovedi</h2>
<div style="overflow-x:auto"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>
</body></html>
"""
    return page.encode("utf-8")
