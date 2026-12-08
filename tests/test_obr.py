"""Doh-Obr: interest (docs/spec/06-doh-obr.md, scenarios S-OBR)."""
from decimal import Decimal as D

import pytest

from support.builders import Book, Rates, bill, bond, stock, yearly_reports
from support.helpers import assert_schema_valid, close

pytestmark = pytest.mark.spec("06-doh-obr")

USD = D("1.25")
IBIE = "Interactive Brokers Ireland Limited"
IBCE = "Interactive Brokers Central Europe Zrt."


@pytest.mark.spec("S-OBR-01", "OBR-01", "OBR-12", "OBR-50", "OBR-51", "OQ-24")
def test_broker_credit_interest(run):
    b = Book(entity="IB-IE")
    b.interest("2026-05-05", "12.5", "USD")
    r = run(b.report())
    r.assert_ok()
    row = r.obr.rows[0]
    assert row["Date"] == "2026-05-05"
    assert row["Name"] == IBIE
    assert row["IdentificationNumber"] == "657406"
    assert row["Address"]
    assert (row["Country"], row["Country2"]) == ("IE", "IE")
    assert (row["Value"], row["ForeignTax"]) == ("10.00", "0.00")
    assert "TaxNumber" not in row
    assert r.obr.workflow == "O"
    assert r.obr.header["Period"] == "2026"
    assert r.obr.header["ResidentOfRepublicOfSlovenia"] == "true"
    assert r.obr.header["Country"] == "SI"
    assert_schema_valid(r)


@pytest.mark.spec("S-OBR-01", "OBR-01", "OQ-24")
@pytest.mark.legacy_xfail("B29")
def test_broker_interest_type_code_is_4(run):
    b = Book()
    b.interest("2026-05-05", 10, "EUR")
    assert run(b.report()).obr.rows[0]["Type"] == "4"


@pytest.mark.spec("S-OBR-17", "OBR-51")
@pytest.mark.legacy_xfail("B56")
def test_header_flags_and_structure(run):
    b = Book()
    b.interest("2026-05-05", 10, "EUR")
    r = run(b.report())
    doc = r.obr.root.find("body/Doh_Obr")
    assert r.obr.root.find("body/bodyContent") is not None
    assert len(doc.findall("Interest")) == 1
    assert r.obr.root.find("Header/Workflow") is None
    assert (r.obr.header.get("SelfReport"), r.obr.header.get("WfTypeU")) == ("false", "false")


@pytest.mark.spec("S-OBR-02", "OBR-02", "OQ-25")
def test_securities_lending_income_is_interest(run):
    b = Book()
    b.syep_interest("2026-05-05", "6.25", "USD")
    b.cyep_income("2026-06-03", "3.75", "USD")
    r = run(b.report())
    assert [(row["Date"], row["Value"]) for row in r.obr.rows] == [("2026-05-05", "5.00"), ("2026-06-03", "3.00")]
    assert {row["Name"] for row in r.obr.rows} == {IBIE}


@pytest.mark.spec("S-OBR-03", "OBR-05")
@pytest.mark.legacy_xfail("B24")
def test_fees_and_debit_interest_are_not_netted(run):
    b = Book()
    b.interest("2026-05-05", 10, "EUR")
    b.broker_fee("2026-05-05", -4, "EUR", desc="EUR MARKET DATA FEES FOR APR-2026")
    b.interest_paid("2026-05-05", 2, "EUR")
    r = run(b.report())
    assert [row["Value"] for row in r.obr.rows] == ["10.00"]


@pytest.mark.spec("S-OBR-03", "OBR-05")
@pytest.mark.legacy_xfail("B33")
def test_only_fees_no_file(run):
    b = Book()
    b.broker_fee("2026-05-05", -4, "EUR", desc="EUR MARKET DATA FEES FOR APR-2026")
    r = run(b.report())
    assert r.obr is None


@pytest.mark.spec("S-OBR-04", "OBR-10")
@pytest.mark.legacy_xfail("B59")
def test_interest_tax_booked_the_next_day(run):
    b = Book()
    b.interest("2026-06-03", "12.5", "USD", month="MAY-2026")
    b.syep_interest("2026-06-03", "2.5", "USD", month="MAY-2026")
    b.interest_tax("2026-06-04", "-2.5", "USD", month="MAY-2026")
    r = run(b.report())
    row = r.obr.one(Date="2026-06-03")
    assert row["Value"] == "12.00"
    assert row["ForeignTax"] == "2.00"


@pytest.mark.spec("S-OBR-04", "OBR-10")
def test_interest_tax_same_day(run):
    b = Book()
    b.interest("2026-05-05", 10, "EUR", month="APR-2026")
    b.interest_tax("2026-05-05", -2, "EUR", month="APR-2026")
    r = run(b.report())
    assert r.obr.rows[0]["ForeignTax"] == "2.00"


@pytest.mark.spec("S-OBR-04", "OBR-10")
@pytest.mark.legacy_xfail("B59")
def test_interest_tax_per_currency_and_month(run):
    b = Book()
    for month, day, tax_day in (("JUN-2026", "2026-07-06", "2026-07-07"), ("JUL-2026", "2026-08-05", "2026-08-05")):
        b.interest(day, 10, "EUR", month=month)
        b.interest(day, "12.5", "USD", month=month)
        b.interest_tax(tax_day, -2, "EUR", month=month)
        b.interest_tax(tax_day, "-2.5", "USD", month=month)
    r = run(b.report())
    assert [(row["Date"], row["Value"], row["ForeignTax"]) for row in r.obr.rows] == [
        ("2026-07-06", "20.00", "4.00"), ("2026-08-05", "20.00", "4.00")]


@pytest.mark.spec("S-OBR-05", "OBR-10")
@pytest.mark.legacy_xfail("B63")
def test_charge_and_partial_refund_are_netted(run):
    b = Book()
    b.interest("2026-05-05", 10, "EUR", month="APR-2026")
    b.interest_tax("2026-05-05", -2, "EUR", month="APR-2026")
    b.interest_tax("2026-05-05", 1, "EUR", month="APR-2026")
    r = run(b.report())
    assert r.obr.rows[0]["ForeignTax"] == "1.00"


@pytest.mark.spec("S-OBR-06", "OBR-11")
@pytest.mark.new_only("messages")
def test_interest_tax_without_interest_is_reported(run):
    b = Book()
    b.interest_tax("2026-05-05", -2, "EUR", month="APR-2026")
    r = run(b.report())
    r.assert_ok()
    assert r.has_message("OBR-11")


@pytest.mark.spec("OBR-13", "OQ-20")
@pytest.mark.new_only("messages")
def test_irish_withholding_above_treaty_rate_is_explained(run):
    b = Book()
    b.interest("2026-05-05", 10, "EUR", month="APR-2026")
    b.interest_tax("2026-05-05", -2, "EUR", month="APR-2026")
    r = run(b.report())
    assert r.obr.rows[0]["ForeignTax"] == "2.00"
    assert r.has_message("OBR-13", "5")


@pytest.mark.spec("S-OBR-07", "OBR-21", "OBR-12")
@pytest.mark.legacy_xfail("B5")
def test_same_day_interest_of_two_entities_stays_separate(run):
    ce, ie = Book("U5000001", "IB-CE"), Book("U9000001", "IB-IE")
    ce.interest("2024-07-03", 10, "EUR")
    ie.interest("2024-07-03", 30, "EUR")
    r = run(yearly_reports(ce, ie, years=[2024]), year=2024)
    assert sorted((row["Name"], row["Value"]) for row in r.obr.rows) == [(IBCE, "10.00"), (IBIE, "30.00")]


@pytest.mark.spec("S-OBR-08", "OBR-21")
def test_same_day_interest_in_two_currencies_is_one_row(run):
    b = Book()
    b.interest("2026-05-05", "12.5", "USD")
    b.interest("2026-05-05", 5, "EUR")
    r = run(b.report())
    assert [row["Value"] for row in r.obr.rows] == ["15.00"]


@pytest.mark.spec("S-OBR-09", "OBR-20", "IN-42")
@pytest.mark.legacy_xfail("B4")
def test_interest_on_a_day_without_rate_uses_previous_month_rate(run):
    b = Book()
    b.interest("2026-03-04", "12.5", "USD")
    b.interest("2026-06-01", 20, "USD")
    rates = Rates().without("2026-06-01").with_rate("2026-05-29", USD="2")
    r = run(b.report(), rates=rates)
    assert r.obr.one(Date="2026-06-01")["Value"] == "10.00"


@pytest.mark.spec("S-OBR-10", "OBR-12")
def test_payer_follows_the_entity_of_each_account(run):
    ce, ie = Book("U5000001", "IB-CE"), Book("U9000001", "IB-IE")
    ce.interest("2024-07-03", 10, "EUR")
    ie.interest("2024-09-04", 10, "EUR")
    r = run(yearly_reports(ce, ie, years=[2024]), year=2024)
    assert [(row["Date"], row["Name"], row["Country"]) for row in r.obr.rows] == [
        ("2024-07-03", IBCE, "HU"), ("2024-09-04", IBIE, "IE")]


@pytest.mark.spec("S-OBR-11", "OBR-12")
@pytest.mark.legacy_xfail("B60")
def test_unknown_entity_code_used_as_name(run):
    b = Book(entity="IB-XX")
    b.interest("2026-05-05", 10, "EUR")
    r = run(b.report())
    assert r.obr.rows[0]["Name"] == "IB-XX"


@pytest.mark.spec("S-OBR-12", "OBR-03")
@pytest.mark.legacy_xfail("B61")
def test_bond_coupon_is_interest_type_2(run):
    b = Book()
    t = bond("T 2 1/2 12/31/26", maturity="2026-12-31")
    b.buy(t, "2026-05-12", 20000, "99.1", accrued="123.45")
    b.bond_accrued_paid(t, "2026-05-13", "123.45")
    b.bond_coupon(t, "2026-06-30", "250.00")
    r = run(b.report())
    row = r.obr.one(Type="2")
    assert (row["Date"], row["Value"], row["Country"], row["Country2"]) == ("2026-06-30", "200.00", "US", "US")


@pytest.mark.spec("OBR-08", "OQ-31")
@pytest.mark.new_only("messages")
def test_accrued_interest_paid_is_not_deducted_but_reported(run):
    b = Book()
    t = bond("T 2 1/2 12/31/26", maturity="2026-12-31")
    b.buy(t, "2026-05-12", 20000, "99.1", accrued="123.45")
    b.bond_accrued_paid(t, "2026-05-13", "123.45")
    b.bond_coupon(t, "2026-06-30", "250.00")
    r = run(b.report())
    assert r.obr.one(Type="2")["Value"] == "200.00"
    assert r.has_message("OBR-08", "123.45")


@pytest.mark.spec("OBR-09")
@pytest.mark.new_only("messages")
def test_missing_coupon_rows_are_flagged(run):
    b = Book()
    t = bond("T 2 1/2 12/31/26", maturity="2026-12-31")
    b.buy(t, "2026-05-12", 20000, "99.1", accrued="123.45")
    r = run(b.report())
    assert r.has_message("OBR-09", "Bond Interest")


@pytest.mark.spec("S-OBR-13", "OBR-30", "OQ-27")
@pytest.mark.legacy_xfail("B62")
def test_tbill_held_to_maturity(run):
    b = Book()
    tb = bill("912797ZZ9", maturity="2026-06-25")
    b.buy(tb, "2026-03-10", 30000, "98.75")
    b.bill_maturity(tb, "2026-06-25")
    rates = Rates().with_rate("2026-03-10", USD="1.1").with_rate("2026-06-25", USD="1.25")
    r = run(b.report(), rates=rates)
    row = r.obr.one(Type="8")
    assert row["Date"] == "2026-06-25"
    assert row["Value"] == "300.00"
    assert row["Country"] == "US"
    assert r.kdvp is None or r.kdvp.lists == []
    assert r.difi is None or r.difi.lists == []


@pytest.mark.spec("S-OBR-14", "OBR-30")
@pytest.mark.legacy_xfail("B62")
def test_tbill_sold_before_maturity(run):
    b = Book()
    tb = bill("912797ZZ9", maturity="2026-06-25")
    b.buy(tb, "2026-03-10", 30000, "98.75")
    b.sell(tb, "2026-06-01", 30000, "99.4")
    r = run(b.report())
    assert r.obr.one(Type="8")["Value"] == "156.00"


@pytest.mark.spec("S-OBR-14", "OBR-30")
def test_tbill_sold_at_a_loss_reports_nothing(run):
    b = Book()
    tb = bill("912797ZZ9", maturity="2026-06-25")
    b.buy(tb, "2026-03-10", 30000, "98.75")
    b.sell(tb, "2026-06-01", 30000, "98.5")
    r = run(b.report())
    r.assert_ok()
    assert r.obr is None or r.obr.where(Type="8") == []


@pytest.mark.spec("S-OBR-15", "LED-10i", "OBR-31")
def test_bond_sold_at_a_gain_is_not_reported_anywhere(run):
    b = Book()
    t = bond("T 4 02/15/34", maturity="2034-02-15")
    b.buy(t, "2025-03-03", 10000, 95)
    b.sell(t, "2026-03-02", 10000, 99)
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp is None or r.kdvp.lists == []
    assert r.difi is None or r.difi.lists == []


@pytest.mark.spec("S-OBR-15", "LED-64")
def test_bond_maturity_is_not_a_capital_gain(run):
    b = Book()
    t = bond("T 2 1/2 12/31/26", maturity="2026-12-31")
    b.buy(t, "2026-05-12", 20000, "99.1")
    b.bond_maturity(t, "2026-12-31")
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp is None or r.kdvp.lists == []


@pytest.mark.spec("S-OBR-16", "OBR-52")
@pytest.mark.legacy_xfail("B33")
def test_no_interest_no_file(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 1, 1)
    b.sell(a, "2026-03-02", 1, 2)
    assert run(b.report()).obr is None


@pytest.mark.spec("S-OBR-18", "OBR-22")
def test_interest_below_half_a_cent_is_omitted(run):
    b = Book()
    b.interest("2026-05-05", "0.004", "EUR")
    b.interest("2026-06-03", 1, "EUR")
    r = run(b.report())
    assert [row["Date"] for row in r.obr.rows] == ["2026-06-03"]


@pytest.mark.spec("OBR-07")
def test_only_interest_dated_in_the_tax_year(run):
    b = Book()
    b.interest("2025-12-03", 1, "EUR")
    b.interest("2026-01-06", 2, "EUR")
    b.interest("2027-01-05", 3, "EUR")
    r = run(b.report())
    assert [row["Date"] for row in r.obr.rows] == ["2026-01-06"]


@pytest.mark.spec("OBR-23", "OBR-52")
def test_rows_ordered_by_date_and_schema_valid(run):
    b = Book()
    b.interest("2026-09-03", 1, "EUR")
    b.interest("2026-03-04", 2, "EUR")
    b.syep_interest("2026-06-03", 3, "USD")
    r = run(b.report())
    assert [row["Date"] for row in r.obr.rows] == ["2026-03-04", "2026-06-03", "2026-09-03"]
    assert_schema_valid(r)
