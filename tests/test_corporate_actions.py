"""Corporate actions (docs/spec/02-ledger.md section 5, scenarios S-CA)."""
from dataclasses import replace
from decimal import Decimal as D

import pytest

from support.builders import Book, Rates, stock, yearly_reports
from support.helpers import close

pytestmark = pytest.mark.spec("02-ledger")


@pytest.mark.spec("S-CA-01", "LED-50")
def test_forward_split_restates_earlier_purchase(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.split(a, "2025-06-02", 2, 1)
    b.sell(a, "2026-03-02", 20, 60)
    r = run(b.report())
    assert r.kdvp.long(a.isin).summary() == [("P", "2025-03-03", D(20), D(50)), ("S", "2026-03-02", D(20), D(60))]


@pytest.mark.spec("S-CA-01", "LED-50")
def test_split_in_the_tax_year_between_purchase_and_sale(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2026-02-02", 10, 100)
    b.split(a, "2026-06-01", 4, 1)
    b.sell(a, "2026-09-01", 40, 30)
    r = run(b.report())
    assert r.kdvp.long(a.isin).summary() == [("P", "2026-02-02", D(40), D(25)), ("S", "2026-09-01", D(40), D(30))]


@pytest.mark.spec("S-CA-02", "LED-50")
@pytest.mark.legacy_xfail("B1")
def test_split_seen_in_two_accounts_is_applied_once(run):
    a1, a2 = Book("U5000001", "IB-CE"), Book("U9000001", "IB-IE")
    a = stock("AAA")
    a1.buy(a, "2025-03-03", 10, 100)
    a2.buy(a, "2025-04-01", 4, 100)
    a1.split(a, "2025-06-02", 2, 1)
    a2.split(a, "2025-06-02", 2, 1)
    a1.sell(a, "2026-03-02", 20, 60)
    r = run(yearly_reports(a1, a2, years=[2025, 2026]))
    lst = r.kdvp.long(a.isin)
    assert (lst.purchases[0].qty, lst.purchases[0].value) == (D(20), D(50))
    assert (lst.purchases[1].qty, lst.purchases[1].value) == (D(8), D(50))


@pytest.mark.spec("S-CA-02", "IN-03", "LED-50")
@pytest.mark.legacy_xfail("B1", "B31")
def test_split_in_overlapping_reports_is_applied_once(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    b.split(a, "2025-06-02", 2, 1)
    b.sell(a, "2026-03-02", 20, 60)
    full = b.report()
    r = run([full, b.report(2025)])
    assert r.kdvp.long(a.isin).summary() == [("P", "2025-03-03", D(20), D(50)), ("S", "2026-03-02", D(20), D(60))]


@pytest.mark.spec("S-CA-03", "LED-50", "LED-02")
@pytest.mark.legacy_xfail("B40")
def test_reverse_split_with_new_isin(run):
    b = Book()
    old = stock("RSX", description="RSX INC")
    new = replace(stock("RSX", description="RSX INC"))
    b.buy(old, "2025-03-03", 100, 5)
    b.split(old, "2025-09-01", 1, 10, new_inst=new)
    b.sell(new, "2026-03-02", 10, 60)
    r = run(b.report())
    assert len(r.kdvp.lists) == 1
    lst = r.kdvp.long(new.isin)
    assert lst.summary() == [("P", "2025-03-03", D(10), D(50)), ("S", "2026-03-02", D(10), D(60))]
    assert lst.code == "RSX"


@pytest.mark.spec("S-CA-04", "LED-50")
@pytest.mark.legacy_xfail("B40")
def test_odd_split_ratio_matches_ibkr_booked_quantity(run):
    b = Book()
    old = stock("ZREV", currency="EUR")
    new = stock("ZREV")
    b.buy(old, "2022-02-01", "41.275", 50)
    b.split(old, "2022-05-16", 100000, 103170, new_inst=new)
    qty = b.position(new)
    assert qty == D("40.0068")
    b.sell(new, "2026-03-02", qty, 70)
    r = run(b.report())
    lst = r.kdvp.long(new.isin)
    assert lst.purchases[0].qty == D("40.0068")
    assert close(lst.purchases[0].value, D("51.585"), tol="0.001")
    assert lst.final_stock == D(0)
    assert r.kdvp.find(type="PLVPSHORT") == []


@pytest.mark.spec("S-CA-05", "LED-51", "LED-25")
def test_split_with_cash_in_lieu_of_fraction(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 5, 30)
    b.split(a, "2026-03-02", 3, 2)
    b.trade(a, "2026-03-03", "-0.5", 21, ttype="FracShare", order="")
    b.sell(a, "2026-06-01", 7, 22)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.summary() == [("P", "2025-03-03", D("7.5"), D(20)), ("S", "2026-03-03", D("0.5"), D(21)),
                             ("S", "2026-06-01", D(7), D(22))]


@pytest.mark.spec("S-CA-06", "LED-50")
def test_only_lots_before_the_split_are_restated(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-06-02", 10, 100, time="100000")
    b.split(a, "2025-06-02", 2, 1)            # effective 20:25 the same day
    b.buy(a, "2025-06-03", 5, 52)
    b.sell(a, "2026-03-02", 25, 60)
    r = run(b.report())
    assert [(p.date, p.qty, p.value) for p in r.kdvp.long(a.isin).purchases] == [
        ("2025-06-02", D(20), D(50)), ("2025-06-03", D(5), D(52))]


@pytest.mark.spec("S-CA-07", "LED-50")
@pytest.mark.legacy_xfail("B10")
def test_company_name_with_parentheses_in_split_description(run):
    b = Book()
    a = stock("AAA", description="AAA (HOLDINGS), INC.")
    b.buy(a, "2025-03-03", 10, 100)
    b.split(a, "2025-06-02", 2, 1)
    b.sell(a, "2026-03-02", 20, 60)
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp.long(a.isin).purchases[0].qty == D(20)


@pytest.mark.spec("S-CA-08", "LED-50", "IN-07")
@pytest.mark.legacy_xfail("B9")
def test_split_row_with_date_only_timestamp(run):
    b = Book()
    a = stock("AAA")
    b.buy(a, "2025-03-03", 10, 100)
    pos = b.position(a)
    b._ca(a, "2025-06-02", "FS", f"{b._src(a)} SPLIT 2 FOR 1 {b._tail(a)}", pos, action="1", time="")
    b.lots[a.conid][0].qty *= 2
    b.lots[a.conid][0].unit_cost /= 2
    b.sell(a, "2026-03-02", 20, 60)
    r = run(b.report())
    assert (r.kdvp.long(a.isin).purchases[0].qty, r.kdvp.long(a.isin).purchases[0].value) == (D(20), D(50))


@pytest.mark.spec("S-CA-09", "LED-67")
@pytest.mark.legacy_xfail("B10")
def test_unparseable_action_does_not_stop_later_splits(run):
    b = Book()
    junk = stock("JNK")
    a = stock("AAA")
    b.buy(junk, "2025-03-03", 1, 1)
    b.buy(a, "2025-03-03", 10, 100)
    b._ca(junk, "2025-06-01", "FS", f"{b._src(junk)} SPLIT ONE FOR TWO {b._tail(junk)}", 0, action="2")
    b.split(a, "2025-06-02", 2, 1)
    b.sell(a, "2026-03-02", 20, 60)
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp.long(a.isin).purchases[0].qty == D(20)


@pytest.mark.spec("S-CA-09", "LED-67")
@pytest.mark.new_only("messages")
def test_unparseable_action_is_reported(run):
    b = Book()
    junk = stock("JNK")
    b.buy(junk, "2025-03-03", 1, 1)
    b._ca(junk, "2025-06-01", "FS", f"{b._src(junk)} SPLIT ONE FOR TWO {b._tail(junk)}", 0, action="2")
    b.sell(junk, "2026-03-02", 1, 2)
    r = run(b.report())
    assert r.has_message("LED-67", "JNK")


@pytest.mark.spec("S-CA-10", "LED-50")
def test_split_while_short(run):
    b = Book()
    a = stock("AAA")
    b.sell(a, "2026-02-02", 10, 100)
    b.split(a, "2026-03-02", 2, 1)
    b.buy(a, "2026-04-01", 20, 45)
    r = run(b.report())
    assert r.kdvp.short(a.isin).summary() == [("S", "2026-02-02", D(20), D(50)), ("P", "2026-04-01", D(20), D(45))]


@pytest.mark.spec("S-CA-11", "LED-52", "LED-02", "LED-03")
@pytest.mark.legacy_xfail("B20")
def test_isin_change_chain(run):
    b = Book()
    a = stock("CHN", description="CHAIN A")
    bb = replace(a, conid="991001", isin="US000000B001", description="CHAIN B")
    c = replace(a, conid="991002", isin="US000000C001", description="CHAIN C")
    b.buy(a, "2024-03-04", 10, 100)
    b.isin_change(a, bb, "2025-01-15")
    b.isin_change(bb, c, "2025-09-15")
    b.sell(c, "2026-03-02", 10, 120)
    r = run(b.report())
    assert len(r.kdvp.lists) == 1
    lst = r.kdvp.long(c.isin)
    assert lst.summary() == [("P", "2024-03-04", D(10), D(100)), ("S", "2026-03-02", D(10), D(120))]
    assert lst.item["Name"] == "CHAIN C"


@pytest.mark.spec("S-CA-11", "LED-03")
def test_isin_change_with_temporary_symbol_keeps_ticker(run):
    b = Book()
    oke = stock("ZKEO", description="ZKEO INC")
    temp = stock("1234567D", description="ZKEO INC")
    b.buy(oke, "2025-03-03", 10, 100)
    b.isin_change(oke, temp, "2026-08-17")
    b.sell(replace(temp, symbol="ZKEO"), "2026-10-01", 10, 90)
    r = run(b.report())
    lst = r.kdvp.long(temp.isin)
    assert lst.code == "ZKEO"
    assert lst.purchases[0].date == "2025-03-03"


@pytest.mark.spec("S-CA-11", "LED-03")
def test_isin_change_without_later_trade_keeps_old_symbol(run):
    b = Book()
    oke = stock("ZKEO", description="ZKEO INC")
    temp = stock("1234567D", description="ZKEO INC")
    b.buy(oke, "2025-03-03", 10, 100)
    b.sell(oke, "2026-03-02", 5, 90)
    b.isin_change(oke, temp, "2026-08-17")
    r = run(b.report())
    assert r.kdvp.lists[0].code == "ZKEO"


@pytest.mark.spec("S-CA-12", "LED-01", "LED-03")
@pytest.mark.legacy_xfail("B40")
def test_rename_with_stable_conid_uses_latest_symbol_and_name(run):
    b = Book()
    fb = stock("ZOLD", description="OLDNAME INC-CLASS A")
    meta = replace(fb, symbol="ZNEW", description="NEWNAME INC-CLASS A")
    b.buy(fb, "2021-03-01", 10, 250)
    b.sell(meta, "2026-03-02", 10, 600)
    r = run(b.report())
    lst = r.kdvp.long(fb.isin)
    assert lst.code == "ZNEW"
    assert lst.item["Name"] == "NEWNAME INC-CLASS A"


@pytest.mark.spec("S-CA-13", "LED-53")
def test_tender_round_trip_changes_nothing(run):
    b = Book()
    a = stock("ZTND")
    b.buy(a, "2025-03-03", 18, 70)
    b.tender_round_trip(a, "2025-09-01", "2025-09-15")
    b.sell(a, "2026-03-02", 18, 75)
    r = run(b.report())
    assert len(r.kdvp.lists) == 1
    assert r.kdvp.long(a.isin).summary() == [("P", "2025-03-03", D(18), D(70)), ("S", "2026-03-02", D(18), D(75))]


@pytest.mark.spec("S-CA-14", "LED-54", "OQ-09a", "KDVP-16")
@pytest.mark.legacy_xfail("B21")
def test_spin_off_shares_cost_zero_dated_at_spin_off(run):
    b = Book()
    mrk = stock("ZPAR", currency="USD")
    ogn = stock("ZSPN", currency="USD", description="SPUNOFF CO")
    b.buy(mrk, "2021-02-10", 30, 80)
    b.spinoff(mrk, ogn, "2022-04-04", 1, 10)
    b.sell(ogn, "2026-03-02", 3, 35)
    r = run(b.report())
    lst = r.kdvp.long(ogn.isin)
    assert lst.summary() == [("P", "2022-04-04", D(3), D(0)), ("S", "2026-03-02", D(3), D(28))]
    assert lst.purchases[0].code == "H"


@pytest.mark.spec("S-CA-15", "LED-54")
@pytest.mark.legacy_xfail("B21")
def test_spin_off_booked_in_two_rows(run):
    b = Book()
    wpc = stock("ZPRT")
    nlop = stock("ZSPO")
    b.buy(wpc, "2022-08-01", 90, 80)
    b.spinoff(wpc, nlop, "2024-05-02", 1, 15, legs=2)
    b.sell(nlop, "2026-03-02", D(6), 20)
    r = run(b.report())
    lst = r.kdvp.long(nlop.isin)
    assert sum((p.qty for p in lst.purchases), D(0)) == D(6)
    assert {p.date for p in lst.purchases} == {"2024-05-02"}


@pytest.mark.spec("S-CA-14", "LED-54")
def test_spin_off_does_not_change_parent_lots(run):
    b = Book()
    mrk = stock("ZPAR")
    ogn = stock("ZSPN")
    b.buy(mrk, "2021-02-10", 30, 80)
    b.spinoff(mrk, ogn, "2022-04-04", 1, 10)
    b.sell(mrk, "2026-03-02", 30, 90)
    r = run(b.report())
    assert r.kdvp.long(mrk.isin).summary() == [("P", "2021-02-10", D(30), D(80)), ("S", "2026-03-02", D(30), D(90))]


@pytest.mark.spec("S-CA-16", "LED-55", "DIV-05", "OQ-09b")
@pytest.mark.legacy_xfail("B41")
def test_stock_dividend_is_not_a_dividend(run):
    b = Book()
    slg = stock("ZSTK", currency="USD", sub="REIT")
    b.buy(slg, "2025-03-03", 100, 50)
    b.stock_dividend(slg, "2026-01-15", 2000, 100000, value="120.00", tax="18.00")
    r = run(b.report())
    r.assert_ok()
    assert r.div is None or r.div.where(Date="2026-01-15") == []
    assert r.has_message("LED-55", "120.00 USD", "18.00 USD")
    assert not r.msgs("DIV-13")


@pytest.mark.spec("S-CA-16", "LED-55", "KDVP-16", "OQ-09b")
@pytest.mark.legacy_xfail("B21")
def test_stock_dividend_shares_have_zero_cost(run):
    b = Book()
    slg = stock("ZSTK", currency="USD", sub="REIT")
    b.buy(slg, "2025-03-03", 100, 50)
    b.stock_dividend(slg, "2026-01-15", 2000, 100000, value="120.00")
    b.sell(slg, "2027-03-01", D(102), 70)
    r = run(b.report(), year=2027)
    lst = r.kdvp.long(slg.isin)
    p = [x for x in lst.purchases if x.date == "2026-01-15"]
    assert len(p) == 1 and p[0].qty == D(2) and p[0].code == "D" and p[0].value == 0


@pytest.mark.spec("S-CA-16a", "LED-55", "DIV-05", "OQ-09b")
@pytest.mark.legacy_xfail("B41")
def test_stock_dividend_with_cash_part_splits_the_tax(run):
    b = Book()
    slg = stock("ZSTK", currency="USD", sub="REIT")
    b.buy(slg, "2025-03-03", 100, 50)
    act = b.dividend(slg, "2026-01-15", "24.00", tax="12.00")
    b.stock_dividend(slg, "2026-01-15", 1500, 100000, value="72.00", action=act)
    r = run(b.report())
    r.assert_ok()
    row = r.div.one(Date="2026-01-15")
    assert close(row["Value_d"], D("24.00") / D("1.25"), tol="0.005")
    assert close(row["ForeignTax_d"], D("3.00") / D("1.25"), tol="0.005")  # 24 / (24 + 72) of 12.00
    assert r.has_message("LED-55", "72.00 USD", "9.00 USD")


@pytest.mark.spec("S-CA-16b", "LED-55", "DIV-05", "OQ-09b")
def test_stock_dividend_option_dividend_reports_market_value(run):
    b = Book()
    slg = stock("ZSTK", currency="USD", sub="REIT")
    b.buy(slg, "2025-03-03", 100, 50)
    b.stock_dividend(slg, "2026-01-15", 2000, 100000, value="120.00", tax="18.00")
    b.sell(slg, "2027-03-01", D(102), 70)
    r = run(b.report(), options={"stock_dividend": "dividend"})
    row = r.div.one(Date="2026-01-15")
    assert close(row["Value_d"], D("120.00") / D("1.25"), tol="0.005")
    assert close(row["ForeignTax_d"], D("18.00") / D("1.25"), tol="0.005")
    r = run(b.report(), year=2027, options={"stock_dividend": "dividend"})
    p = [x for x in r.kdvp.long(slg.isin).purchases if x.date == "2026-01-15"]
    assert len(p) == 1 and p[0].code == "H"
    assert close(p[0].value, D("120.00") / D(2) / D("1.25"), tol="0.0001")


@pytest.mark.spec("S-CA-17", "LED-56")
@pytest.mark.legacy_xfail("B42")
def test_cash_merger_is_a_sale(run):
    b = Book()
    a = stock("ATVI", currency="USD")
    b.buy(a, "2025-03-03", 10, 80)
    b.cash_merger(a, "2026-10-13", 95)
    r = run(b.report())
    lst = r.kdvp.long(a.isin)
    assert lst.sales[0].date == "2026-10-13"
    assert lst.sales[0].qty == D(10)
    assert close(lst.sales[0].value, D(76))


@pytest.mark.spec("S-CA-18", "LED-57")
@pytest.mark.legacy_xfail("B42")
def test_stock_merger_disposes_old_and_acquires_new(run):
    b = Book()
    old = stock("NTRP")
    new = stock("PTPI")
    b.buy(old, "2025-03-03", 110, 10)
    b.stock_merger(old, new, "2026-05-01", 1, 5, new_price=40)
    b.sell(new, "2026-09-01", 22, 45)
    r = run(b.report())
    assert r.kdvp.long(old.isin).summary() == [("P", "2025-03-03", D(110), D(10)), ("S", "2026-05-01", D(110), D(8))]
    nl = r.kdvp.long(new.isin)
    assert nl.summary() == [("P", "2026-05-01", D(22), D(40)), ("S", "2026-09-01", D(22), D(45))]
    assert nl.purchases[0].code == "E"


@pytest.mark.spec("S-CA-19", "LED-58")
@pytest.mark.legacy_xfail("B42")
def test_cash_and_stock_merger(run):
    b = Book()
    old = stock("SRNG")
    new = stock("DNA")
    b.buy(old, "2025-03-03", 111, 10)
    b.cash_and_stock_merger(old, new, "2026-05-01", 1, 1, cash="1.23", new_price=9)
    r = run(b.report())
    s = r.kdvp.long(old.isin).sales[0]
    assert (s.date, s.qty) == ("2026-05-01", D(111))
    assert close(s.value, D("10.23"))


@pytest.mark.spec("S-CA-20", "LED-59")
@pytest.mark.legacy_xfail("B21")
def test_rights_received_and_sold(run):
    b = Book()
    parent = stock("TDG")
    rights = replace(stock("TDGR", description="TDG - RIGHTS"), sub="RIGHT")
    b.buy(parent, "2025-03-03", 100, 1)
    b.rights_issue(parent, rights, "2026-03-02", 1, 2)
    b.sell(rights, "2026-03-10", 50, "0.3")
    r = run(b.report())
    lst = r.kdvp.long(rights.isin)
    assert lst.summary() == [("P", "2026-03-02", D(50), D(0)), ("S", "2026-03-10", D(50), D("0.3"))]
    assert lst.purchases[0].code == "H"


@pytest.mark.spec("S-CA-21", "LED-60", "OQ-09c")
@pytest.mark.legacy_xfail("B21")
def test_rights_exercised_into_shares(run):
    b = Book()
    parent = stock("TDG")
    rights = replace(stock("TDGR", description="TDG - RIGHTS"), sub="RIGHT")
    b.buy(parent, "2025-03-03", 100, 1)
    b.rights_issue(parent, rights, "2026-03-02", 1, 2)
    b.subscribe_rights(rights, parent, "2026-03-20", 2)
    b.sell(parent, "2026-06-01", 150, 3)
    r = run(b.report())
    lst = r.kdvp.long(parent.isin)
    assert [(p.date, p.qty, p.value, p.code) for p in lst.purchases] == [
        ("2025-03-03", D(100), D(1), "B"), ("2026-03-20", D(50), D(2), "C")]
    assert r.kdvp.find(isin=rights.isin) == []


@pytest.mark.spec("S-CA-22", "LED-61")
def test_rights_lapsed_are_not_reported(run):
    b = Book()
    parent = stock("TDG")
    rights = replace(stock("TDGR", description="TDG - RIGHTS"), sub="RIGHT")
    b.buy(parent, "2025-03-03", 100, 1)
    b.rights_issue(parent, rights, "2026-03-02", 1, 2)
    b.delist(rights, "2026-04-01")
    r = run(b.report())
    r.assert_ok()
    assert r.kdvp is None or r.kdvp.find(isin=rights.isin) == []
    assert not [m for m in r.messages if m.severity == "NEPOPOLNO"]


@pytest.mark.spec("S-CA-23", "LED-62", "OQ-09d")
@pytest.mark.new_only("messages")
def test_delisted_worthless_is_manual(run):
    b = Book()
    a = stock("DEAD")
    b.buy(a, "2025-03-03", 100, 1)
    b.delist(a, "2026-04-01")
    r = run(b.report())
    assert r.kdvp is None or r.kdvp.find(isin=a.isin) == []
    assert r.has_message("LED-62", "DEAD", severity="NEPOPOLNO")
    assert r.exit_code == 1


@pytest.mark.spec("S-CA-24", "LED-63", "DIV-03", "OQ-09e")
@pytest.mark.legacy_xfail("B44")
def test_return_of_capital_is_not_a_dividend(run):
    b = Book()
    a = stock("ROC", currency="USD")
    b.buy(a, "2025-03-03", 100, 10)
    b.return_of_capital(a, "2026-03-02", 10)
    ok = stock("OK", currency="USD")
    b.dividend(ok, "2026-03-02", 5, tax="0.75")
    r = run(b.report())
    names = [row["PayerName"] for row in r.div.rows]
    assert len(r.div.rows) == 1 and "ROC" not in " ".join(names)


@pytest.mark.spec("S-CA-24", "LED-63")
@pytest.mark.new_only("messages")
def test_return_of_capital_is_listed_as_manual(run):
    b = Book()
    a = stock("ROC", currency="USD")
    b.buy(a, "2025-03-03", 100, 10)
    b.return_of_capital(a, "2026-03-02", 10)
    r = run(b.report())
    assert r.has_message("LED-63", "ROC", severity="NEPOPOLNO")


@pytest.mark.spec("S-CA-25", "LED-66")
@pytest.mark.new_only("manual corporate actions")
def test_unknown_action_makes_instrument_manual(run):
    b = Book()
    x = stock("XXX")
    y = stock("YYY")
    b.buy(x, "2025-03-03", 10, 10)
    b.buy(y, "2025-03-03", 10, 10)
    b.other_action(x, "2026-02-02", "GV")
    b.sell(x, "2026-06-01", 10, 12)
    b.sell(y, "2026-06-01", 10, 12)
    r = run(b.report())
    assert r.kdvp.find(isin=x.isin) == []
    assert r.kdvp.long(y.isin)
    assert r.has_message("LED-66", "XXX", severity="NEPOPOLNO")
    assert r.exit_code == 1


@pytest.mark.spec("S-CA-26", "02-ledger section 5")
def test_correction_rows_of_one_action_are_netted(run):
    b = Book()
    old = stock("ZFRT", description="ZETA REALTY")
    new = stock("ZFRT", description="ZETA REALTY")
    b.buy(old, "2025-03-03", 30, 100)
    rows = b.isin_change(old, new, "2025-12-31")
    action = rows[0].attrs["actionID"]
    core = f"{b._src(old)} CUSIP/ISIN CHANGE TO ({new.isin}) "
    old_leg = replace(old, symbol="ZFRT.OLD")
    b._ca(old_leg, "2025-12-31", "IC", core + b._tail(old_leg), 30, action=action)
    b._ca(old_leg, "2025-12-31", "IC", core + b._tail(old_leg), -30, action=action)
    b.sell(new, "2026-03-02", 30, 110)
    r = run(b.report())
    assert len(r.kdvp.lists) == 1
    assert r.kdvp.long(new.isin).summary() == [("P", "2025-03-03", D(30), D(100)), ("S", "2026-03-02", D(30), D(110))]


@pytest.mark.spec("S-CA-03", "LED-50")
def test_split_rates_use_original_trade_date(run):
    b = Book()
    a = stock("AAA", currency="USD")
    b.buy(a, "2025-03-03", 10, 100)
    b.split(a, "2025-06-02", 2, 1)
    b.sell(a, "2026-03-02", 20, 60)
    rates = Rates().with_rate("2025-03-03", USD="1.25").with_rate("2025-06-02", USD="2")
    r = run(b.report(), rates=rates)
    assert close(r.kdvp.long(a.isin).purchases[0].value, D(40))
