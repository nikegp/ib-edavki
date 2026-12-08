"""Outputs, audit report, preview mode, check command (docs/spec/07-cli-and-outputs.md;
scenarios S-OUT, S-PRE, S-CHK)."""
import csv
import datetime as dt
import io
from decimal import Decimal as D

import pytest

from support.builders import Book, Rates, future, option, stock, yearly_reports
from support.drivers import DEFAULT_TAXPAYER, Case
from support.helpers import assert_schema_valid, close

pytestmark = pytest.mark.spec("07-cli-and-outputs")

THIS_YEAR = dt.date.today().year


def full_year(year=2026):
    """One year that produces all four forms."""
    y = year
    b = Book()
    a = stock("AAA", currency="USD")
    b.buy(a, f"{y - 1}-03-03", 10, 100)
    b.sell(a, f"{y}-03-02", 10, 150)
    s = stock("SHT")
    b.sell(s, f"{y}-03-02", 5, 50)
    b.buy(s, f"{y}-04-01", 5, 40)
    c = option(stock("OPX", currency="USD"), f"{y}-06-19", 50, "P")
    b.sell(c, f"{y}-03-02", 1, 2)
    b.buy(c, f"{y}-04-01", 1, 1)
    f = future("ES", f"{y}-03-20", multiplier=50)
    b.buy(f, f"{y}-01-05", 1, 4700)
    b.sell(f, f"{y}-02-02", 1, 4750)
    d = stock("DDD", currency="USD")
    b.dividend(d, f"{y}-05-11", 24, tax="3.60")
    b.interest(f"{y}-05-05", 10, "EUR")
    b.syep_interest(f"{y}-06-03", 5, "USD")
    return b, a


@pytest.mark.spec("S-OUT-01", "CLI-15", "KDVP-52", "IFI-41", "DIV-41", "OBR-52")
def test_all_four_forms_are_schema_valid(run):
    b, a = full_year()
    r = run(b.report())
    r.assert_ok()
    assert r.forms_present() == {"Doh-KDVP", "D-IFI", "Doh-Div", "Doh-Obr"}
    assert_schema_valid(r)


@pytest.mark.spec("S-OUT-01", "CLI-15", "CLI-20", "CLI-21", "CLI-22", "CLI-07")
@pytest.mark.new_only("audit report and messages file")
def test_full_run_writes_report_messages_and_summary(run):
    b, a = full_year()
    r = run(b.report(year=None))
    assert r.exit_code == 0
    for name in ("porocilo.csv", "porocilo.html", "opozorila.txt"):
        assert name in r.files, name
    for form in ("Doh-KDVP", "D-IFI", "Doh-Div", "Doh-Obr"):
        assert form in r.output


@pytest.mark.spec("S-OUT-01", "CLI-15")
def test_files_are_utf8_with_xml_declaration(run):
    b, a = full_year()
    r = run(b.report())
    for form in r.forms_present():
        data = r.form_bytes(form)
        assert data.startswith(b"<?xml")
        data.decode("utf-8")


@pytest.mark.spec("S-OUT-02", "CLI-23")
def test_output_is_deterministic(run):
    b, a = full_year()
    r1, r2 = run(b.report()), run(b.report())
    for form in r1.forms_present():
        assert r1.form_bytes(form) == r2.form_bytes(form), form


@pytest.mark.spec("S-OUT-02", "CLI-23")
@pytest.mark.new_only("audit report")
def test_audit_report_is_deterministic(run):
    b, a = full_year()
    r1, r2 = run(b.report()), run(b.report())
    assert r1.files["porocilo.csv"] == r2.files["porocilo.csv"]


def audit_rows(r):
    return list(csv.DictReader(io.StringIO(r.files["porocilo.csv"].decode("utf-8"))))


@pytest.mark.spec("S-OUT-03", "CLI-20", "CLI-20a")
@pytest.mark.new_only("audit report")
def test_audit_line_for_usd_purchase_after_split(run):
    b = Book()
    a = stock("AAA", currency="USD")
    buy = b.buy(a, "2025-03-03", 10, 100)
    b.split(a, "2025-06-02", 2, 1)
    b.sell(a, "2026-03-02", 20, 60)
    r = run(b.report(), rates=Rates().with_rate("2025-03-03", USD="1.25"))
    rows = audit_rows(r)
    assert set(rows[0]) >= {"form", "list", "kind", "date", "quantity", "unit_price", "currency", "rate", "rate_date",
                            "unit_value_eur", "account", "transaction_ids", "notes"}
    p = next(x for x in rows if x["kind"] == "purchase")
    assert p["form"] == "Doh-KDVP" and p["date"] == "2025-03-03"
    assert D(p["quantity"]) == 20 and D(p["unit_price"]) == 50 and p["currency"] == "USD"
    assert D(p["rate"]) == D("1.25") and p["rate_date"] == "2025-03-03"
    assert D(p["unit_value_eur"]) == 40
    assert buy.attrs["transactionID"] in p["transaction_ids"]
    assert "LED-50" in p["notes"]


@pytest.mark.spec("CLI-20")
@pytest.mark.new_only("audit report")
def test_audit_report_has_one_line_per_xml_row(run):
    b, a = full_year()
    r = run(b.report())
    rows = audit_rows(r)
    xml_rows = (sum(len(l.rows) for l in r.kdvp.lists) + sum(len(l.rows) for l in r.difi.lists)
                + len(r.div.rows) + len(r.obr.rows))
    assert len(rows) == xml_rows


@pytest.mark.spec("S-OUT-04", "CLI-07", "CLI-30")
@pytest.mark.new_only("exit code 1")
def test_incomplete_instrument_does_not_block_other_forms(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2023-03-06", 10, 100)
    b.sell(a, "2026-03-02", 10, 150, lots=False)
    d = stock("DDD", currency="USD")
    b.dividend(d, "2026-05-11", 24, tax="3.60")
    r = run(b.report(2026))
    r.assert_ok()
    assert r.exit_code == 1
    assert r.div.rows
    assert any(m.severity == "NEPOPOLNO" and "AAA" in m.text for m in r.messages)


@pytest.mark.spec("S-OUT-05", "CLI-15")
def test_non_ascii_names_and_ampersands(run):
    b = Book()
    d = stock("ZPG", currency="USD", description="PROCTER & GAMBLE")
    b.dividend(d, "2026-05-11", 24, tax="3.60")
    companies = [{"isin": d.isin, "symbol": "ZPG", "name": "Procter & Gamble Co", "tax_number": "310411980",
                  "address": "1 P&G Plaza, Cincinnati", "country": "US"}]
    tp = dict(DEFAULT_TAXPAYER, name="Žiga Šuštar Čeč", city="Črnomelj", post_name="Črnomelj")
    r = run(b.report(), companies=companies, taxpayer=tp)
    r.assert_ok()
    assert r.div.taxpayer["name"] == "Žiga Šuštar Čeč"
    assert r.div.rows[0]["PayerName"] == "Procter & Gamble Co"
    assert_schema_valid(r)


@pytest.mark.spec("CLI-15")
@pytest.mark.new_only("output folder")
def test_generate_writes_only_into_output_folder(run):
    b, a = full_year()
    r = run(b.report())
    assert r.stray == []


@pytest.mark.spec("CLI-33")
def test_no_traceback_for_any_scenario_in_this_file(run):
    b, a = full_year()
    r = run(b.report())
    assert "Traceback" not in r.output


# ----------------------------------------------------------------------------- preview


def preview_case(year):
    b = Book()
    a = stock("AAA", currency="USD")
    b.buy(a, f"{year - 1}-03-03", 10, 100)
    b.sell(a, f"{year}-03-02", 10, 150)
    d = stock("DDD", currency="USD")
    b.dividend(d, f"{year}-05-11", 24, tax="3.60")
    return b, a


@pytest.mark.spec("S-PRE-01", "CLI-10", "CLI-12")
def test_preview_shifts_current_year_back_one_year(run):
    b, a = preview_case(THIS_YEAR)
    rates = Rates().with_rate(f"{THIS_YEAR}-03-02", USD="1.6")
    r = run(b.report(), year=THIS_YEAR, preview=True, rates=rates)
    r.assert_ok()
    k = r.kdvp
    assert k.header["Year"] == str(THIS_YEAR - 1)
    lst = k.long(a.isin)
    assert [row.date for row in lst.rows] == [f"{THIS_YEAR - 2}-03-03", f"{THIS_YEAR - 1}-03-02"]
    assert close(lst.sales[0].value, D(150) / D("1.6"))
    assert r.div.header["Period"] == str(THIS_YEAR - 1)
    assert r.div.rows[0]["Date"] == f"{THIS_YEAR - 1}-05-11"


@pytest.mark.spec("S-PRE-01", "CLI-11", "OQ-11")
@pytest.mark.legacy_xfail("B26")
def test_preview_keeps_document_type_original(run):
    b, a = preview_case(THIS_YEAR)
    r = run(b.report(), year=THIS_YEAR, preview=True)
    assert r.kdvp.workflow == "O"
    assert r.div.workflow == "O"


@pytest.mark.spec("S-PRE-01", "CLI-10")
@pytest.mark.new_only("preview folder")
def test_preview_files_are_marked(run):
    b, a = preview_case(THIS_YEAR)
    r = run(b.report(), year=THIS_YEAR, preview=True)
    assert any(name.startswith("informativno/INFORMATIVNO-") for name in r.files)
    assert "INFORMATIVNO" in r.output.upper()


@pytest.mark.spec("S-PRE-02", "CLI-12")
@pytest.mark.legacy_xfail("B8")
def test_preview_of_last_year_shifts_nothing(run):
    last = THIS_YEAR - 1
    b, a = preview_case(last)
    r = run(b.report(), year=last, preview=True)
    assert r.kdvp.header["Year"] == str(last)
    assert r.kdvp.long(a.isin).sales[0].date == f"{last}-03-02"


@pytest.mark.spec("S-PRE-03", "CLI-12")
@pytest.mark.legacy_xfail("B8")
def test_preview_maps_29_february_to_28(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2023-03-01", 1, 10)
    b.sell(a, "2024-02-29", 1, 11)
    r = run(b.report(), year=2024, preview=True)
    shift = (THIS_YEAR - 1) - 2024
    target = 2024 + shift
    leap = target % 4 == 0 and (target % 100 != 0 or target % 400 == 0)
    assert r.kdvp.long(a.isin).sales[0].date == f"{target}-02-{29 if leap else 28}"
    assert_schema_valid(r)


# ----------------------------------------------------------------------------- check


@pytest.mark.spec("S-CHK-01", "CLI-04")
@pytest.mark.new_only("check command")
def test_check_lists_accounts_periods_gaps_and_missing_sections(run):
    a1 = Book("U5000001", "IB-CE")
    a = stock("AAA")
    a1.buy(a, "2023-03-06", 1, 10)
    a1.sell(a, "2025-03-03", 1, 11)
    from support.builders import Report, Statement
    reps = [Report(Statement(a1, 2023, sections=("Trades", "CorporateActions", "CashTransactions"))),
            Report(Statement(a1, 2025, sections=("Trades", "CorporateActions", "CashTransactions")))]
    r = run(Case(reports=reps, command="check", write_config=False))
    r.assert_ok()
    assert r.exit_code == 0
    out = r.output
    assert "U5000001" in out and "IB-CE" in out
    assert "2024" in out          # the gap
    assert "Transfers" in out     # missing recommended section
    assert r.forms_present() == set()
