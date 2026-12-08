"""Doh-KDVP: shares, ETFs and funds (docs/spec/03-doh-kdvp.md, scenarios S-STK, S-SHT, S-ACC, S-WS)."""
from decimal import Decimal as D

import pytest

from support.builders import Book, Rates, Report, etf, fund, stock, yearly_reports
from support.helpers import assert_schema_valid, close

pytestmark = pytest.mark.spec("03-doh-kdvp")


def long_sale_book(currency="EUR", **kw):
    b = Book()
    a = stock("AAA", currency=currency, **kw)
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-02-02", 10, 150)
    return b, a


# ----------------------------------------------------------------------------- basics


@pytest.mark.spec("S-STK-01", "KDVP-01", "KDVP-11", "KDVP-12", "KDVP-14", "KDVP-15", "KDVP-51")
def test_long_position_sold_in_tax_year(run):
    b, a = long_sale_book()
    r = run(b.report())
    r.assert_ok()
    k = r.kdvp
    lst = k.long(a.isin)
    assert lst.summary() == [("P", "2025-03-03", D(10), D(100)), ("S", "2026-02-02", D(10), D(150))]
    assert [row.stock for row in lst.rows] == [D(10), D(0)]
    assert lst.purchases[0].code == "B"
    assert lst.purchases[0].gift_tax == D(0)
    assert lst.code == "AAA"
    assert lst.is_fond == "false"
    assert k.workflow == "O"
    assert k.header["Year"] == "2026"
    assert k.header["PeriodStart"] == "2026-01-01"
    assert k.header["PeriodEnd"] == "2026-12-31"
    assert k.header["IsResident"] == "true"
    assert (k.header["SecurityCount"], k.header["SecurityShortCount"]) == ("1", "0")
    assert k.taxpayer["taxNumber"] == "12345678"
    assert k.taxpayer["taxpayerType"] == "FO"
    assert_schema_valid(r)


@pytest.mark.spec("KDVP-15")
def test_sale_rows_do_not_carry_f10(run):
    b, a = long_sale_book()
    r = run(b.report())
    assert all(row.f10 is None for row in r.kdvp.long(a.isin).sales)


@pytest.mark.spec("KDVP-14")
def test_purchase_rows_do_not_carry_f11(run):
    b, a = long_sale_book()
    r = run(b.report())
    assert all(row.f11 is None for row in r.kdvp.long(a.isin).purchases)


@pytest.mark.spec("S-STK-02", "KDVP-03", "KDVP-05")
@pytest.mark.legacy_xfail("B33")
def test_bought_but_not_sold_produces_no_return(run):
    b = Book()
    b.buy(stock("AAA"), "2026-03-02", 10, 100)
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp is None


@pytest.mark.spec("S-STK-02", "KDVP-03")
def test_instrument_without_disposal_in_year_has_no_list(run):
    b, a = long_sale_book()
    other = stock("BBB")
    b.buy(other, "2026-03-02", 5, 20)
    r = run(b.report())
    assert r.kdvp.find(isin=other.isin) == []


@pytest.mark.spec("S-STK-03", "KDVP-02")
def test_loss_only_still_reported(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-02-02", 10, 50)
    r = run(b.report())
    assert r.kdvp.long(a.isin).summary()[-1] == ("S", "2026-02-02", D(10), D(50))


@pytest.mark.spec("S-STK-02", "KDVP-01")
def test_sale_in_other_year_not_reported(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2024-03-04", 10, 100)
    b.sell(a, "2025-02-03", 10, 150)
    keep = stock("KEEP")
    b.buy(keep, "2025-03-03", 1, 1)
    b.sell(keep, "2026-03-02", 1, 2)
    r = run(b.report())
    assert r.kdvp.find(isin=a.isin) == []


# ----------------------------------------------------------------------------- FIFO and row scope


@pytest.mark.spec("S-STK-04", "KDVP-11")
def test_lot_partly_sold_in_earlier_year_shows_remaining_quantity(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2024-01-12", 320, 10)
    b.sell(a, "2025-05-05", 160, 12)
    b.sell(a, "2026-05-05", 160, 14)
    r = run(yearly_reports(b, years=[2024, 2025, 2026]))
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [("P", "2024-01-12", D(160), D(10)), ("S", "2026-05-05", D(160), D(14))]


@pytest.mark.spec("S-STK-05", "KDVP-11", "OQ-12")
@pytest.mark.legacy_xfail("B32")
def test_full_rows_list_open_lots_and_all_rows_of_the_year(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2024-03-04", 10, 100)
    b.buy(a, "2026-03-02", 10, 200)
    b.sell(a, "2026-06-01", 15, 250)
    b.buy(a, "2026-09-01", 5, 210)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [
        ("P", "2024-03-04", D(10), D(100)),
        ("P", "2026-03-02", D(10), D(200)),
        ("S", "2026-06-01", D(15), D(250)),
        ("P", "2026-09-01", D(5), D(210)),
    ]
    assert [row.stock for row in lst.rows] == [D(10), D(20), D(5), D(10)]


@pytest.mark.spec("S-STK-05", "KDVP-11", "OQ-12")
def test_matched_rows_list_only_consumed_quantities(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2024-03-04", 10, 100)
    b.buy(a, "2025-03-03", 10, 200)
    b.sell(a, "2026-06-01", 15, 250)
    r = run(b.report(), options={"kdvp_rows": "matched"})
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [
        ("P", "2024-03-04", D(10), D(100)),
        ("P", "2025-03-03", D(5), D(200)),
        ("S", "2026-06-01", D(15), D(250)),
    ]
    assert lst.final_stock == D(0)


@pytest.mark.spec("S-STK-05", "LED-22")
@pytest.mark.legacy_xfail("B32")
def test_lots_fully_sold_in_earlier_years_are_not_listed(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2023-03-06", 5, 90)
    b.sell(a, "2024-03-04", 5, 95)
    b.buy(a, "2024-06-03", 10, 100)
    b.sell(a, "2026-06-01", 4, 120)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [("P", "2024-06-03", D(10), D(100)), ("S", "2026-06-01", D(4), D(120))]
    assert lst.final_stock == D(6)


@pytest.mark.spec("S-STK-06", "KDVP-11")
def test_purchase_precedes_sale_with_same_timestamp(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-03-02", 10, 100, time="100000")
    b.sell(a, "2026-03-02", 10, 101, time="100000")
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert [row.kind for row in lst.rows] == ["P", "S"]
    assert [row.stock for row in lst.rows] == [D(10), D(0)]


@pytest.mark.spec("S-STK-06", "KDVP-11")
def test_rows_are_chronological_across_days_and_times(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-03-02", 10, 100, time="150000")
    b.sell(a, "2026-03-03", 5, 101, time="090000")
    b.buy(a, "2026-03-03", 5, 102, time="100000")
    b.sell(a, "2026-03-04", 10, 103, time="080000")
    r = run(b.report())
    dates = [(row.kind, row.date) for row in r.kdvp.long(a.isin).rows]
    assert dates == [("P", "2026-03-02"), ("S", "2026-03-03"), ("P", "2026-03-03"), ("S", "2026-03-04")]


@pytest.mark.spec("S-STK-07", "LED-23")
def test_fills_of_one_order_on_one_day_are_merged(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-03-02", 6, 100, order="777", time="100000")
    b.buy(a, "2026-03-02", 4, 110, order="777", time="100005")
    b.sell(a, "2026-04-01", 10, 120)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.purchases[0].qty == D(10)
    assert close(lst.purchases[0].value, D(104))
    assert len(lst.purchases) == 1


@pytest.mark.spec("S-STK-08", "LED-23")
@pytest.mark.legacy_xfail("B7")
def test_fills_of_one_order_on_different_days_are_not_merged(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 6, 100, order="777")
    b.buy(a, "2025-03-04", 4, 110, order="777")
    b.sell(a, "2026-04-01", 10, 120)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert [(p.date, p.qty, p.value) for p in lst.purchases] == [("2025-03-03", D(6), D(100)), ("2025-03-04", D(4), D(110))]


@pytest.mark.spec("S-STK-09", "LED-23")
@pytest.mark.legacy_xfail("B7")
def test_trades_with_empty_order_id_are_not_merged(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2012-03-05", 10, 100, order="")
    b.buy(a, "2023-03-06", 10, 200, order="")
    b.sell(a, "2026-04-01", 20, 300)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert [(p.date, p.qty, p.value) for p in lst.purchases] == [("2012-03-05", D(10), D(100)), ("2023-03-06", D(10), D(200))]


@pytest.mark.spec("S-STK-10", "LED-24", "KDVP-21")
def test_fractional_quantities_are_exact_and_never_negative_zero(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", "0.3", 100)
    b.sell(a, "2026-03-02", "0.1", 110)
    b.sell(a, "2026-04-01", "0.2", 120)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert [row.qty for row in lst.rows] == [D("0.3"), D("0.1"), D("0.2")]
    assert [row.stock for row in lst.rows] == [D("0.3"), D("0.2"), D(0)]
    assert b"-0.0" not in r.form_bytes("Doh-KDVP")


@pytest.mark.spec("S-STK-10", "KDVP-21")
def test_fractional_quantities_summing_through_float_noise(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", "0.1", 100)
    b.buy(a, "2025-03-04", "0.2", 100)
    b.sell(a, "2026-03-02", "0.3", 110)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.final_stock == D(0)
    assert b"-0.0" not in r.form_bytes("Doh-KDVP")


@pytest.mark.spec("S-STK-11", "KDVP-21")
@pytest.mark.legacy_xfail("B34")
def test_quantities_and_unit_values_keep_up_to_eight_decimals(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", "1.123456", "12.3456789")
    b.sell(a, "2026-03-02", "1.123456", "15")
    r = run(b.report())
    p = r.kdvp.long(a.isin).purchases[0]
    assert p.qty == D("1.123456")
    assert p.value == D("12.3456789")


@pytest.mark.spec("KDVP-21")
def test_number_format_has_no_sign_exponent_or_grouping(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 1500000, "1234.5")
    b.sell(a, "2026-03-02", 1500000, "1300")
    r = run(b.report())
    text = r.form_bytes("Doh-KDVP").decode()
    assert "E+" not in text and "e+" not in text and "," not in text.split("<Doh_KDVP")[1].split("</Doh_KDVP>")[0].replace(", ", "")
    assert r.kdvp.long(a.isin).purchases[0].qty == D(1500000)


@pytest.mark.spec("S-STK-12", "KDVP-20", "LED-20", "IN-41")
def test_usd_trades_converted_at_each_trade_date_rate_without_commission(run):
    b = Book()
    a = stock("AAA", currency="USD")
    b.buy(a, "2025-03-03", 10, 100, commission="-5")
    b.sell(a, "2026-02-02", 10, 150, commission="-5")
    rates = Rates().with_rate("2025-03-03", USD="1.25").with_rate("2026-02-02", USD="1.5")
    r = run(b.report(), rates=rates)
    lst = r.kdvp.long(a.isin)
    assert close(lst.purchases[0].value, D(80))
    assert close(lst.sales[0].value, D(100))


@pytest.mark.spec("S-STK-13", "LED-20")
def test_trade_date_decides_the_year_not_settlement(run):
    b = Book()
    prev = stock("PREV")
    b.buy(prev, "2025-06-02", 10, 100)
    b.sell(prev, "2025-12-31", 10, 110)   # settles in 2026
    cur = stock("CUR")
    b.buy(cur, "2026-06-01", 10, 100)
    b.sell(cur, "2026-12-31", 10, 110)    # settles in 2027
    r = run(b.report())
    assert r.kdvp.find(isin=prev.isin) == []
    assert r.kdvp.long(cur.isin).sales[0].date == "2026-12-31"


@pytest.mark.spec("S-STK-14", "KDVP-30", "KDVP-31")
@pytest.mark.legacy_xfail("B39")
def test_code_truncated_to_ten_and_name_to_hundred_characters(run):
    b = Book()
    a = stock("VERYLONGSYMBOL1", description="X" * 120)
    b.buy(a, "2025-03-03", 1, 10)
    b.sell(a, "2026-03-02", 1, 11)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.code == "VERYLONGSY"
    assert len(lst.name) <= 100 and len(lst.item["Name"]) <= 100
    assert_schema_valid(r)


@pytest.mark.spec("S-STK-15", "KDVP-30")
@pytest.mark.legacy_xfail("B18")
def test_empty_description_falls_back_to_symbol(run):
    b = Book()
    a = stock("AAA", description="")
    b.buy(a, "2025-03-03", 1, 10)
    b.sell(a, "2026-03-02", 1, 11)
    r = run(b.report())
    r.assert_ok()
    lst = r.kdvp.long(a.isin)
    assert lst.item["Name"] == "AAA"


@pytest.mark.spec("S-STK-16", "KDVP-31")
def test_instrument_without_isin(run):
    b = Book()
    a = stock("NOISIN", isin="")
    b.buy(a, "2025-03-03", 1, 10)
    b.sell(a, "2026-03-02", 1, 11)
    r = run(b.report())
    lst = r.kdvp.one(code="NOISIN")
    assert lst.isin is None
    assert_schema_valid(r)


@pytest.mark.spec("S-STK-17", "KDVP-34")
@pytest.mark.legacy_xfail("B35")
def test_list_names_are_unique(run):
    b = Book()
    a1 = stock("AAA", description="ACME HOLDINGS")
    a2 = stock("AAB", description="ACME HOLDINGS")
    for a in (a1, a2):
        b.buy(a, "2025-03-03", 1, 10)
        b.sell(a, "2026-03-02", 1, 11)
    r = run(b.report())
    names = [l.item["Name"] for l in r.kdvp.lists]
    assert len(names) == 2 and len(set(names)) == 2


@pytest.mark.spec("S-STK-18", "LED-10a", "LED-10b", "KDVP-32", "OQ-01")
@pytest.mark.parametrize("maker, expected", [
    pytest.param(lambda: stock("COM"), "false", id="common"),
    pytest.param(lambda: stock("REIT", sub="REIT"), "false", id="reit"),
    pytest.param(lambda: stock("ADR", sub="ADR"), "false", id="adr"),
    pytest.param(lambda: etf("ETF"), "true", id="etf", marks=pytest.mark.legacy_xfail("B27")),
    pytest.param(lambda: fund("FND"), "true", id="fund", marks=pytest.mark.legacy_xfail("B27")),
])
def test_is_fond_flag(run, maker, expected):
    b = Book()
    a = maker()
    b.buy(a, "2025-03-03", 1, 10)
    b.sell(a, "2026-03-02", 1, 11)
    r = run(b.report())
    assert r.kdvp.long(a.isin).is_fond == expected


@pytest.mark.spec("S-STK-19", "LED-04", "OQ-10")
def test_same_isin_on_two_exchanges_is_one_instrument_fifo_across_both(run):
    b = Book()
    x = stock("ZETF", currency="USD", country="IE", sub="ETF")
    y = stock("ZETE", currency="EUR", isin=x.isin, sub="ETF")
    b.buy(x, "2024-03-04", 10, 500)
    b.buy(y, "2025-03-03", 10, 520)
    b.sell(y, "2026-03-02", 10, 600)
    r = run(b.report(), options={"kdvp_rows": "matched"})
    lst = r.kdvp.long(x.isin)
    assert lst.purchases[0].date == "2024-03-04"
    assert lst.purchases[0].qty == D(10)
    assert len(r.kdvp.find(isin=x.isin)) == 1


@pytest.mark.spec("S-STK-20", "LED-27", "OQ-13")
@pytest.mark.legacy_xfail("B36")
def test_lots_held_fifteen_years_are_exempt_and_not_listed(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2010-03-01", 10, 50)
    b.buy(a, "2025-03-03", 10, 100)
    b.sell(a, "2026-06-01", 20, 120)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [("P", "2025-03-03", D(10), D(100)), ("S", "2026-06-01", D(10), D(120))]


@pytest.mark.spec("S-STK-20", "LED-27")
@pytest.mark.new_only("messages")
def test_exempt_lots_are_reported_in_messages(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2010-03-01", 10, 50)
    b.sell(a, "2026-06-01", 10, 120)
    r = run(b.report())
    assert r.has_message("LED-27", "AAA")
    assert r.kdvp is None or r.kdvp.find(isin=a.isin) == []


@pytest.mark.spec("S-STK-20", "LED-27")
def test_lot_one_day_short_of_fifteen_years_is_taxable(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2011-06-02", 10, 50)
    b.sell(a, "2026-06-01", 10, 120)
    r = run(b.report())
    assert r.kdvp.long(a.isin).sales[0].qty == D(10)


# ----------------------------------------------------------------------------- missing acquisitions


def sale_with_unknown_purchase(lots=True):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2023-03-06", 10, 100)
    b.sell(a, "2026-03-02", 10, 150, lots=lots)
    return b, a


@pytest.mark.spec("S-STK-21", "LED-26")
@pytest.mark.legacy_xfail("B21")
def test_missing_purchase_recovered_from_ibkr_lot_rows(run):
    b, a = sale_with_unknown_purchase()
    r = run(b.report(2026))
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [("P", "2023-03-06", D(10), D(100)), ("S", "2026-03-02", D(10), D(150))]


@pytest.mark.spec("S-STK-21", "LED-26")
@pytest.mark.new_only("messages")
def test_missing_purchase_recovered_from_lots_is_flagged(run):
    b, a = sale_with_unknown_purchase()
    r = run(b.report(2026))
    assert r.has_message("LED-26", "AAA")


@pytest.mark.spec("S-STK-22", "LED-26", "IN-22")
def test_missing_purchase_supplied_in_configuration(run):
    b, a = sale_with_unknown_purchase(lots=False)
    r = run(b.report(2026), lots=[{"isin": a.isin, "date": "2023-03-06", "quantity": "10", "unit_price": "90",
                                   "currency": "EUR", "method": "B"}])
    lst = r.kdvp.long(a.isin)
    assert lst.purchases[0].date == "2023-03-06"
    assert lst.purchases[0].value == D(90)
    assert r.exit_code == 0


@pytest.mark.spec("S-STK-22", "IN-22")
def test_configured_lot_in_foreign_currency_converted_at_its_date(run):
    b, a = sale_with_unknown_purchase(lots=False)
    r = run(b.report(2026), lots=[{"isin": a.isin, "date": "2023-03-06", "quantity": "10", "unit_price": "100",
                                   "currency": "USD", "method": "B"}],
            rates=Rates().with_rate("2023-03-06", USD="1.25"))
    assert close(r.kdvp.long(a.isin).purchases[0].value, D(80))


@pytest.mark.spec("S-STK-23", "LED-26", "CLI-30", "CLI-07")
@pytest.mark.legacy_xfail("B17")
def test_sale_without_any_acquisition_data_is_incomplete(run):
    b, a = sale_with_unknown_purchase(lots=False)
    ok = stock("OK")
    b.buy(ok, "2025-03-03", 1, 1)
    b.sell(ok, "2026-03-02", 1, 2)
    r = run(b.report(2026))
    r.assert_ok()
    assert r.exit_code == 1
    assert r.kdvp.find(isin=a.isin) == []
    assert r.kdvp.long(ok.isin)
    assert r.has_message("LED-26", "AAA", severity="NEPOPOLNO")


@pytest.mark.spec("S-STK-24", "LED-40")
@pytest.mark.new_only("messages")
def test_ibkr_lot_matching_differs_from_fifo_warns(run):
    b = Book()
    a = stock("AAA")
    first = b.buy(a, "2024-03-04", 10, 100)
    second = b.buy(a, "2025-03-03", 10, 200)
    sale = b.sell(a, "2026-03-02", 10, 300, lots=False)
    b.lot_row(sale, second, 10)  # IBKR matched LIFO
    r = run(b.report())
    assert r.has_message("LED-40", "AAA", severity="OPOZORILO")


@pytest.mark.spec("S-STK-24", "LED-22", "LED-40")
def test_fifo_is_used_even_when_ibkr_matched_differently(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2024-03-04", 10, 100)
    second = b.buy(a, "2025-03-03", 10, 200)
    sale = b.sell(a, "2026-03-02", 10, 300, lots=False)
    b.lot_row(sale, second, 10)
    r = run(b.report(), options={"kdvp_rows": "matched"})
    lst = r.kdvp.long(a.isin)
    assert [(p.date, p.qty) for p in lst.purchases] == [("2024-03-04", D(10))]


@pytest.mark.spec("S-STK-25", "LED-10k", "LED-12")
@pytest.mark.new_only("messages")
def test_unsupported_asset_class_is_manual(run):
    from dataclasses import replace
    b = Book()
    gold = replace(stock("XAUUSD", currency="USD"), category="CMDTY", sub="")
    b.buy(gold, "2025-03-03", 1, 2000)
    b.sell(gold, "2026-03-02", 1, 2500)
    r = run(b.report())
    assert r.kdvp is None
    assert r.has_message("LED-10", "XAUUSD", severity="NEPOPOLNO")
    assert r.exit_code == 1


@pytest.mark.spec("S-STK-26", "LED-10j")
@pytest.mark.legacy_xfail("B33")
def test_fx_conversions_are_ignored(run):
    from support.builders import fx
    b = Book()
    pair = fx("EUR.USD")
    b.buy(pair, "2026-03-02", 1000, "1.1", oc="")
    b.sell(pair, "2026-04-01", 1000, "1.2", oc="")
    r = run(b.report())
    r.assert_ok()
    assert r.forms_present() == set()


@pytest.mark.spec("S-STK-27", "KDVP-51")
@pytest.mark.legacy_xfail("B13")
def test_non_resident_flag_comes_from_configuration(run):
    from support.drivers import DEFAULT_TAXPAYER
    b, a = long_sale_book()
    r = run(b.report(), taxpayer=dict(DEFAULT_TAXPAYER, resident=False))
    assert r.kdvp.header["IsResident"] == "false"


@pytest.mark.spec("S-STK-28", "KDVP-51", "KDVP-52", "KDVP-53")
@pytest.mark.legacy_xfail("B38")
def test_several_lists_are_ordered_and_counted(run):
    b = Book()
    names = ["ZETA CORP", "ALPHA CORP", "MIKE CORP"]
    insts = [stock(n.split()[0][:4], description=n) for n in names]
    for a in insts:
        b.buy(a, "2025-03-03", 1, 10)
        b.sell(a, "2026-03-02", 1, 11)
    shorty = stock("SHRT", description="BETA SHORT")
    b.sell(shorty, "2026-03-02", 1, 10)
    b.buy(shorty, "2026-04-01", 1, 9)
    r = run(b.report())
    k = r.kdvp
    assert [l.item["Name"] for l in k.lists] == ["ALPHA CORP", "MIKE CORP", "ZETA CORP", "BETA SHORT"]
    assert [l.type for l in k.lists] == ["PLVP", "PLVP", "PLVP", "PLVPSHORT"]
    assert k.header["SecurityCount"] == "3"
    assert k.header["SecurityShortCount"] == "1"
    assert k.header["SecurityWithContractCount"] == "0"
    assert k.header["SecurityWithContractShortCount"] == "0"
    assert k.header["ShareCount"] == "0"
    assert_schema_valid(r)


@pytest.mark.spec("KDVP-33")
def test_list_flags_are_false(run):
    b, a = long_sale_book()
    item = run(b.report()).kdvp.long(a.isin).item
    for flag in ("HasForeignTax", "HasLossTransfer", "ForeignTransfer", "TaxDecreaseConformance"):
        assert item.get(flag) == "false", flag


# ----------------------------------------------------------------------------- short selling and flips


@pytest.mark.spec("S-SHT-01", "KDVP-10", "KDVP-12", "KDVP-17", "KDVP-19")
def test_short_sale_covered_in_same_year(run):
    b = Book()
    a = stock("SHT")
    b.sell(a, "2026-03-02", 5, 50)
    b.buy(a, "2026-04-01", 5, 40)
    r = run(b.report())
    lst = r.kdvp.short(a.isin)
    assert lst.summary() == [("S", "2026-03-02", D(5), D(50)), ("P", "2026-04-01", D(5), D(40))]
    assert [row.stock for row in lst.rows] == [D(-5), D(0)]
    assert lst.purchases[0].code == "A"
    assert r.kdvp.header["SecurityShortCount"] == "1"
    assert r.kdvp.header["SecurityCount"] == "0"
    assert_schema_valid(r)


@pytest.mark.spec("S-SHT-02", "KDVP-01")
def test_short_opened_last_year_covered_this_year(run):
    b = Book()
    a = stock("SHT")
    b.sell(a, "2025-11-03", 5, 50)
    b.buy(a, "2026-02-02", 5, 40)
    r = run(b.report())
    lst = r.kdvp.short(a.isin)
    assert lst.summary() == [("S", "2025-11-03", D(5), D(50)), ("P", "2026-02-02", D(5), D(40))]


@pytest.mark.spec("S-SHT-02", "KDVP-01")
def test_short_covered_last_year_not_reported(run):
    b = Book()
    a = stock("SHT")
    b.sell(a, "2025-03-03", 5, 50)
    b.buy(a, "2025-04-01", 5, 40)
    keep = stock("KEEP")
    b.buy(keep, "2025-03-03", 1, 1)
    b.sell(keep, "2026-03-02", 1, 2)
    r = run(b.report())
    assert r.kdvp.find(isin=a.isin) == []


@pytest.mark.spec("S-SHT-03", "KDVP-01")
@pytest.mark.legacy_xfail("B33")
def test_open_short_not_reported(run):
    b = Book()
    a = stock("SHT")
    b.sell(a, "2026-03-02", 5, 50)
    r = run(b.report())
    assert r.kdvp is None


@pytest.mark.spec("S-SHT-04", "LED-21")
@pytest.mark.legacy_xfail("B2")
def test_long_to_short_flip(run):
    b = Book()
    a = stock("FLP")
    b.buy(a, "2025-03-03", 100, 10)
    b.sell(a, "2026-01-12", 150, 12)
    b.buy(a, "2026-02-10", 50, 11)
    r = run(b.report())
    assert r.kdvp.long(a.isin).summary() == [("P", "2025-03-03", D(100), D(10)), ("S", "2026-01-12", D(100), D(12))]
    sh = r.kdvp.short(a.isin)
    assert sh.summary() == [("S", "2026-01-12", D(50), D(12)), ("P", "2026-02-10", D(50), D(11))]
    assert sh.final_stock == D(0)


@pytest.mark.spec("S-SHT-05", "LED-21")
@pytest.mark.legacy_xfail("B2")
def test_short_to_long_flip(run):
    b = Book()
    a = stock("FLP")
    b.sell(a, "2026-01-12", 50, 12)
    b.buy(a, "2026-02-10", 80, 11)
    b.sell(a, "2026-03-10", 30, 13)
    r = run(b.report())
    assert r.kdvp.short(a.isin).summary() == [("S", "2026-01-12", D(50), D(12)), ("P", "2026-02-10", D(50), D(11))]
    assert r.kdvp.long(a.isin).summary() == [("P", "2026-02-10", D(30), D(11)), ("S", "2026-03-10", D(30), D(13))]


@pytest.mark.spec("S-SHT-06", "LED-21")
@pytest.mark.legacy_xfail("B2")
def test_flip_reported_with_plain_close_indicator(run):
    b = Book()
    a = stock("FLP")
    b.buy(a, "2025-03-03", 100, 10)
    b.trade(a, "2026-01-12", -150, 12, oc="C")
    b.buy(a, "2026-02-10", 50, 11)
    r = run(b.report())
    assert r.kdvp.short(a.isin).summary() == [("S", "2026-01-12", D(50), D(12)), ("P", "2026-02-10", D(50), D(11))]


@pytest.mark.spec("S-SHT-07", "KDVP-19")
@pytest.mark.legacy_xfail("B32")
def test_partial_cover(run):
    b = Book()
    a = stock("SHT")
    b.sell(a, "2026-03-02", 10, 50)
    b.buy(a, "2026-04-01", 4, 40)
    r = run(b.report())
    lst = r.kdvp.short(a.isin)
    assert [row.stock for row in lst.rows] == [D(-10), D(-6)]


# ----------------------------------------------------------------------------- accounts and transfers


@pytest.mark.spec("S-ACC-01", "LED-70", "IN-06")
def test_position_migrated_between_ib_entities(run):
    uk, ce = Book("U3000001", "IB-UK"), Book("U5000001", "IB-CE")
    a = stock("AAA", currency="USD")
    uk.buy(a, "2020-06-01", 10, 100)
    uk.migrate_to(ce)
    ce.sell(a, "2026-03-02", 10, 150)
    r = run(yearly_reports(uk, ce, years=range(2020, 2027)))
    lst = r.kdvp.long(a.isin)
    assert [(row.kind, row.date, row.qty) for row in lst.rows] == [("P", "2020-06-01", D(10)), ("S", "2026-03-02", D(10))]


@pytest.mark.spec("S-ACC-02", "LED-22")
def test_fifo_runs_across_accounts(run):
    a1, a2 = Book("U5000001", "IB-CE"), Book("U9000001", "IB-IE")
    a = stock("AAA")
    a1.buy(a, "2024-03-04", 10, 100)
    a2.buy(a, "2025-03-03", 10, 200)
    a2.sell(a, "2026-03-02", 10, 300)
    r = run(yearly_reports(a1, a2, years=[2024, 2025, 2026]), options={"kdvp_rows": "matched"})
    assert [(p.date, p.qty, p.value) for p in r.kdvp.long(a.isin).purchases] == [("2024-03-04", D(10), D(100))]


@pytest.mark.spec("S-ACC-02", "LED-40")
@pytest.mark.new_only("messages")
def test_fifo_across_accounts_warns_about_ibkr_matching(run):
    a1, a2 = Book("U5000001", "IB-CE"), Book("U9000001", "IB-IE")
    a = stock("AAA")
    a1.buy(a, "2024-03-04", 10, 100)
    a2.buy(a, "2025-03-03", 10, 200)
    a2.sell(a, "2026-03-02", 10, 300)
    r = run(yearly_reports(a1, a2, years=[2024, 2025, 2026]))
    assert r.has_message("LED-40", "AAA")


@pytest.mark.spec("S-ACC-03", "LED-70")
def test_internal_transfer_between_own_accounts_is_not_a_disposal(run):
    a1, a2 = Book("U5000001", "IB-CE"), Book("U9000001", "IB-IE")
    a = stock("AAA")
    a1.buy(a, "2024-03-04", 10, 100)
    a1.internal_transfer(a2, a, "2025-06-02", 10)
    a2.sell(a, "2026-03-02", 10, 150)
    r = run(yearly_reports(a1, a2, years=[2024, 2025, 2026]))
    assert r.kdvp.long(a.isin).summary() == [("P", "2024-03-04", D(10), D(100)), ("S", "2026-03-02", D(10), D(150))]


@pytest.mark.spec("S-ACC-04", "LED-71", "IN-22")
def test_transfer_in_with_configured_acquisition(run):
    b = Book()
    a = stock("AAA")
    b.transfer_in(a, "2025-06-02", 10)
    b.sell(a, "2026-03-02", 10, 150, lots=False)
    r = run(b.report(), lots=[{"isin": a.isin, "date": "2019-05-06", "quantity": "10", "unit_price": "70",
                               "currency": "EUR", "method": "G", "gift_tax_eur": "12.5"}])
    p = r.kdvp.long(a.isin).purchases[0]
    assert (p.date, p.qty, p.value, p.code, p.gift_tax) == ("2019-05-06", D(10), D(70), "G", D("12.5"))


@pytest.mark.spec("S-ACC-05", "LED-71", "LED-26")
@pytest.mark.legacy_xfail("B17")
def test_transfer_in_without_data_is_incomplete(run):
    b = Book()
    a = stock("AAA")
    b.transfer_in(a, "2025-06-02", 10)
    b.sell(a, "2026-03-02", 10, 150, lots=False)
    r = run(b.report())
    r.assert_ok()
    assert r.exit_code == 1
    assert r.kdvp is None or r.kdvp.find(isin=a.isin) == []


@pytest.mark.spec("S-ACC-06", "LED-72")
@pytest.mark.legacy_xfail("B32")
def test_transfer_out_leaves_oldest_lots_with_the_taxpayer(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 30, 100)
    b.transfer_out(a, "2026-03-02", 10)
    b.sell(a, "2026-06-01", 20, 120)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [("P", "2025-03-03", D(30), D(100)), ("S", "2026-06-01", D(20), D(120))]
    assert lst.final_stock == D(10)


@pytest.mark.spec("S-ACC-06", "LED-72")
@pytest.mark.new_only("messages")
def test_transfer_out_warns(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 30, 100)
    b.transfer_out(a, "2026-03-02", 10)
    r = run(b.report())
    assert r.has_message("LED-72", "AAA")


@pytest.mark.spec("S-ACC-07", "LED-73", "KDVP-14")
def test_inherited_lot_entered_in_configuration(run):
    b = Book()
    a = stock("AAA")
    b.transfer_in(a, "2025-06-02", 5)
    b.sell(a, "2026-03-02", 5, 150, lots=False)
    r = run(b.report(), lots=[{"isin": a.isin, "date": "2024-11-20", "quantity": "5", "unit_price": "88",
                               "currency": "EUR", "method": "F"}])
    assert r.kdvp.long(a.isin).purchases[0].code == "F"


# ----------------------------------------------------------------------------- 30-day rule (reported only)


@pytest.mark.spec("S-WS-01", "KDVP-40")
@pytest.mark.new_only("wash-sale report")
def test_loss_sale_with_repurchase_within_thirty_days_is_reported(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-01-05", 25, 100)
    b.sell(a, "2026-03-02", 25, 80)
    b.buy(a, "2026-03-28", 20, 82)
    r = run(b.report())
    assert r.has_message("KDVP-40", "AAA", "20")
    assert all(row.f10 is None for row in r.kdvp.long(a.isin).sales)


@pytest.mark.spec("S-WS-02", "KDVP-40")
@pytest.mark.new_only("wash-sale report")
def test_whole_holding_sold_with_purchase_only_before_is_not_reported(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.buy(a, "2026-02-20", 10, 100)
    b.sell(a, "2026-03-02", 20, 80)
    r = run(b.report())
    assert not r.msgs("KDVP-40")


@pytest.mark.spec("S-WS-02", "KDVP-40")
@pytest.mark.new_only("wash-sale report")
def test_partial_sale_with_purchase_before_is_reported(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.buy(a, "2026-02-20", 10, 100)
    b.sell(a, "2026-03-02", 15, 80)
    r = run(b.report())
    assert r.has_message("KDVP-40", "AAA")


@pytest.mark.spec("S-WS-03", "KDVP-40", "KDVP-41")
@pytest.mark.new_only("wash-sale report")
def test_repurchase_in_january_of_next_year(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-03-02", 10, 100)
    b.sell(a, "2026-12-21", 10, 80)
    b.buy(a, "2027-01-05", 10, 81)
    with_next = run(yearly_reports(b, years=[2026, 2027]))
    assert with_next.has_message("KDVP-40", "AAA")
    without_next = run(b.report(2026))
    assert without_next.msgs("KDVP-41")


@pytest.mark.spec("S-WS-04", "KDVP-40")
@pytest.mark.new_only("wash-sale report")
def test_gain_sale_with_repurchase_is_not_reported(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-01-05", 10, 100)
    b.sell(a, "2026-03-02", 10, 120)
    b.buy(a, "2026-03-10", 10, 119)
    r = run(b.report())
    assert not r.msgs("KDVP-40")


@pytest.mark.spec("S-WS-01", "KDVP-40")
@pytest.mark.new_only("wash-sale report")
def test_repurchase_on_day_31_is_outside_the_window(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-01-05", 10, 100)
    b.sell(a, "2026-03-02", 10, 80)
    b.buy(a, "2026-04-02", 10, 81)  # 31 days later
    r = run(b.report())
    assert not r.msgs("KDVP-40")
