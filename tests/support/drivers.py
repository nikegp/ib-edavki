"""Run one test case against a tool and collect what it produced.

A `Case` describes inputs in tool-neutral terms. A driver turns it into the tool's own files and
command line, runs the tool in an empty temporary directory with the network disabled, and returns
a `Result`:

* `NewDriver`    - the rewrite (`ib_edavki.cli.main`), see docs/spec/07-cli-and-outputs.md.
* `LegacyDriver` - the pre-rewrite tool (repo-root `ib_edavki.py`, version 1.4.8). Case features
                   the legacy tool cannot express make the test skip.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import importlib.util
import io
import os
import re
import shutil
import socket
import sys
import traceback
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from unittest import mock

import pytest

from . import forms
from .builders import Rates, Report

REPO = Path(__file__).resolve().parents[2]
FORM_NAMES = ("Doh-KDVP", "D-IFI", "Doh-Div", "Doh-Obr")

DEFAULT_TAXPAYER = {
    "tax_number": "12345678",
    "name": "Janez Novak",
    "address": "Slovenska cesta 1",
    "city": "Ljubljana",
    "post_number": "1000",
    "post_name": "Ljubljana",
    "email": "janez.novak@example.si",
    "phone": "01 123 45 67",
    "resident": True,
    "resident_country": "SI",
}


@dataclass
class Case:
    reports: list = field(default_factory=list)       # Report objects, XML strings or bytes
    year: int = 2026
    preview: bool = False
    taxpayer: dict = field(default_factory=lambda: dict(DEFAULT_TAXPAYER))
    companies: list = field(default_factory=list)      # [[company]]
    instruments: list = field(default_factory=list)    # [[instrument]]
    lots: list = field(default_factory=list)           # [[lot]]
    bonds: list = field(default_factory=list)          # [[bond]]
    accounts: dict = field(default_factory=dict)       # [accounts]
    options: dict = field(default_factory=dict)        # [options]
    rates: Rates | None = field(default_factory=Rates)   # None: no --rates, the tool downloads/caches
    env: dict = field(default_factory=dict)            # extra environment variables
    command: str = "generate"                          # generate | check | init | help | version
    write_config: bool = True
    raw_config: str | None = None                      # replaces the generated configuration text
    extra_args: list = field(default_factory=list)
    pass_directory: bool = False                       # pass the reports' folder instead of files
    use_year_arg: bool = True


MSG_RE = re.compile(r"^(NEPOPOLNO|NAPAKA|OPOZORILO)\s+\[([A-Z]+-\d+[a-z]?)\]\s*(.*)$")


@dataclass
class Message:
    severity: str
    code: str
    text: str


@dataclass
class Result:
    driver: str
    exit_code: int
    crashed: bool
    exception: str
    output: str
    files: dict
    workdir: Path
    stray: list = field(default_factory=list)   # files created outside the output folder

    @cached_property
    def messages(self) -> list[Message]:
        out = []
        for line in self.output.splitlines():
            m = MSG_RE.match(line.strip())
            if m:
                out.append(Message(*m.groups()))
        return out

    def msgs(self, code=None, severity=None) -> list[Message]:
        return [m for m in self.messages if (code is None or m.code == code)
                and (severity is None or m.severity == severity)]

    def has_message(self, code, *needles, severity=None) -> bool:
        return any(all(n.lower() in m.text.lower() for n in needles) for m in self.msgs(code, severity))

    def form_bytes(self, name) -> bytes | None:
        return self.files.get(name + ".xml")

    def _view(self, name):
        data = self.form_bytes(name)
        return None if data is None else forms.PARSERS[name](data)

    @cached_property
    def kdvp(self) -> forms.Kdvp | None:
        return self._view("Doh-KDVP")

    @cached_property
    def difi(self) -> forms.Difi | None:
        return self._view("D-IFI")

    @cached_property
    def div(self) -> forms.Income | None:
        return self._view("Doh-Div")

    @cached_property
    def obr(self) -> forms.Income | None:
        return self._view("Doh-Obr")

    def assert_ok(self):
        assert not self.crashed, f"{self.driver} crashed:\n{self.exception}\n{self.output[-3000:]}"

    def forms_present(self) -> set:
        return {n for n in FORM_NAMES if n + ".xml" in self.files}


def _render(report) -> bytes:
    if isinstance(report, Report):
        return report.xml().encode("utf-8")
    if isinstance(report, str):
        return report.encode("utf-8")
    return report


@contextlib.contextmanager
def network_disabled():
    def refuse(*a, **k):
        raise OSError("network access is disabled in tests")
    with mock.patch.object(socket.socket, "connect", refuse), \
            mock.patch.object(socket, "create_connection", refuse), \
            mock.patch.object(socket, "getaddrinfo", refuse):
        yield


def _toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_toml_value(x) for x in v) + "]"
    s = str(v).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{s}"'


def to_toml(case: Case) -> str:
    lines = ["[taxpayer]"]
    lines += [f"{k} = {_toml_value(v)}" for k, v in case.taxpayer.items()]
    if case.options:
        lines += ["", "[options]"] + [f"{k} = {_toml_value(v)}" for k, v in case.options.items()]
    if case.accounts:
        lines += ["", "[accounts]"] + [f'"{k}" = {_toml_value(v)}' for k, v in case.accounts.items()]
    for table, items in (("company", case.companies), ("instrument", case.instruments), ("lot", case.lots),
                         ("bond", case.bonds)):
        for item in items:
            lines += ["", f"[[{table}]]"] + [f"{k} = {_toml_value(v)}" for k, v in item.items()]
    return "\n".join(lines) + "\n"


def _snapshot(path: Path) -> set:
    return {p.relative_to(path) for p in path.rglob("*")}


class NewDriver:
    name = "new"

    def run(self, case: Case, workdir: Path) -> Result:
        from ib_edavki import cli  # noqa: PLC0415

        rep_dir = workdir / "reports"
        rep_dir.mkdir()
        paths = []
        for i, rep in enumerate(case.reports):
            p = rep_dir / f"report{i}.xml"
            p.write_bytes(_render(rep))
            paths.append(str(p))
        out_dir = workdir / "out"
        cfg = workdir / "ib-edavki.toml"
        rates = workdir / "rates.xml"
        if case.rates is not None:
            rates.write_text(case.rates.xml(), encoding="utf-8")
        if case.write_config:
            cfg.write_text(case.raw_config if case.raw_config is not None else to_toml(case), encoding="utf-8")
        if case.command == "generate":
            argv = ["generate"]
            if case.use_year_arg:
                argv += ["--year", str(case.year)]
            argv += ["--config", str(cfg), "--out", str(out_dir)]
            if case.rates is not None:
                argv += ["--rates", str(rates)]
            if case.preview:
                argv.append("--preview")
            argv += case.extra_args
            argv += [str(rep_dir)] if case.pass_directory else paths
        elif case.command == "check":
            argv = ["check", *case.extra_args, *paths]
        elif case.command == "init":
            argv = ["init", "--dir", str(workdir / "init"), *case.extra_args]
        elif case.command == "help":
            argv = ["--help"]
        elif case.command == "version":
            argv = ["--version"]
        elif case.command == "data-update":
            argv = ["data", "update", *case.extra_args]
        else:
            argv = list(case.extra_args)
        before = _snapshot(workdir)
        buf = io.StringIO()
        crashed, exc, code = False, "", 0
        cwd = os.getcwd()
        os.chdir(workdir)
        try:
            env = {"IB_EDAVKI_CACHE_DIR": str(workdir / "cache"), "IB_EDAVKI_DATA_DIR": str(workdir / "data"),
                   "IB_EDAVKI_DEBUG": "1"}
            env.update(case.env)
            with network_disabled(), mock.patch.dict(os.environ, env), contextlib.redirect_stdout(buf), \
                    contextlib.redirect_stderr(buf):
                try:
                    code = cli.main(argv)
                    code = 0 if code is None else code
                except SystemExit as e:
                    code = e.code if isinstance(e.code, int) else (0 if e.code is None else 2)
                except Exception:  # noqa: BLE001
                    crashed, exc, code = True, traceback.format_exc(), 2
        finally:
            os.chdir(cwd)
        files = {}
        if out_dir.exists():
            for p in sorted(out_dir.rglob("*")):
                if p.is_file():
                    name = p.name.removeprefix("INFORMATIVNO-")
                    files[name] = p.read_bytes()
                    if p.parent.name == "informativno":
                        files["informativno/" + p.name] = p.read_bytes()
        after = _snapshot(workdir)
        stray = sorted(str(p) for p in after - before
                       if not str(p).startswith(("out", "cache", "data", "init")))
        return Result(self.name, code, crashed, exc, buf.getvalue(), files, workdir, stray)


class LegacyDriver:
    """Runs ib_edavki.py 1.4.8 in-process. It reads its inputs from the current directory."""

    name = "legacy"
    _module = None

    @classmethod
    def module(cls):
        if cls._module is None:
            sys.path.insert(0, str(REPO))
            try:
                spec = importlib.util.spec_from_file_location("legacy_ib_edavki", REPO / "ib_edavki.py")
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
            finally:
                sys.path.remove(str(REPO))
            cls._module = mod
        return cls._module

    @staticmethod
    def _unsupported(case: Case):
        reasons = []
        if case.command != "generate":
            reasons.append(f"command {case.command}")
        for attr in ("instruments", "lots", "bonds", "accounts", "options", "extra_args"):
            if getattr(case, attr):
                reasons.append(attr)
        if not case.write_config or case.raw_config is not None:
            reasons.append("configuration handling")
        if case.rates is None or case.env:
            reasons.append("rate download / environment")
        if case.pass_directory or not case.use_year_arg:
            reasons.append("argument form")
        if reasons:
            pytest.skip("legacy tool cannot express: " + ", ".join(reasons))

    @staticmethod
    def _taxpayer_xml(t: dict) -> str:
        def e(s):
            return str(s).replace("&", "&amp;").replace("<", "&lt;")
        return ("<taxpayer>"
                f"<taxNumber>{e(t['tax_number'])}</taxNumber><taxpayerType>FO</taxpayerType>"
                f"<name>{e(t['name'])}</name><address1>{e(t['address'])}</address1><city>{e(t['city'])}</city>"
                f"<postNumber>{e(t['post_number'])}</postNumber><postName>{e(t['post_name'])}</postName>"
                f"<email>{e(t['email'])}</email><telephoneNumber>{e(t['phone'])}</telephoneNumber>"
                f"<residentCountry>{e(t['resident_country'])}</residentCountry>"
                f"<isResident>{'true' if t['resident'] else 'false'}</isResident></taxpayer>")

    @staticmethod
    def _companies_xml(companies) -> str:
        def e(s):
            return str(s or "").replace("&", "&amp;").replace("<", "&lt;")
        parts = ["<companies>"]
        for c in companies:
            parts.append("<company>" + "".join(
                f"<{k}>{e(c.get(src))}</{k}>" for k, src in (
                    ("isin", "isin"), ("conid", "conid"), ("symbol", "symbol"), ("name", "name"),
                    ("taxNumber", "tax_number"), ("address", "address"), ("country", "country"))
                if c.get(src) is not None or k in ("isin", "taxNumber")) + "</company>")
        parts.append("</companies>")
        return "".join(parts)

    def run(self, case: Case, workdir: Path) -> Result:
        self._unsupported(case)
        mod = self.module()
        mod.stockSplits.clear()
        mod.cusipIsinChanges.clear()
        (workdir / "taxpayer.xml").write_text(self._taxpayer_xml(case.taxpayer), encoding="utf-8")
        (workdir / "companies-local.xml").write_text(self._companies_xml(case.companies), encoding="utf-8")
        for name in ("companies.xml", "relief-statements.xml", "ib-affiliates.xml"):
            shutil.copy(REPO / name, workdir / name)
        today = dt.date.today()
        (workdir / f"bsrate-{today.year}{today.month}{today.day}.xml").write_text(case.rates.xml(), encoding="utf-8")
        names = []
        for i, rep in enumerate(case.reports):
            p = workdir / f"report{i}.xml"
            p.write_bytes(_render(rep))
            names.append(p.name)
        argv = ["ib_edavki", "-y", str(case.year)] + (["-t"] if case.preview else []) + names
        before = _snapshot(workdir)
        buf = io.StringIO()
        crashed, exc, code = False, "", 0
        cwd = os.getcwd()
        os.chdir(workdir)
        try:
            with network_disabled(), \
                    mock.patch.object(mod.requests, "get", side_effect=OSError("offline")), \
                    mock.patch("urllib.request.urlretrieve", side_effect=OSError("offline")), \
                    mock.patch.object(sys, "argv", argv), \
                    contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                try:
                    mod.main()
                except SystemExit as e:
                    code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
                    if not isinstance(e.code, int) and e.code is not None:
                        buf.write(str(e.code) + "\n")
                except Exception:  # noqa: BLE001
                    crashed, exc, code = True, traceback.format_exc(), 2
        finally:
            os.chdir(cwd)
        files = {}
        for form in FORM_NAMES:
            p = workdir / (form + ".xml")
            if p.exists():
                files[form + ".xml"] = p.read_bytes()
        after = _snapshot(workdir)
        stray = sorted(str(p) for p in after - before if p.name not in {f + ".xml" for f in FORM_NAMES}
                       and p.name != "companies.xml")
        return Result(self.name, code, crashed, exc, buf.getvalue(), files, workdir, stray)


def new_tool_available() -> bool:
    try:
        return importlib.util.find_spec("ib_edavki.cli") is not None
    except (ModuleNotFoundError, ValueError):
        return False


DRIVERS = {"new": NewDriver, "legacy": LegacyDriver}
