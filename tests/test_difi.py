"""D-IFI: derivatives (docs/spec/04-d-ifi.md, scenarios S-OPT, S-FUT, S-CFD, S-IFI)."""
from dataclasses import replace
from decimal import Decimal as D

import pytest

from support.builders import (Book, Rates, cfd, future, future_option, option, stock, structured, warrant,
                              yearly_reports)
from support.helpers import assert_schema_valid, close

pytestmark = pytest.mark.spec("04-d-ifi")

USD = D("1.25")


def usd(x):
    return D(x) / USD


def call(under=None, strike=50, expiry="2026-06-19", right="C"):
    under = under or stock("AAA", currency="USD")
    return option(under, expiry, strike, right)


# ----------------------------------------------------------------------------- options: trades


@pytest.mark.spec("S-OPT-01", "IFI-10", "IFI-11", "IFI-20", "IFI-22", "IFI-23", "IFI-24", "IFI-40")
def test_bought_option_sold_to_close(run):
    b = Book()
    c = call()
    b.buy(c, "2026-03-02", 1, 2)
    b.sell(c, "2026-04-01", 1, 3)
    r = run(b.report())
    r.assert_ok()
    lst = r.difi.one(type_id="PLIFI")
    assert (lst.type, lst.type_name) == ("03", "opcija in certifikat")
    assert lst.name == c.description
    p, s = lst.purchases[0], lst.sales[0]
    assert (p.date, p.qty, p.code, p.leverage) == ("2026-03-02", D(1), "A", "false")
    assert close(p.value, usd(200))
    assert (s.date, s.qty) == ("2026-04-01", D(1))
    assert close(s.value, usd(300))
    assert [row.stock for row in lst.rows] == [D(1), D(0)]
    assert r.difi.workflow == "O"
    assert (r.difi.header["PeriodStart"], r.difi.header["PeriodEnd"]) == ("2026-01-01", "2026-12-31")
    assert r.difi.header["Email"] and r.difi.header["TelephoneNumber"]
    assert_schema_valid(r)


@pytest.mark.spec("S-OPT-02", "IFI-10", "IFI-21", "IFI-24", "OQ-04")
def test_written_option_bought_back(run):
    b = Book()
    p = call(right="P", strike=37, expiry="2026-12-04")
    b.sell(p, "2026-10-29", 1, "1.5")
    b.buy(p, "2026-11-13", 1, "0.4")
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFIShort")
    assert lst.type == "03"
    sale, buy = lst.rows
    assert (sale.kind, sale.date, sale.qty, sale.leverage) == ("S", "2026-10-29", D(1), "false")
    assert close(sale.value, usd(150))
    assert (buy.kind, buy.date, buy.qty, buy.code) == ("P", "2026-11-13", D(1), "A")
    assert close(buy.value, usd(40))
    assert [row.stock for row in lst.rows] == [D(-1), D(0)]
    assert_schema_valid(r)


@pytest.mark.spec("S-OPT-02", "IFI-21")
@pytest.mark.legacy_xfail("B32")
def test_several_written_options_partly_closed(run):
    b = Book()
    p = call(right="P", strike=148, expiry="2026-12-18")
    b.sell(p, "2026-11-12", 3, 2)
    b.buy(p, "2026-11-20", 2, 1)
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFIShort")
    assert [row.stock for row in lst.rows] == [D(-3), D(-1)]


@pytest.mark.spec("S-OPT-03", "IFI-01")
def test_written_option_opened_last_year_closed_this_year(run):
    b = Book()
    p = call(right="P", expiry="2026-01-16")
    b.sell(p, "2025-11-25", 1, 2)
    b.buy(p, "2026-01-05", 1, 1)
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFIShort")
    assert [(row.kind, row.date) for row in lst.rows] == [("S", "2025-11-25"), ("P", "2026-01-05")]


@pytest.mark.spec("S-OPT-03", "IFI-01", "IFI-04")
@pytest.mark.legacy_xfail("B33")
def test_written_option_still_open_at_year_end_is_not_reported(run):
    b = Book()
    p = call(right="C", expiry="2027-01-15")
    b.sell(p, "2026-11-25", 1, 2)
    r = run(b.report())
    r.assert_ok()
    assert r.difi is None


# ----------------------------------------------------------------------------- options: life cycle


@pytest.mark.spec("S-OPT-04", "IFI-30", "LED-82", "OQ-02")
def test_bought_option_expires_worthless(run):
    b = Book()
    c = call()
    b.buy(c, "2026-03-02", 1, "1.85")
    b.expire(c, "2026-06-19")
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFI")
    assert [(row.kind, row.date) for row in lst.rows] == [("P", "2026-03-02"), ("S", "2026-06-19")]
    assert close(lst.rows[0].value, usd(185))
    assert lst.rows[1].value == D(0)
    assert lst.final_stock == D(0)


@pytest.mark.spec("S-OPT-05", "IFI-30", "LED-82", "OQ-02")
def test_written_option_expires_worthless(run):
    b = Book()
    p = call(right="P", strike=15, expiry="2026-12-18")
    b.sell(p, "2026-11-30", 2, "1.5")
    b.expire(p, "2026-12-18")
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFIShort")
    assert [(row.kind, row.date, row.qty, row.value) for row in lst.rows][1] == ("P", "2026-12-18", D(2), D(0))
    assert lst.rows[1].code == "A"
    assert lst.final_stock == D(0)


@pytest.mark.spec("S-OPT-06", "IFI-30")
def test_option_expiry_policy_ignore(run):
    b = Book()
    c = call()
    b.buy(c, "2026-03-02", 1, "1.85")
    b.expire(c, "2026-06-19")
    r = run(b.report(), options={"option_expiry": "ignore"})
    assert r.difi is None or r.difi.find(name=c.description) == []


@pytest.mark.spec("S-OPT-07", "IFI-31", "LED-83", "KDVP-16", "OQ-03", "OQ-17")
def test_bought_call_exercised_into_shares(run):
    b = Book()
    under = stock("AAA", currency="USD")
    c = call(under, strike=50)
    b.buy(c, "2026-03-02", 1, 2)
    b.exercise(c, "2026-06-19")
    b.sell(under, "2026-09-01", 100, 60)
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFI")
    assert [(row.kind, row.date, row.value) for row in lst.rows][1] == ("S", "2026-06-19", D(0))
    shares = r.kdvp.long(under.isin)
    assert shares.purchases[0].date == "2026-06-19"
    assert close(shares.purchases[0].value, usd(50))
    assert shares.purchases[0].code == "B"
    assert close(shares.sales[0].value, usd(60))


@pytest.mark.spec("S-OPT-08", "IFI-31", "LED-83", "OQ-03")
def test_written_put_assigned(run):
    b = Book()
    under = stock("ZPUT", currency="USD")
    p = option(under, "2026-12-18", 50, "P")
    b.sell(p, "2026-11-02", 1, 3)
    b.assign(p, "2026-12-18")
    b.sell(under, "2026-12-28", 100, 55)
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFIShort")
    assert [(row.kind, row.date, row.value) for row in lst.rows][1] == ("P", "2026-12-18", D(0))
    assert close(lst.rows[0].value, usd(300))
    shares = r.kdvp.long(under.isin)
    assert (shares.purchases[0].date, shares.purchases[0].qty) == ("2026-12-18", D(100))
    assert close(shares.purchases[0].value, usd(50))


@pytest.mark.spec("S-OPT-09", "IFI-31", "OQ-03")
def test_written_call_assigned_against_long_shares(run):
    b = Book()
    under = stock("ZCAL", currency="USD")
    c = option(under, "2026-12-18", 60, "C")
    b.buy(under, "2025-03-03", 100, 45)
    b.sell(c, "2026-11-25", 1, 2)
    b.assign(c, "2026-12-18")
    r = run(b.report())
    assert r.difi.one(type_id="PLIFIShort").rows[1].value == D(0)
    shares = r.kdvp.long(under.isin)
    assert (shares.sales[0].date, shares.sales[0].qty) == ("2026-12-18", D(100))
    assert close(shares.sales[0].value, usd(60))


@pytest.mark.spec("S-OPT-10", "IFI-31", "OQ-03")
def test_exercise_policy_ignore(run):
    b = Book()
    under = stock("AAA", currency="USD")
    c = call(under, strike=50)
    b.buy(c, "2026-03-02", 1, 2)
    b.exercise(c, "2026-06-19")
    b.sell(under, "2026-09-01", 100, 60)
    r = run(b.report(), options={"option_exercise": "ignore"})
    assert r.difi is None or r.difi.find(name=c.description) == []
    assert close(r.kdvp.long(under.isin).purchases[0].value, usd(50))


@pytest.mark.spec("S-OPT-10", "IFI-31", "OQ-03")
@pytest.mark.parametrize("right, premium, side, expected_cost", [("C", 2, "buy", 52), ("P", 3, "sell", 47)])
def test_exercise_policy_fold_premium(run, right, premium, side, expected_cost):
    b = Book()
    under = stock("AAA", currency="USD")
    o = option(under, "2026-06-19", 50, right)
    if side == "buy":
        b.buy(o, "2026-03-02", 1, premium)
        b.exercise(o, "2026-06-19")
    else:
        b.sell(o, "2026-03-02", 1, premium)
        b.assign(o, "2026-06-19")
    b.sell(under, "2026-09-01", 100, 60)
    r = run(b.report(), options={"option_exercise": "fold_premium"})
    assert r.difi is None or r.difi.find(name=o.description) == []
    assert close(r.kdvp.long(under.isin).purchases[0].value, usd(expected_cost))


@pytest.mark.spec("S-OPT-11", "IFI-32", "LED-84")
@pytest.mark.legacy_xfail("B23")
def test_cash_settled_index_option_uses_settlement_amount(run):
    b = Book()
    spx = stock("SPX", currency="USD", isin="")
    c = option(spx, "2026-06-19", 5000, "C")
    b.buy(c, "2026-03-02", 1, 10)
    b.exercise(c, "2026-06-19", cash_settlement="1500")
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFI")
    assert close(lst.sales[0].value, usd(1500))


@pytest.mark.spec("S-OPT-12", "IFI-32", "LED-84", "CLI-30")
@pytest.mark.legacy_xfail("B23")
def test_cash_settled_option_without_amount_is_manual(run):
    b = Book()
    spx = stock("SPX", currency="USD", isin="")
    c = option(spx, "2026-06-19", 5000, "C")
    b.buy(c, "2026-03-02", 1, 10)
    b.exercise(c, "2026-06-19", cash_settlement="1500")
    b.rows = [row for row in b.rows if row.section != "OptionEAE"]
    r = run(b.report())
    r.assert_ok()
    assert r.difi is None or r.difi.find(name=c.description) == []
    assert r.exit_code == 1


@pytest.mark.spec("S-OPT-13", "IFI-12")
def test_long_option_symbol_has_no_code_but_a_name(run):
    b = Book()
    c = call()
    b.buy(c, "2026-03-02", 1, 2)
    b.sell(c, "2026-04-01", 1, 3)
    lst = run(b.report()).difi.one(type_id="PLIFI")
    assert lst.code is None
    assert lst.name == "AAA 19JUN26 50 C"


@pytest.mark.spec("S-OPT-14", "LED-05")
def test_each_option_series_has_its_own_list(run):
    b = Book()
    under = stock("ZSER", currency="USD")
    p1 = option(under, "2026-12-18", 120, "P")
    p2 = option(under, "2027-06-18", 110, "P")
    for p in (p1, p2):
        b.sell(p, "2026-11-12", 1, 2)
        b.buy(p, "2026-11-20", 1, 1)
    r = run(b.report())
    assert {l.name for l in r.difi.lists} == {p1.description, p2.description}


@pytest.mark.spec("S-OPT-15", "IFI-10", "LED-21")
@pytest.mark.legacy_xfail("B2")
def test_option_position_flip(run):
    b = Book()
    c = call()
    b.buy(c, "2026-03-02", 1, 2)
    b.sell(c, "2026-04-01", 3, 3)
    b.buy(c, "2026-05-04", 2, 1)
    r = run(b.report())
    long_l = r.difi.one(type_id="PLIFI")
    short_l = r.difi.one(type_id="PLIFIShort")
    assert [(x.kind, x.qty) for x in long_l.rows] == [("P", D(1)), ("S", D(1))]
    assert [(x.kind, x.qty) for x in short_l.rows] == [("S", D(2)), ("P", D(2))]


@pytest.mark.spec("S-OPT-16", "LED-65", "OQ-16")
def test_option_adjusted_after_underlying_split(run):
    b = Book()
    under = stock("AAA", currency="USD")
    old = option(under, "2026-12-18", 100, "C")
    new = option(under, "2026-12-18", 50, "C")
    b.buy(old, "2026-03-02", 1, 10)
    b.split(old, "2026-06-01", 2, 1, new_inst=new)
    b.sell(new, "2026-09-01", 2, 6)
    r = run(b.report())
    assert len(r.difi.lists) == 1
    lst = r.difi.lists[0]
    assert [(x.kind, x.date, x.qty) for x in lst.rows] == [("P", "2026-03-02", D(2)), ("S", "2026-09-01", D(2))]
    assert close(lst.purchases[0].value, usd(500))


# ----------------------------------------------------------------------------- futures, CFDs, others


def es(code="H6", expiry="2026-03-20"):
    return future("ES", expiry, multiplier=50, code=code)


@pytest.mark.spec("S-FUT-01", "IFI-11", "IFI-23", "IFI-24", "OQ-04")
@pytest.mark.legacy_xfail("B45")
def test_long_future_uses_contract_value_and_leverage(run):
    b = Book()
    f = es()
    b.buy(f, "2026-01-05", 1, 4700)
    b.sell(f, "2026-02-02", 1, 4750)
    r = run(b.report())
    lst = r.difi.one(type_id="PLIFI")
    assert (lst.type, lst.type_name) == ("01", "terminska pogodba")
    assert close(lst.purchases[0].value, usd(235000))
    assert close(lst.sales[0].value, usd(237500))
    assert lst.purchases[0].leverage == "true"


@pytest.mark.spec("S-FUT-02", "IFI-21", "IFI-24")
@pytest.mark.legacy_xfail("B45")
def test_short_future_leverage_on_opening_sale(run):
    b = Book()
    f = es()
    b.sell(f, "2026-01-05", 1, 4700)
    b.buy(f, "2026-02-02", 1, 4600)
    lst = run(b.report()).difi.one(type_id="PLIFIShort")
    assert lst.type == "01"
    assert lst.sales[0].leverage == "true"
    assert [row.stock for row in lst.rows] == [D(-1), D(0)]


@pytest.mark.spec("S-FUT-01", "IFI-24")
def test_futures_leverage_can_be_switched_off(run):
    b = Book()
    f = es()
    b.buy(f, "2026-01-05", 1, 4700)
    b.sell(f, "2026-02-02", 1, 4750)
    r = run(b.report(), options={"futures_leverage": False})
    assert r.difi.one(type_id="PLIFI").purchases[0].leverage == "false"


@pytest.mark.spec("S-FUT-03", "LED-86")
def test_roll_closes_one_contract_and_opens_another(run):
    b = Book()
    mar, jun = es("H6", "2026-03-20"), es("M6", "2026-06-19")
    b.buy(mar, "2026-01-05", 1, 4700)
    b.sell(mar, "2026-03-13", 1, 4720, order="88")
    b.buy(jun, "2026-03-13", 1, 4740, order="88")
    r = run(b.report())
    assert [l.name for l in r.difi.lists] == [mar.description]


@pytest.mark.spec("S-FUT-04", "IFI-11")
@pytest.mark.parametrize("side", ["long", pytest.param("short", marks=pytest.mark.legacy_xfail("B14"))])
def test_futures_option_is_type_03_on_both_lists(run, side):
    b = Book()
    fop = future_option(es(), "2026-03-20", 4800, "C")
    if side == "long":
        b.buy(fop, "2026-01-05", 1, 20)
        b.sell(fop, "2026-02-02", 1, 25)
    else:
        b.sell(fop, "2026-01-05", 1, 20)
        b.buy(fop, "2026-02-02", 1, 15)
    lst = run(b.report()).difi.lists[0]
    assert (lst.type, lst.type_name) == ("03", "opcija in certifikat")


@pytest.mark.spec("S-CFD-01", "IFI-11", "IFI-24")
@pytest.mark.legacy_xfail("B45")
def test_cfd_is_type_02_with_leverage(run):
    b = Book()
    c = cfd(stock("TSLA", currency="USD"))
    b.buy(c, "2026-01-05", 10, 250)
    b.sell(c, "2026-02-02", 10, 260)
    lst = run(b.report()).difi.one(type_id="PLIFI")
    assert (lst.type, lst.type_name) == ("02", "finančne pogodbe na razliko")
    assert close(lst.purchases[0].value, usd(250))
    assert lst.purchases[0].leverage == "true"


@pytest.mark.spec("S-CFD-02", "LED-87", "OBR-40")
@pytest.mark.legacy_xfail("B46")
def test_cfd_dividend_adjustment_is_interest(run):
    b = Book()
    c = cfd(stock("TSLA", currency="USD"))
    b.buy(c, "2026-01-05", 10, 250)
    b.cfd_dividend(c, "2026-01-20", 5)
    b.interest_paid("2026-02-03", 3)
    r = run(b.report())
    assert r.div is None or r.div.rows == []
    row = r.obr.one(Type="8")
    assert close(row["Value_d"], usd(5), tol="0.005")


@pytest.mark.spec("S-IFI-01", "LED-10h", "OQ-05")
def test_company_warrant_is_type_04(run):
    b = Book()
    w = warrant("SPCW", currency="USD")
    b.buy(w, "2026-01-05", 100, 1)
    b.sell(w, "2026-02-02", 100, 2)
    lst = run(b.report()).difi.lists[0]
    assert (lst.type, lst.type_name) == ("04", "drugo")


@pytest.mark.spec("S-IFI-01", "LED-10g")
@pytest.mark.legacy_xfail("B47")
def test_structured_product_is_type_03(run):
    b = Book()
    t = structured("TURBO1")
    b.buy(t, "2026-01-05", 100, 1)
    b.sell(t, "2026-02-02", 100, 2)
    lst = run(b.report()).difi.lists[0]
    assert lst.type == "03"


@pytest.mark.spec("S-IFI-01", "LED-10c", "OQ-06", "IN-21")
def test_etn_configured_as_derivative(run):
    b = Book()
    etn = stock("ETNX", currency="USD", sub="ETF")
    b.buy(etn, "2026-01-05", 10, 20)
    b.sell(etn, "2026-02-02", 10, 22)
    r = run(b.report(), instruments=[{"isin": etn.isin, "treat_as": "etn_etc"}])
    assert r.kdvp is None or r.kdvp.find(isin=etn.isin) == []
    assert r.difi.lists[0].type == "04"


@pytest.mark.spec("S-IFI-02", "IFI-03")
@pytest.mark.legacy_xfail("B48")
def test_derivative_acquired_before_july_2008_is_outside_the_law(run):
    b = Book()
    w = warrant("OLDW", currency="EUR")
    b.buy(w, "2008-07-14", 10, 1)
    b.sell(w, "2026-02-02", 10, 2)
    r = run(b.report())
    assert r.difi is None or r.difi.find(name=w.description) == []


@pytest.mark.spec("S-IFI-04", "IFI-41", "IFI-42")
@pytest.mark.legacy_xfail("B38")
def test_several_lists_ordered_and_schema_valid(run):
    b = Book()
    under = stock("ZZZ", currency="USD")
    zc = option(under, "2026-06-19", 10, "C")
    ac = option(stock("AAA", currency="USD"), "2026-06-19", 10, "C")
    sp = option(stock("MMX", currency="USD"), "2026-06-19", 10, "P")
    for o in (zc, ac):
        b.buy(o, "2026-01-05", 1, 1)
        b.sell(o, "2026-02-02", 1, 2)
    b.sell(sp, "2026-01-05", 1, 1)
    b.buy(sp, "2026-02-02", 1, 0.5)
    r = run(b.report())
    assert [(l.type_id, l.name) for l in r.difi.lists] == [
        ("PLIFI", ac.description), ("PLIFI", zc.description), ("PLIFIShort", sp.description)]
    assert_schema_valid(r)


@pytest.mark.spec("IFI-22")
def test_purchase_code_is_a_on_both_lists(run):
    b = Book()
    c = call()
    p = call(right="P")
    b.buy(c, "2026-01-05", 1, 1)
    b.sell(c, "2026-02-02", 1, 2)
    b.sell(p, "2026-01-05", 1, 1)
    b.buy(p, "2026-02-02", 1, "0.5")
    r = run(b.report())
    assert {row.code for l in r.difi.lists for row in l.purchases} == {"A"}


@pytest.mark.spec("IFI-02")
def test_loss_only_derivatives_still_reported(run):
    b = Book()
    c = call()
    b.buy(c, "2026-01-05", 1, 5)
    b.sell(c, "2026-02-02", 1, 1)
    r = run(b.report())
    assert len(r.difi.lists) == 1


@pytest.mark.spec("S-OPT-01", "IFI-23")
def test_option_values_converted_at_each_leg_date(run):
    b = Book()
    c = call()
    b.buy(c, "2026-03-02", 1, 2)
    b.sell(c, "2026-04-01", 1, 3)
    rates = Rates().with_rate("2026-03-02", USD="1.25").with_rate("2026-04-01", USD="1.5")
    lst = run(b.report(), rates=rates).difi.lists[0]
    assert close(lst.purchases[0].value, D(160))
    assert close(lst.sales[0].value, D(200))
