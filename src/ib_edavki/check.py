"""The `check` command: what do the reports contain? (CLI-04)"""
from __future__ import annotations

from collections import defaultdict

from . import flex

RECOMMENDED = ("AccountInformation", "Trades", "CorporateActions", "CashTransactions", "Transfers", "OptionEAE",
               "SecuritiesInfo")


def run(report_paths) -> list[str]:
    inputs = flex.read_reports(report_paths)
    lines = []
    by_account = defaultdict(list)
    for s in inputs.statements:
        by_account[s.account].append(s)
    lines.append(f"Poročila: {len(flex.report_files(report_paths))}, izpiski: {len(inputs.statements)}, "
                 f"računi: {len(by_account)}")
    for account, stmts in sorted(by_account.items()):
        entity = next((s.entity for s in stmts if s.entity), None) or "entiteta neznana"
        lines.append(f"Račun {account} ({entity})")
        periods = sorted({(s.from_date, s.to_date) for s in stmts if s.from_date and s.to_date})
        for a, b in periods:
            lines.append(f"  obdobje {a} - {b}")
        years = sorted({y for a, b in periods for y in range(a.year, b.year + 1)})
        if years:
            gaps = [y for y in range(years[0], years[-1] + 1) if y not in years]
            for y in gaps:
                lines.append(f"  OPOZORILO [CLI-04] ni poročila za leto {y}")
        sections = set().union(*(s.sections for s in stmts))
        missing = [x for x in RECOMMENDED if x not in sections]
        if missing:
            lines.append("  OPOZORILO [CLI-04] manjkajoči priporočeni razdelki: " + ", ".join(missing))
    trades = defaultdict(int)
    for t in inputs.trades:
        trades[t.security.category] += 1
    lines.append("Posli po vrstah: " + (", ".join(f"{k or '?'} {v}" for k, v in sorted(trades.items())) or "ni poslov"))
    cash = defaultdict(int)
    for c in inputs.cash:
        cash[c.ctype] += 1
    lines.append("Denarne transakcije: " + (", ".join(f"{k} {v}" for k, v in sorted(cash.items())) or "ni"))
    lines.append(f"Korporacijski dogodki: {len(inputs.corporate_actions)}, prenosi: {len(inputs.transfers)}")
    return lines
