"""Doh-Div: dividends (docs/spec/05-doh-div.md, scenarios S-DIV)."""
from decimal import Decimal as D

import pytest

from support.builders import Book, Rates, Report, etf, stock, yearly_reports
from support.helpers import assert_schema_valid, close

pytestmark = pytest.mark.spec("05-doh-div")

USD = D("1.25")


def usd(x):
    return D(x) / USD


def company_of(inst, name="Apple Inc.", tax_number="942404110", address="One Apple Park Way, Cupertino, CA 95014",
               country="US"):
    return {"isin": inst.isin, "conid": inst.conid, "symbol": inst.symbol, "name": name, "tax_number": tax_number,
            "address": address, "country": country}


def two_cents(x):
    return D(x).quantize(D("0.01"))


# ----------------------------------------------------------------------------- basic row


@pytest.mark.spec("S-DIV-01", "DIV-10", "DIV-20", "DIV-30", "DIV-31", "DIV-32", "DIV-33", "DIV-34", "DIV-35",
                  "DIV-36", "DIV-37", "DIV-38", "DIV-39", "DIV-40")
def test_dividend_with_withholding_tax(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", 24, tax="3.60")
    r = run(b.report(), companies=[company_of(a)])
    r.assert_ok()
    row = r.div.one(Date="2026-05-11")
    assert row["PayerIdentificationNumber"] == "942404110"
    assert row["PayerName"] == "Apple Inc."
    assert row["PayerAddress"].startswith("One Apple Park Way")
    assert row["PayerCountry"] == "US"
    assert row["Type"] == "1"
    assert row["Value"] == "19.20"
    assert row["ForeignTax"] == "2.88"
    assert row["SourceCountry"] == "US"
    assert "10/01" in row["ReliefStatement"] and "10. člena" in row["ReliefStatement"]
    assert r.div.workflow == "O"
    assert r.div.header["Period"] == "2026"
    assert r.div.header["IsResident"] == "true"
    assert r.div.header["ResidentCountry"] == "SI"
    assert_schema_valid(r)


@pytest.mark.spec("DIV-40")
@pytest.mark.legacy_xfail("B56")
def test_header_carries_self_report_and_wf_flags(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", 24, tax="3.60")
    r = run(b.report(), companies=[company_of(a)])
    assert r.div.header.get("SelfReport") == "false"
    assert r.div.header.get("WfTypeU") == "false"


@pytest.mark.spec("S-DIV-25", "DIV-40")
def test_dividend_rows_are_siblings_of_doh_div(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", 24, tax="3.60")
    r = run(b.report(), companies=[company_of(a)])
    body = r.div.root.find("body")
    assert body.find("Doh_Div") is not None
    assert body.find("Doh_Div/Dividend") is None
    assert len(body.findall("Dividend")) == 1


@pytest.mark.spec("S-DIV-02", "DIV-01")
def test_only_dividends_dated_in_the_tax_year(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2025-12-15", 10, tax="1.5")
    b.dividend(a, "2026-05-11", 24, tax="3.60")
    b.dividend(a, "2027-01-15", 10, tax="1.5")
    r = run(b.report(), companies=[company_of(a)])
    assert [row["Date"] for row in r.div.rows] == ["2026-05-11"]


@pytest.mark.spec("S-DIV-21", "DIV-20")
def test_eur_dividend_is_not_converted(run):
    b = Book()
    a = stock("ZALV", currency="EUR", country="DE")
    b.dividend(a, "2026-05-11", "11.40", tax="3.01", tax_country="DE")
    r = run(b.report(), companies=[company_of(a, name="Allianz SE", tax_number="DE811268545",
                                              address="Koeniginstrasse 28, Muenchen", country="DE")])
    row = r.div.rows[0]
    assert (row["Value"], row["ForeignTax"]) == ("11.40", "3.01")


@pytest.mark.spec("S-DIV-20", "IN-42", "DIV-20")
def test_dividend_on_a_weekend_uses_last_published_rate(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-16", 32, tax="4.80")  # Saturday
    rates = Rates().with_rate("2026-05-15", USD="1.6")
    r = run(b.report(), companies=[company_of(a)], rates=rates)
    row = r.div.rows[0]
    assert (row["Value"], row["ForeignTax"]) == ("20.00", "3.00")


# ----------------------------------------------------------------------------- withholding tax


@pytest.mark.spec("S-DIV-03", "DIV-12", "DIV-20")
def test_tax_refund_booked_next_year_belongs_to_the_dividend(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    action = b.dividend(a, "2026-12-15", 100, tax="30")
    b.withholding(a, "2026-12-15", 15, action=action, report_date="2027-02-10")
    reports = yearly_reports(b, years=[2026, 2027])
    rates = Rates().with_rate("2027-02-10", USD="2")
    r = run(reports, companies=[company_of(a)], rates=rates)
    row = r.div.rows[0]
    assert row["Value"] == "80.00"
    assert row["ForeignTax"] == "12.00"


@pytest.mark.spec("S-DIV-04", "DIV-12")
def test_tax_charge_reversal_and_new_charge_are_netted(run):
    b = Book()
    a = stock("ZREI", currency="USD", sub="REIT")
    action = b.dividend(a, "2026-03-13", 100, tax="30")
    b.withholding(a, "2026-03-13", 30, action=action, report_date="2026-04-02")
    b.withholding(a, "2026-03-13", -15, action=action, report_date="2026-04-02")
    r = run(b.report(), companies=[company_of(a, name="Realty Income Corp")])
    assert r.div.rows[0]["ForeignTax"] == "12.00"


@pytest.mark.spec("S-DIV-05", "DIV-11")
def test_reversal_and_reissue_leave_the_net_amount(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    action = b.dividend(a, "2026-05-11", 100)
    b.dividend_reversal(a, "2026-05-11", 100, action=action)
    b.dividend(a, "2026-05-11", 98, action=action)
    r = run(b.report(), companies=[company_of(a)])
    assert [row["Value"] for row in r.div.rows] == ["78.40"]


@pytest.mark.spec("S-DIV-06", "DIV-11")
def test_fully_reversed_dividend_has_no_row(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    action = b.dividend(a, "2026-05-11", 100)
    b.dividend_reversal(a, "2026-05-11", 100, action=action)
    r = run(b.report(), companies=[company_of(a)])
    assert r.div is None or r.div.rows == []


@pytest.mark.spec("S-DIV-07", "DIV-11")
def test_lone_negative_dividend_has_no_row(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend_reversal(a, "2026-05-11", 100, action="999")
    r = run(b.report(), companies=[company_of(a)])
    assert r.div is None or r.div.rows == []


@pytest.mark.spec("S-DIV-08", "DIV-10", "DIV-21")
@pytest.mark.legacy_xfail("B49")
def test_old_report_without_action_ids_two_dividends_same_day(run):
    b = Book()
    a = stock("ZREI", currency="USD", sub="REIT")
    b.dividend(a, "2026-03-13", 20, tax="3", per_share="0.20", use_action=False)
    b.dividend(a, "2026-03-13", 5, tax="0.75", per_share="0.05", kind="Bonus Dividend", use_action=False)
    r = run(b.report(), companies=[company_of(a, name="Realty Income Corp")])
    assert len(r.div.rows) == 1
    assert (r.div.rows[0]["Value"], r.div.rows[0]["ForeignTax"]) == ("20.00", "3.00")


@pytest.mark.spec("S-DIV-08", "DIV-10")
def test_old_report_tax_rows_join_matching_dividend(run):
    b = Book()
    x = stock("XXX", currency="USD")
    y = stock("YYY", currency="USD")
    b.dividend(x, "2026-03-13", 20, tax="3", use_action=False)
    b.dividend(y, "2026-03-13", 40, tax="12", use_action=False)
    r = run(b.report(), companies=[company_of(x, name="X Corp", tax_number="1"),
                                   company_of(y, name="Y Corp", tax_number="2")])
    by_name = {row["PayerName"]: row for row in r.div.rows}
    assert by_name["X Corp"]["ForeignTax"] == "2.40"
    assert by_name["Y Corp"]["ForeignTax"] == "9.60"


@pytest.mark.spec("S-DIV-09", "DIV-13")
@pytest.mark.legacy_xfail("B50")
def test_orphan_tax_row_does_not_stop_the_run(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    orphan = stock("GONE", currency="USD")
    b.dividend(a, "2026-05-11", 24, tax="3.60")
    b.withholding(orphan, "2026-05-11", -3, action="")
    r = run(b.report(), companies=[company_of(a)])
    r.assert_ok()
    assert r.exit_code in (0, 1)
    assert len(r.div.rows) == 1


@pytest.mark.spec("S-DIV-09", "DIV-13")
@pytest.mark.new_only("messages")
def test_orphan_tax_row_is_reported(run):
    b = Book()
    orphan = stock("GONE", currency="USD")
    b.withholding(orphan, "2026-05-11", -3, action="")
    r = run(b.report())
    assert r.has_message("DIV-13", "GONE")


@pytest.mark.spec("S-DIV-10", "IN-02", "DIV-10")
@pytest.mark.legacy_xfail("B6")
def test_newest_report_first_gives_the_same_result(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    action = b.dividend(a, "2026-12-15", 100, tax="30")
    b.withholding(a, "2026-12-15", 15, action=action, report_date="2027-02-10")
    r = run(list(reversed(yearly_reports(b, years=[2026, 2027]))), companies=[company_of(a)])
    r.assert_ok()
    assert r.div.rows[0]["ForeignTax"] == "12.00"


@pytest.mark.spec("S-DIV-11", "DIV-12")
@pytest.mark.legacy_xfail("B51")
def test_net_refund_larger_than_tax_is_written_as_zero(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    action = b.dividend(a, "2026-05-11", 100, tax="15")
    b.withholding(a, "2026-05-11", 20, action=action)
    r = run(b.report(), companies=[company_of(a)])
    assert r.div.rows[0]["ForeignTax"] == "0.00"


@pytest.mark.spec("S-DIV-15", "DIV-14", "OQ-20")
def test_tax_above_treaty_rate_is_written_as_withheld(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", 100, tax="30")
    r = run(b.report(), companies=[company_of(a)])
    assert r.div.rows[0]["ForeignTax"] == "24.00"


@pytest.mark.spec("S-DIV-15", "DIV-14")
@pytest.mark.new_only("messages")
def test_tax_above_treaty_rate_is_explained(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", 100, tax="30")
    r = run(b.report(), companies=[company_of(a)])
    assert r.has_message("DIV-14", "15")


@pytest.mark.spec("DIV-22")
@pytest.mark.legacy_xfail("B57")
def test_foreign_tax_never_exceeds_value(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", 10, tax="12")
    r = run(b.report(), companies=[company_of(a)])
    row = r.div.rows[0]
    assert D(row["ForeignTax"]) <= D(row["Value"])


# ----------------------------------------------------------------------------- merging and filtering


@pytest.mark.spec("S-DIV-12", "DIV-21")
@pytest.mark.legacy_xfail("B49")
def test_two_payments_of_one_payer_on_one_day_are_merged(run):
    b = Book()
    a = stock("ZREI", currency="USD", sub="REIT")
    b.dividend(a, "2026-03-13", 20, tax="3")
    b.dividend(a, "2026-03-13", 5, tax="0.75", kind="Bonus Dividend")
    r = run(b.report(), companies=[company_of(a, name="Realty Income Corp")])
    assert len(r.div.rows) == 1
    assert (r.div.rows[0]["Value"], r.div.rows[0]["ForeignTax"]) == ("20.00", "3.00")


@pytest.mark.spec("S-DIV-13", "DIV-02", "DIV-21", "OQ-18")
@pytest.mark.legacy_xfail("B49")
def test_dividend_and_payment_in_lieu_same_day_are_merged(run):
    b = Book()
    a = stock("ZREI", currency="USD", sub="REIT")
    b.dividend(a, "2026-03-13", 20, tax="3")
    b.payment_in_lieu(a, "2026-03-13", 5, tax="0.75")
    r = run(b.report(), companies=[company_of(a, name="Realty Income Corp")])
    assert len(r.div.rows) == 1
    assert r.div.rows[0]["Value"] == "20.00"


@pytest.mark.spec("S-DIV-13", "DIV-02", "OQ-18")
def test_payment_in_lieu_alone_is_a_dividend(run):
    b = Book()
    a = stock("ZREI", currency="USD", sub="REIT")
    b.payment_in_lieu(a, "2026-03-13", 24, tax="3.60")
    r = run(b.report(), companies=[company_of(a, name="Realty Income Corp")])
    row = r.div.rows[0]
    assert (row["Type"], row["Value"], row["ForeignTax"], row["PayerName"]) == ("1", "19.20", "2.88", "Realty Income Corp")


@pytest.mark.spec("S-DIV-12", "DIV-21")
def test_same_day_dividends_of_different_payers_stay_separate(run):
    b = Book()
    x = stock("XXX", currency="USD")
    y = stock("YYY", currency="USD")
    b.dividend(x, "2026-03-13", 20)
    b.dividend(y, "2026-03-13", 40)
    r = run(b.report(), companies=[company_of(x, name="X Corp", tax_number="1"),
                                   company_of(y, name="Y Corp", tax_number="2")])
    assert sorted(row["PayerName"] for row in r.div.rows) == ["X Corp", "Y Corp"]


@pytest.mark.spec("S-DIV-14", "DIV-22")
def test_dividend_below_half_a_cent_is_omitted(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", "0.005")
    keep = stock("KEEP", currency="USD")
    b.dividend(keep, "2026-05-11", 10)
    r = run(b.report(), companies=[company_of(a), company_of(keep, name="Keep Inc", tax_number="3")])
    assert [row["PayerName"] for row in r.div.rows] == ["Keep Inc"]


@pytest.mark.spec("S-DIV-22", "DIV-06")
def test_dividend_fee_is_ignored(run):
    b = Book()
    a = stock("ZSGN", currency="USD", sub="ADR")
    action = b.dividend(a, "2026-05-11", 20, tax="3")
    b.dividend_fee(a, "2026-05-11", "0.50", action=action)
    r = run(b.report(), companies=[company_of(a, name="SGN plc")])
    assert (r.div.rows[0]["Value"], r.div.rows[0]["ForeignTax"]) == ("16.00", "2.40")


@pytest.mark.spec("S-DIV-23", "DIV-31", "OQ-21")
@pytest.mark.legacy_xfail("B55")
def test_long_payer_identification_number_written_in_full(run):
    b = Book()
    a = stock("ZWYN", currency="USD")
    b.dividend(a, "2026-05-11", 10)
    r = run(b.report(), companies=[company_of(a, name="Wynn Macau", tax_number="254900NMDQ8ENTHU1I31", country="MO")])
    assert r.div.rows[0]["PayerIdentificationNumber"] == "254900NMDQ8ENTHU1I31"


@pytest.mark.spec("S-DIV-24", "DIV-41")
@pytest.mark.legacy_xfail("B33")
def test_no_dividends_no_file(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 1, 1)
    b.sell(a, "2026-03-02", 1, 2)
    r = run(b.report())
    assert r.div is None


@pytest.mark.spec("S-DIV-25", "DIV-23", "DIV-41")
def test_rows_ordered_by_date_and_schema_valid(run):
    b = Book()
    x = stock("XXX", currency="USD")
    y = stock("YYY", currency="USD")
    b.dividend(y, "2026-09-14", 40, tax="6")
    b.dividend(x, "2026-03-13", 20, tax="3")
    b.dividend(x, "2026-06-12", 20, tax="3")
    r = run(b.report(), companies=[company_of(x, name="X Corp", tax_number="1"),
                                   company_of(y, name="Y Corp", tax_number="2")])
    assert [row["Date"] for row in r.div.rows] == ["2026-03-13", "2026-06-12", "2026-09-14"]
    assert_schema_valid(r)


# ----------------------------------------------------------------------------- payer data


@pytest.mark.spec("S-DIV-16", "DIV-39")
def test_country_without_treaty_has_empty_relief_statement(run):
    b = Book()
    a = stock("ZPBR", currency="USD", country="BR", sub="ADR")
    b.dividend(a, "2026-05-11", 20, tax="3", tax_country="BR")
    r = run(b.report(), companies=[company_of(a, name="Petrobras", tax_number="33000167000101",
                                              address="Av. Henrique Valadares 28, Rio de Janeiro", country="BR")])
    assert r.div.rows[0].get("ReliefStatement", "") == ""


@pytest.mark.spec("S-DIV-16", "DIV-39")
@pytest.mark.legacy_xfail("B58")
def test_no_foreign_tax_no_relief_statement(run):
    b = Book()
    a = stock("ZASM", currency="EUR", country="NL")
    b.dividend(a, "2026-05-11", 20)
    r = run(b.report(), companies=[company_of(a, name="ASML Holding", tax_number="NL0101", address="Veldhoven",
                                              country="NL")])
    row = r.div.rows[0]
    assert row["ForeignTax"] == "0.00"
    assert row.get("ReliefStatement", "") == ""


@pytest.mark.spec("S-DIV-17", "DIV-32", "DIV-33", "DIV-34")
@pytest.mark.legacy_xfail("B52")
def test_unknown_payer_uses_description_address_fallback_and_isin_country(run):
    b = Book()
    a = stock("UNK", currency="USD", country="CA", description="UNKNOWN MINING CORP")
    b.dividend(a, "2026-05-11", 20, tax="3", tax_country="CA")
    r = run(b.report())
    row = r.div.rows[0]
    assert row["PayerName"] == "UNKNOWN MINING CORP"
    assert row["PayerAddress"]
    assert row["PayerCountry"] == "CA"
    assert row["SourceCountry"] == "CA"
    assert_schema_valid(r)


@pytest.mark.spec("S-DIV-17", "DIV-42")
@pytest.mark.new_only("messages")
def test_unknown_payer_is_listed_in_messages(run):
    b = Book()
    a = stock("UNK", currency="USD", description="UNKNOWN MINING CORP")
    b.dividend(a, "2026-05-11", 20)
    r = run(b.report())
    assert r.has_message("DIV-42", "UNK")


@pytest.mark.spec("S-DIV-17", "DIV-34")
@pytest.mark.legacy_xfail("B52")
def test_issuer_country_code_used_when_payer_unknown(run):
    b = Book()
    a = stock("ZSHL", currency="USD", country="GB", issuer_country="GB", description="SHELL PLC")
    b.dividend(a, "2026-05-11", 20)
    r = run(b.report())
    assert r.div.rows[0]["PayerCountry"] == "GB"


@pytest.mark.spec("S-DIV-18", "DIV-04", "OQ-19")
@pytest.mark.legacy_xfail("B53")
def test_etf_distribution_is_type_4(run):
    b = Book()
    e = etf("ZVHY", currency="USD")
    b.dividend(e, "2026-06-24", 30)
    r = run(b.report(), companies=[company_of(e, name="Vanguard FTSE All-World High Div ETF", tax_number="IE1",
                                              address="70 Sir John Rogerson's Quay, Dublin", country="IE")])
    assert r.div.rows[0]["Type"] == "4"


@pytest.mark.spec("S-DIV-18", "DIV-04", "OBR-41")
def test_fund_configured_as_interest_goes_to_doh_obr(run):
    b = Book()
    e = etf("ZXEO", currency="EUR")
    b.dividend(e, "2026-06-24", 30)
    r = run(b.report(), instruments=[{"isin": e.isin, "distribution": "interest"}],
            companies=[company_of(e, name="Xtrackers II EUR Overnight", tax_number="LU1", address="Luxembourg",
                                  country="LU")])
    assert r.div is None or r.div.rows == []
    row = r.obr.one(Type="7")
    assert row["Value"] == "30.00"


@pytest.mark.spec("S-DIV-19", "DIV-38", "OQ-22")
@pytest.mark.legacy_xfail("B54")
def test_source_country_is_the_country_that_withheld_tax(run):
    b = Book()
    a = stock("ZMDT", currency="USD", country="IE")
    b.dividend(a, "2026-05-11", 20, tax="3", tax_country="US")
    r = run(b.report(), companies=[company_of(a, name="Medtronic plc", tax_number="IE3", address="Dublin",
                                              country="IE")])
    row = r.div.rows[0]
    assert (row["PayerCountry"], row["SourceCountry"]) == ("IE", "US")


@pytest.mark.spec("S-DIV-26", "DIV-15")
@pytest.mark.new_only("messages")
def test_missing_next_year_report_is_mentioned(run):
    b = Book()
    a = stock("ZAPL", currency="USD")
    b.dividend(a, "2026-05-11", 24, tax="3.60")
    r = run(b.report(2026), companies=[company_of(a)])
    assert r.msgs("DIV-15")
