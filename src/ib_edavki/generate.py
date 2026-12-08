"""The `generate` command: reports + configuration -> eDavki XML files (docs/spec/07-cli-and-outputs.md)."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from pathlib import Path

from . import actions as A
from . import audit, config as cfg, flex, rates as rates_mod, xmlforms
from .capital import CapitalBuilder
from .income import IncomeBuilder
from .instruments import Registry
from .ledger import Ledger
from .messages import Messages
from .numbers import add_years
from .reference import Reference

FORMS = ("Doh-KDVP", "D-IFI", "Doh-Div", "Doh-Obr")


@dataclass
class Outcome:
    written: dict = field(default_factory=dict)     # file name -> bytes
    summary: list = field(default_factory=list)
    messages: Messages = field(default_factory=Messages)


def _needed_until(inputs, config, year: int) -> dt.date | None:
    """Last date that needs an exchange rate: foreign-currency events up to the end of the tax year."""
    dates = [t.date for t in inputs.trades if t.security.currency not in ("EUR", "")]
    dates += [c.date for c in inputs.cash if c.currency not in ("EUR", "")]
    dates += [c.date for c in inputs.corporate_actions if c.security.currency not in ("EUR", "")]
    dates += [l.date for l in config.lots if l.currency != "EUR"]
    dates = [d for d in dates if d.year <= year]
    return max(dates) if dates else None


def make_shift(year: int, preview: bool, today: dt.date):
    if not preview:
        return lambda d: d
    years = (today.year - 1) - year
    return lambda d: add_years(d, years)


def run(report_paths, config_path: Path, year: int, out_dir: Path, rates_file: Path | None, preview: bool,
        today: dt.date | None = None) -> Outcome:
    today = today or dt.date.today()
    out = Outcome()
    messages = out.messages
    config = cfg.load(config_path)
    inputs = flex.read_reports(report_paths)
    actions = A.group_actions(inputs.corporate_actions)
    registry = Registry(inputs, actions, config)
    rates = rates_mod.load(rates_file, _needed_until(inputs, config, year), today)
    registry.update_labels(dt.datetime(year, 12, 31, 23, 59, 59), inputs.trades, actions)
    ledger = Ledger(inputs, config, registry, actions, year, messages).run()
    kdvp_lists, ifi_lists = CapitalBuilder(ledger, rates, config.options, messages).build()
    reference = Reference(config.companies, messages)
    income = IncomeBuilder(inputs, config, registry, actions, ledger, rates, reference, messages, year)
    div_rows = income.dividends()
    obr_rows = income.interest()

    shift = make_shift(year, preview, today)
    tp = config.taxpayer
    docs = {}
    if kdvp_lists:
        docs["Doh-KDVP"] = xmlforms.kdvp(tp, year, kdvp_lists, shift)
    if ifi_lists:
        docs["D-IFI"] = xmlforms.difi(tp, year, ifi_lists, shift)
    if div_rows:
        docs["Doh-Div"] = xmlforms.div(tp, year, div_rows, shift)
    if obr_rows:
        docs["Doh-Obr"] = xmlforms.obr(tp, year, obr_rows, shift)

    target = out_dir / "informativno" if preview else out_dir
    prefix = "INFORMATIVNO-" if preview else ""
    target.mkdir(parents=True, exist_ok=True)
    counts = {"Doh-KDVP": f"{len(kdvp_lists)} popisnih listov", "D-IFI": f"{len(ifi_lists)} popisnih listov",
              "Doh-Div": f"{len(div_rows)} vrstic", "Doh-Obr": f"{len(obr_rows)} vrstic"}
    for form in FORMS:
        name = f"{prefix}{form}.xml"
        stale = target / name
        if form not in docs:
            if stale.exists():
                stale.unlink()
            out.summary.append(f"{form}: ni podatkov za leto {year}, datoteka ni ustvarjena.")
            continue
        errors = xmlforms.validate(form, docs[form])
        if errors:
            messages.error("CLI-15", f"{form}: notranja napaka, dokument ne ustreza shemi eDavki ({errors[0]}); "
                                     f"datoteka ni zapisana. Prosimo, prijavite napako.")
            continue
        stale.write_bytes(docs[form])
        out.written[name] = docs[form]
        out.summary.append(f"{form}: {target / name} ({counts[form]})")

    lines = messages.lines()
    items = audit.rows(kdvp_lists, ifi_lists, div_rows, obr_rows, shift)
    title = f"ib-edavki {year}" + (" - INFORMATIVNO, NE ODDAJAJTE" if preview else "")
    (target / "porocilo.csv").write_bytes(audit.to_csv(items))
    (target / "porocilo.html").write_bytes(audit.to_html(items, title, lines))
    (target / "opozorila.txt").write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    if preview:
        out.summary.append("INFORMATIVNO: datumi so premaknjeni v leto "
                           f"{shift(dt.date(year, 1, 1)).year}. TEH DATOTEK NE ODDAJAJTE V EDAVKE.")
    return out
