"""Inputs: reports, configuration, reference data, exchange rates (docs/spec/01-inputs.md;
scenarios S-IN, S-CFG, S-REF, S-FX)."""
import re
from decimal import Decimal as D
from pathlib import Path

import pytest

from support.builders import Book, Rates, Report, Statement, stock, yearly_reports
from support.drivers import DEFAULT_TAXPAYER, Case
from support.helpers import close

pytestmark = pytest.mark.spec("01-inputs")


def simple_year():
    """A small year with a sale and a dividend, in two yearly reports."""
    b = Book()
    a = stock("AAA")
    d = stock("DDD", currency="USD")
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-03-02", 10, 150)
    b.dividend(d, "2026-05-11", 24, tax="3.60")
    return b, a, d


# ----------------------------------------------------------------------------- reports


@pytest.mark.spec("S-IN-01", "IN-02")
def test_file_order_does_not_matter(run):
    b, a, d = simple_year()
    reports = yearly_reports(b, years=[2025, 2026])
    r1 = run(reports)
    r2 = run(list(reversed(reports)))
    for name in ("Doh-KDVP.xml", "Doh-Div.xml"):
        assert r1.files[name] == r2.files[name], name


@pytest.mark.spec("S-IN-02", "IN-03")
@pytest.mark.legacy_xfail("B31")
def test_same_report_twice_counts_once(run):
    b, a, d = simple_year()
    rep = b.report()
    once, twice = run(rep), run([rep, rep])
    assert once.kdvp.long(a.isin).summary() == twice.kdvp.long(a.isin).summary()
    assert [row["Value"] for row in once.div.rows] == [row["Value"] for row in twice.div.rows]


@pytest.mark.spec("S-IN-03", "IN-03")
@pytest.mark.legacy_xfail("B31")
def test_overlapping_reports_count_once(run):
    b, a, d = simple_year()
    r = run([b.report(), b.report(2026)])
    assert r.kdvp.long(a.isin).sales[0].qty == D(10)
    assert len(r.div.rows) == 1 and r.div.rows[0]["Value"] == "19.20"


@pytest.mark.spec("S-IN-04", "IN-01")
def test_one_file_with_two_accounts(run):
    a1, a2 = Book("U5000001", "IB-CE"), Book("U9000001", "IB-IE")
    x, y = stock("XXX"), stock("YYY")
    a1.buy(x, "2025-03-03", 1, 10)
    a1.sell(x, "2026-03-02", 1, 11)
    a2.buy(y, "2025-03-03", 1, 10)
    a2.sell(y, "2026-03-02", 1, 11)
    r = run(Report(a1.statement(), a2.statement()))
    assert {l.isin for l in r.kdvp.lists} == {x.isin, y.isin}


@pytest.mark.spec("S-IN-05", "IN-04")
def test_order_and_summary_rows_are_ignored(run):
    b = Book()
    a = stock("AAA")
    buy = b.buy(a, "2025-03-03", 10, 100)
    b.raw_trade_row("Order", buy, levelOfDetail="ORDER", transactionID="")
    sell = b.sell(a, "2026-03-02", 10, 150)
    b.raw_trade_row("SymbolSummary", sell, levelOfDetail="SYMBOL_SUMMARY", transactionID="", dateTime="",
                    quantity="0")
    b.interest("2026-05-05", 10, "EUR")
    b.cash_row("Broker Interest Received", "2026-05-05", 10, currency="EUR", desc="EUR CREDIT INT FOR APR-2026",
               tid="", date_only=True)
    b.rows[-1].attrs["levelOfDetail"] = "SUMMARY"
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp.long(a.isin).summary() == [("P", "2025-03-03", D(10), D(100)), ("S", "2026-03-02", D(10), D(150))]
    assert [row["Value"] for row in r.obr.rows] == ["10.00"]


def report_with_leading_lot():
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    sale = b.sell(a, "2026-03-02", 10, 150)
    xml = b.report().xml()
    lot = re.search(r"<Lot [^>]*/>", xml).group(0)
    xml = xml.replace(lot, "").replace("<Trades>", "<Trades>" + lot, 1)
    return xml


@pytest.mark.spec("S-IN-06", "IN-05", "CLI-31")
@pytest.mark.legacy_xfail("B16")
def test_lot_before_any_trade_is_an_input_error(run):
    r = run(report_with_leading_lot())
    r.assert_ok()
    assert r.exit_code == 2
    assert r.forms_present() == set()


@pytest.mark.spec("S-IN-06", "IN-05")
@pytest.mark.new_only("messages")
def test_lot_before_any_trade_names_the_file(run):
    r = run(report_with_leading_lot())
    assert r.has_message("IN-05", "report0.xml", severity="NAPAKA")


@pytest.mark.spec("S-IN-07", "IN-05")
@pytest.mark.legacy_xfail("B16")
def test_lot_at_start_of_second_file_does_not_attach_to_first_file(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-03-02", 10, 150)
    second = report_with_leading_lot()
    r = run([b.report(), second])
    r.assert_ok()
    assert r.exit_code == 2


@pytest.mark.spec("S-IN-08", "IN-09")
@pytest.mark.legacy_xfail("B17")
def test_closing_trade_without_lot_rows_is_processed(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-03-02", 10, 150, lots=False)
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp.long(a.isin).summary() == [("P", "2025-03-03", D(10), D(100)), ("S", "2026-03-02", D(10), D(150))]


@pytest.mark.spec("S-IN-08", "IN-09")
@pytest.mark.new_only("messages")
def test_closing_trade_without_lot_rows_warns(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-03-02", 10, 150, lots=False)
    r = run(b.report())
    assert r.has_message("IN-09")
    assert r.exit_code == 0


@pytest.mark.spec("S-IN-09", "IN-07", "CLI-31")
@pytest.mark.legacy_xfail("B64")
def test_non_default_date_format_is_rejected(run):
    b, a, d = simple_year()
    xml = re.sub(r'"(\d{4})(\d{2})(\d{2});(\d{2})(\d{2})(\d{2})"', r'"\1-\2-\3;\4:\5:\6"', b.report().xml())
    xml = re.sub(r'(Date|tradeDate|reportDate|settleDate)="(\d{4})(\d{2})(\d{2})"', r'\1="\2-\3-\4"', xml)
    r = run(xml)
    r.assert_ok()
    assert r.exit_code == 2
    assert r.forms_present() == set()


@pytest.mark.spec("S-IN-10", "IN-08")
@pytest.mark.legacy_xfail("B65")
def test_missing_required_attribute_is_named(run):
    b, a, d = simple_year()
    xml = b.report().xml()
    xml = re.sub(r'(<Trade [^>]*?) conid="\d+"', r"\1", xml, count=1)
    xml = re.sub(r'(<Trade [^>]*?) isin="[^"]*"', r"\1", xml, count=1)
    xml = re.sub(r'(<Trade [^>]*?) securityID="[^"]*"', r"\1", xml, count=1)
    r = run(xml)
    r.assert_ok()
    assert r.exit_code == 2


@pytest.mark.spec("S-IN-11", "CLI-31")
@pytest.mark.legacy_xfail("B65")
@pytest.mark.parametrize("content", ["this is not xml", "<Other><Thing/></Other>", ""])
def test_unreadable_report_is_an_error(run, content):
    r = run(content)
    r.assert_ok()
    assert r.exit_code == 2
    assert r.forms_present() == set()


@pytest.mark.spec("S-IN-12", "IN-10")
@pytest.mark.legacy_xfail("B66")
def test_cancelled_trade_is_ignored(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    wrong = b.sell(a, "2026-03-02", 10, 150)
    b.cancel(wrong)
    b.sell(a, "2026-03-03", 10, 151)
    r = run(b.report())
    assert r.kdvp.long(a.isin).summary() == [("P", "2025-03-03", D(10), D(100)), ("S", "2026-03-03", D(10), D(151))]


@pytest.mark.spec("S-IN-13", "IN-11", "OBR-12")
@pytest.mark.legacy_xfail("B60")
def test_missing_account_information_keeps_interest_row(run):
    b = Book()
    b.interest("2026-05-05", 10, "EUR")
    r = run(Report(b.statement(account_info=False)))
    r.assert_ok()
    row = r.obr.rows[0]
    assert row["Value"] == "10.00"
    assert row["Name"]


@pytest.mark.spec("S-IN-14", "IN-11", "IN-26")
def test_account_entity_from_configuration(run):
    b = Book("U9000001")
    b.interest("2026-05-05", 10, "EUR")
    r = run(Report(b.statement(account_info=False)), accounts={"U9000001": "IB-IE"})
    assert r.obr.rows[0]["Name"] == "Interactive Brokers Ireland Limited"


@pytest.mark.spec("S-IN-15", "IN-13")
@pytest.mark.legacy_xfail("B65")
def test_external_entities_are_not_expanded(run, tmp_path):
    secret = tmp_path / "secret.txt"
    secret.write_text("TOPSECRET")
    b, a, d = simple_year()
    xml = b.report().xml().replace('description="AAA CORP"', 'description="&xxe;"', 1)
    xml = f'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY xxe SYSTEM "file://{secret}">]>' + xml
    r = run(xml)
    r.assert_ok()
    assert all(b"TOPSECRET" not in content for content in r.files.values())
    assert r.exit_code == 2


@pytest.mark.spec("IN-01", "CLI-03")
@pytest.mark.new_only("folder argument")
def test_folder_of_reports_as_argument(run):
    b, a, d = simple_year()
    r = run(Case(reports=yearly_reports(b, years=[2025, 2026]), pass_directory=True))
    assert r.kdvp.long(a.isin).sales[0].qty == D(10)


# ----------------------------------------------------------------------------- configuration


@pytest.mark.spec("S-CFG-01", "CLI-06")
@pytest.mark.new_only("configuration file")
def test_missing_configuration_is_an_error_and_creates_nothing(run):
    b, a, d = simple_year()
    r = run(Case(reports=[b.report()], write_config=False))
    r.assert_ok()
    assert r.exit_code == 2
    assert r.forms_present() == set()
    assert r.stray == []


@pytest.mark.spec("S-CFG-02", "IN-20")
@pytest.mark.new_only("configuration file")
@pytest.mark.parametrize("field, value", [("tax_number", "1234567"), ("tax_number", "12345678a"), ("name", ""),
                                          ("resident_country", "")])
def test_invalid_taxpayer_field_is_named(run, field, value):
    b, a, d = simple_year()
    r = run(Case(reports=[b.report()], taxpayer=dict(DEFAULT_TAXPAYER, **{field: value})))
    r.assert_ok()
    assert r.exit_code == 2
    assert field in r.output


@pytest.mark.spec("S-CFG-02", "IN-20")
@pytest.mark.new_only("configuration file")
def test_malformed_configuration_file(run):
    b, a, d = simple_year()
    r = run(Case(reports=[b.report()], raw_config="[taxpayer\nname = "))
    r.assert_ok()
    assert r.exit_code == 2


@pytest.mark.spec("S-CFG-03", "CLI-02")
@pytest.mark.new_only("init command")
def test_init_writes_a_valid_template(run):
    r1 = run(Case(command="init"))
    r1.assert_ok()
    assert r1.exit_code == 0
    cfg = r1.workdir / "init" / "ib-edavki.toml"
    assert cfg.exists() and "[taxpayer]" in cfg.read_text(encoding="utf-8")
    import tomllib
    tomllib.loads(cfg.read_text(encoding="utf-8"))


@pytest.mark.spec("S-CFG-03", "CLI-02")
@pytest.mark.new_only("init command")
def test_init_refuses_to_overwrite(driver, tmp_path):
    (tmp_path / "init").mkdir()
    (tmp_path / "init" / "ib-edavki.toml").write_text("keep me", encoding="utf-8")
    r = driver.run(Case(command="init"), tmp_path)
    r.assert_ok()
    assert r.exit_code != 0
    assert (tmp_path / "init" / "ib-edavki.toml").read_text(encoding="utf-8") == "keep me"


@pytest.mark.spec("S-CFG-04", "CLI-01")
@pytest.mark.new_only("help")
@pytest.mark.parametrize("command", ["help", "version"])
def test_help_and_version_create_nothing(run, command):
    r = run(Case(command=command, write_config=False))
    r.assert_ok()
    assert r.exit_code == 0
    assert r.output.strip()
    assert r.stray == []


@pytest.mark.spec("S-CFG-05", "CLI-03")
@pytest.mark.new_only("default year")
def test_year_defaults_to_previous_calendar_year(run):
    import datetime as dt
    last = dt.date.today().year - 1
    b = Book()
    a = stock("AAA")
    b.buy(a, f"{last - 1}-03-03", 1, 10)
    b.sell(a, f"{last}-03-02", 1, 11)
    r = run(Case(reports=[b.report()], use_year_arg=False))
    assert r.kdvp.header["Year"] == str(last)


# ----------------------------------------------------------------------------- reference data


def div_book(inst, amount=24, tax="3.60"):
    b = Book()
    b.dividend(inst, "2026-05-11", amount, tax=tax)
    return b


@pytest.mark.spec("S-REF-01", "IN-32")
@pytest.mark.legacy_xfail("B3")
def test_isin_match_wins_over_symbol_match(run):
    sanofi = stock("SAN", currency="EUR", country="FR", description="SANOFI")
    companies = [
        {"isin": sanofi.isin, "symbol": "SAN", "name": "Sanofi SA", "tax_number": "FR40395030844",
         "address": "46 avenue de la Grande Armee, Paris", "country": "FR"},
        {"isin": "ES0113900J37", "symbol": "SAN", "name": "Banco Santander SA", "tax_number": "A39000013",
         "address": "Paseo de Pereda 9-12, Santander", "country": "ES"},
    ]
    r = run(div_book(sanofi).report(), companies=companies)
    assert (r.div.rows[0]["PayerName"], r.div.rows[0]["PayerCountry"]) == ("Sanofi SA", "FR")


@pytest.mark.spec("S-REF-01", "IN-32")
@pytest.mark.legacy_xfail("B3")
def test_bundled_data_sanofi_is_not_santander(run):
    sanofi = stock("SAN", currency="EUR", isin="FR0000120578", conid="29612249", description="SANOFI")
    r = run(div_book(sanofi).report())
    assert r.div.rows[0]["PayerCountry"] == "FR"


@pytest.mark.spec("S-REF-02", "IN-32")
def test_conid_match(run):
    a = stock("ZCON", currency="USD")
    companies = [{"conid": a.conid, "symbol": "OTHER", "name": "Conid Corp", "tax_number": "1",
                  "address": "Main St 1", "country": "US"}]
    r = run(div_book(a).report(), companies=companies)
    assert r.div.rows[0]["PayerName"] == "Conid Corp"


@pytest.mark.spec("S-REF-02", "IN-32")
def test_symbol_only_match(run):
    a = stock("ZSYM", currency="USD")
    companies = [{"symbol": "ZSYM", "name": "Symbol Corp", "tax_number": "1", "address": "Main St 1",
                  "country": "US"}]
    r = run(div_book(a).report(), companies=companies)
    assert r.div.rows[0]["PayerName"] == "Symbol Corp"


@pytest.mark.spec("S-REF-02", "IN-32")
@pytest.mark.legacy_xfail("B3")
def test_symbol_match_not_used_when_isin_contradicts(run):
    a = stock("ZSYM", currency="USD", description="REAL ZSYM CORP")
    companies = [{"isin": "CA0000000001", "symbol": "ZSYM", "name": "Other Zsym Ltd", "tax_number": "9",
                  "address": "Toronto", "country": "CA"}]
    r = run(div_book(a).report(), companies=companies)
    assert r.div.rows[0]["PayerName"] != "Other Zsym Ltd"


@pytest.mark.spec("S-REF-03", "IN-23", "IN-32")
@pytest.mark.legacy_xfail("B3")
def test_local_company_overrides_bundled(run):
    nke = stock("PAAS", currency="USD", isin="CA6979001089", conid="99001", description="PAN AMERICAN SILVER CORP")
    companies = [{"isin": "CA6979001089", "symbol": "PAAS", "name": "PAAS LOCAL OVERRIDE", "tax_number": "1",
                  "address": "625 Howe Street, Vancouver", "country": "CA"}]
    r = run(div_book(nke).report(), companies=companies)
    assert r.div.rows[0]["PayerName"] == "PAAS LOCAL OVERRIDE"


@pytest.mark.spec("S-REF-04", "IN-33")
@pytest.mark.legacy_xfail("B19")
def test_company_entry_with_empty_fields_does_not_stop_the_run(run):
    a = stock("ZEMP", currency="USD", description="EMPTY ADDRESS CORP")
    companies = [{"isin": a.isin, "symbol": "ZEMP", "name": "Empty Address Corp", "tax_number": "",
                  "address": "", "country": "US"},
                 {"isin": "US0000000999", "symbol": "ZNON", "name": "", "address": "x", "country": "US"}]
    r = run(div_book(a).report(), companies=companies)
    r.assert_ok()
    assert r.div.rows[0]["PayerName"] == "Empty Address Corp"
    assert r.div.rows[0]["PayerAddress"]


@pytest.mark.spec("S-REF-05", "IN-31")
@pytest.mark.new_only("data update")
def test_data_update_offline_keeps_data(run):
    r = run(Case(command="data-update", write_config=False,
                 env={"IB_EDAVKI_DATA_URL": "file:///nonexistent/ib-edavki-data"}))
    r.assert_ok()
    assert r.exit_code == 3


# ----------------------------------------------------------------------------- exchange rates


def usd_sale(day):
    b = Book()
    a = stock("AAA", currency="USD")
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, day, 10, 160)
    return b, a


@pytest.mark.spec("S-FX-01", "IN-40", "IN-41")
def test_rate_of_the_trade_date(run):
    b, a = usd_sale("2026-03-02")
    r = run(b.report(), rates=Rates().with_rate("2026-03-02", USD="1.6"))
    assert close(r.kdvp.long(a.isin).sales[0].value, D(100))


@pytest.mark.spec("S-FX-02", "IN-42")
def test_trade_on_a_target_holiday_uses_previous_list(run):
    b, a = usd_sale("2026-05-01")
    r = run(b.report(), rates=Rates().with_rate("2026-04-30", USD="1.6"))
    assert close(r.kdvp.long(a.isin).sales[0].value, D(100))


@pytest.mark.spec("S-FX-03", "IN-42")
def test_first_of_month_without_list_uses_previous_month(run):
    b, a = usd_sale("2026-06-01")
    r = run(b.report(), rates=Rates().without("2026-06-01").with_rate("2026-05-29", USD="1.6"))
    assert close(r.kdvp.long(a.isin).sales[0].value, D(100))


@pytest.mark.spec("S-FX-03", "IN-42", "CLI-20")
@pytest.mark.new_only("audit report")
def test_rate_fallback_is_recorded(run):
    b, a = usd_sale("2026-06-01")
    r = run(b.report(), rates=Rates().without("2026-06-01"))
    assert b"2026-05-29" in r.files["porocilo.csv"]


@pytest.mark.spec("S-FX-04", "IN-42")
@pytest.mark.legacy_xfail("B67")
def test_no_rate_within_seven_days_makes_only_that_row_incomplete(run):
    b, a = usd_sale("2026-03-12")
    keep = stock("KEEP")
    b.buy(keep, "2025-03-03", 1, 1)
    b.sell(keep, "2026-03-20", 1, 2)
    rates = Rates().without(*[f"2026-03-{d:02d}" for d in range(1, 16)])
    r = run(b.report(), rates=rates)
    r.assert_ok()
    assert r.exit_code == 1
    assert r.kdvp.find(isin=a.isin) == []
    assert r.kdvp.long(keep.isin)


@pytest.mark.spec("S-FX-05", "IN-42")
@pytest.mark.legacy_xfail("B67")
def test_currency_missing_from_the_list(run):
    b = Book()
    a = stock("TSM", currency="TWD")
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-03-02", 10, 110)
    keep = stock("KEEP")
    b.buy(keep, "2025-03-03", 1, 1)
    b.sell(keep, "2026-03-20", 1, 2)
    r = run(b.report())
    r.assert_ok()
    assert r.exit_code == 1
    assert r.kdvp.long(keep.isin)


@pytest.mark.spec("S-FX-06", "IN-43")
def test_cnh_uses_cny_rate(run):
    b = Book()
    a = stock("ZCNH", currency="CNH")
    b.buy(a, "2025-03-03", 10, 80)
    b.sell(a, "2026-03-02", 10, 96)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert close(lst.purchases[0].value, D(10))
    assert close(lst.sales[0].value, D(12))


@pytest.mark.spec("S-FX-08", "IN-44", "IN-46")
@pytest.mark.new_only("rate cache")
def test_garbage_download_keeps_cache(run, tmp_path):
    garbage = tmp_path / "garbage.xml"
    garbage.write_text("<html>Service unavailable</html>")
    b, a = usd_sale("2026-03-02")
    case = Case(reports=[b.report()], rates=None, env={"IB_EDAVKI_RATES_URL": garbage.as_uri()})
    from support.drivers import NewDriver
    work = tmp_path / "w"
    (work / "cache").mkdir(parents=True)
    (work / "cache" / "bsrate-2026-12-01.xml").write_text(Rates().xml(), encoding="utf-8")
    r = NewDriver().run(case, work)
    r.assert_ok()
    assert r.exit_code == 0
    assert close(r.kdvp.long(a.isin).sales[0].value, D(128))


@pytest.mark.spec("S-FX-09", "IN-44")
@pytest.mark.new_only("rate cache")
def test_offline_with_empty_cache_exits_3(run, tmp_path):
    b, a = usd_sale("2026-03-02")
    r = run(Case(reports=[b.report()], rates=None, env={"IB_EDAVKI_RATES_URL": (tmp_path / "missing.xml").as_uri()}))
    r.assert_ok()
    assert r.exit_code == 3
    assert r.forms_present() == set()


@pytest.mark.spec("S-FX-10", "IN-44")
@pytest.mark.new_only("rate cache")
def test_cache_file_name_contains_iso_date(run, tmp_path):
    import datetime as dt
    src = tmp_path / "rates.xml"
    src.write_text(Rates().xml(), encoding="utf-8")
    b, a = usd_sale("2026-03-02")
    r = run(Case(reports=[b.report()], rates=None, env={"IB_EDAVKI_RATES_URL": src.as_uri()}))
    r.assert_ok()
    names = [p.name for p in (r.workdir / "cache").iterdir()]
    assert f"bsrate-{dt.date.today().isoformat()}.xml" in names
