"""Command line (docs/spec/07-cli-and-outputs.md section 1)."""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import traceback
from pathlib import Path

from . import __version__
from .messages import ERROR, InputError, Message, Messages, NetworkError

EXIT_OK, EXIT_INCOMPLETE, EXIT_INPUT, EXIT_NETWORK = 0, 1, 2, 3


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ib-edavki",
        description="Pretvori IBKR Activity Flex poročila v XML datoteke za eDavke "
                    "(Doh-KDVP, D-IFI, Doh-Div, Doh-Obr).")
    p.add_argument("--version", action="version", version=f"ib-edavki {__version__}")
    sub = p.add_subparsers(dest="command", metavar="ukaz")

    g = sub.add_parser("generate", help="pripravi napovedi za davčno leto")
    g.add_argument("reports", nargs="+", metavar="POROČILO", help="IBKR Flex XML datoteke ali mape z njimi")
    g.add_argument("--year", type=int, default=dt.date.today().year - 1,
                   help=f"davčno leto (privzeto {dt.date.today().year - 1})")
    g.add_argument("--config", type=Path, default=Path("ib-edavki.toml"), help="nastavitve (privzeto ib-edavki.toml)")
    g.add_argument("--out", type=Path, default=None, help="mapa za rezultate (privzeto ./edavki-LETO)")
    g.add_argument("--rates", type=Path, default=None, help="datoteka s tečaji Banke Slovenije (brez prenosa)")
    g.add_argument("--preview", action="store_true",
                   help="informativni izračun za tekoče leto (datumi premaknjeni v preteklo leto; ne oddajajte)")

    c = sub.add_parser("check", help="pokaži, kaj vsebujejo poročila")
    c.add_argument("reports", nargs="+", metavar="POROČILO")

    i = sub.add_parser("init", help="ustvari predlogo ib-edavki.toml")
    i.add_argument("--dir", type=Path, default=Path("."))

    d = sub.add_parser("data", help="referenčni podatki")
    d.add_argument("action", choices=["update"])
    return p


def _print(lines):
    for line in lines:
        print(line)


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return EXIT_OK
    try:
        if args.command == "init":
            from .config import TEMPLATE
            target = args.dir / "ib-edavki.toml"
            if target.exists():
                print(Message(ERROR, "CLI-02", f"{target} že obstaja; datoteke ne prepišem.").line())
                return EXIT_INPUT
            args.dir.mkdir(parents=True, exist_ok=True)
            target.write_text(TEMPLATE, encoding="utf-8")
            print(f"Ustvarjeno: {target}. Vpišite svoje podatke v razdelek [taxpayer].")
            return EXIT_OK
        if args.command == "check":
            from . import check
            _print(check.run(args.reports))
            return EXIT_OK
        if args.command == "data":
            from .reference import update_data
            files = update_data(Messages())
            print("Posodobljeno: " + ", ".join(files))
            return EXIT_OK
        if args.command == "generate":
            from . import generate
            out_dir = args.out or Path(f"edavki-{args.year}")
            outcome = generate.run(args.reports, args.config, args.year, out_dir, args.rates, args.preview)
            _print(outcome.messages.lines())
            _print(outcome.summary)
            if any(m.severity == ERROR for m in outcome.messages.items):
                return EXIT_INPUT
            n_inc = sum(1 for m in outcome.messages.items if m.severity == "NEPOPOLNO")
            n_warn = sum(1 for m in outcome.messages.items if m.severity == "OPOZORILO")
            print(f"Opozorila: {n_warn}, nepopolni podatki: {n_inc}.")
            return EXIT_INCOMPLETE if n_inc else EXIT_OK
    except InputError as e:
        print(Message(ERROR, e.code, e.text).line())
        return EXIT_INPUT
    except NetworkError as e:
        print(Message(ERROR, e.code, e.text).line())
        return EXIT_NETWORK
    except Exception as e:  # noqa: BLE001 - CLI-33: never a bare traceback
        if os.environ.get("IB_EDAVKI_DEBUG"):
            raise
        print(Message(ERROR, "CLI-33", f"Nepričakovana napaka: {type(e).__name__}: {e}. Prosimo, prijavite napako "
                                       f"s spodnjimi podrobnostmi.").line())
        traceback.print_exc(file=sys.stdout)
        return EXIT_INPUT
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
