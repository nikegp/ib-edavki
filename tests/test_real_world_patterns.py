"""Patterns found when running the rewrite on real IBKR reports (docs/spec/09-scenarios.md section I).

Each test reproduces the structure seen in real data with synthetic values.
"""
from dataclasses import replace
from decimal import Decimal as D

import pytest

from support.builders import Book, Rates, bill, stock, yearly_reports
from support.drivers import Case
from support.helpers import close

pytestmark = pytest.mark.spec("09-scenarios-I")


def company(inst, name, country="US", tax_number="1"):
    return {"isin": inst.isin, "symbol": inst.symbol, "name": name, "tax_number": tax_number,
            "address": "Main St 1", "country": country}


@pytest.mark.spec("S-RW-01", "DIV-10", "DIV-16")
@pytest.mark.legacy_xfail("B68")
def test_tax_correction_with_new_date_and_original_action_id(run):
    """IBKR books some withholding corrections a year later with the original actionID but a new
    dateTime. They belong to the original dividend."""
    b = Book()
    a = stock("ZRTA", currency="USD", sub="REIT")
    action = b.dividend(a, "2025-02-14", 100, tax="30")
    b.withholding(a, "2026-02-20", 30, action=action)     # refund of the original tax
    b.withholding(a, "2026-02-20", -15, action=action)    # re-charge at treaty rate
    reports = yearly_reports(b, years=[2025, 2026])
    r2025 = run(reports, year=2025, companies=[company(a, "ZRTA Inc")])
    r2025.assert_ok()
    assert r2025.div.rows[0]["ForeignTax"] == "12.00"
    r2026 = run(reports, year=2026, companies=[company(a, "ZRTA Inc")])
    r2026.assert_ok()
    assert r2026.div is None or r2026.div.rows == []


@pytest.mark.spec("S-RW-01", "DIV-16")
@pytest.mark.new_only("messages")
def test_late_correction_for_previous_year_is_reported(run):
    b = Book()
    a = stock("ZRTA", currency="USD", sub="REIT")
    action = b.dividend(a, "2025-02-14", 100, tax="30")
    b.withholding(a, "2026-02-20", 30, action=action)
    b.withholding(a, "2026-02-20", -15, action=action)
    r = run(yearly_reports(b, years=[2025, 2026]), year=2026)
    assert r.has_message("DIV-16", "ZRTA", "2025")
    assert not r.msgs("DIV-13")


@pytest.mark.spec("S-RW-01", "DIV-10")
@pytest.mark.legacy_xfail("B68")
def test_correction_booked_in_another_account_after_migration(run):
    old, new = Book("U3000001", "IB-UK"), Book("U5000001", "IB-CE")
    a = stock("ZRTB", currency="USD", sub="REIT")
    action = old.dividend(a, "2021-10-15", 100, tax="30")
    new.withholding(a, "2022-03-10", 30, action=action)
    new.withholding(a, "2022-03-10", -15, action=action)
    r = run(yearly_reports(old, new, years=[2021, 2022]), year=2021, companies=[company(a, "ZRTB Inc")])
    assert r.div.rows[0]["ForeignTax"] == "12.00"


@pytest.mark.spec("S-RW-02", "LED-54", "LED-51")
@pytest.mark.legacy_xfail("B21")
def test_spin_off_fraction_sold_at_the_same_second(run):
    """The cash-in-lieu sale of a spin-off fraction carries the action's own timestamp (20:25:00)."""
    b = Book()
    wpc = stock("ZPRT")
    nlop = stock("ZSPO")
    b.buy(wpc, "2022-08-01", 75, 80)
    b.spinoff(wpc, nlop, "2024-05-02", 1, 10, legs=2)
    b.trade(nlop, "2024-05-02", "-0.5", 12, time="202500", ttype="FracShare", order="", lots=False)
    b.sell(nlop, "2024-05-03", 7, 13)
    r = run(b.report(), year=2024)
    r.assert_ok()
    lst = r.kdvp.long(nlop.isin)
    assert [(x.kind, x.date, x.qty) for x in lst.rows] == [
        ("P", "2024-05-02", D("7.5")), ("S", "2024-05-02", D("0.5")), ("S", "2024-05-03", D(7))]
    assert lst.final_stock == D(0)


@pytest.mark.spec("S-RW-03", "OBR-13", "OBR-21")
@pytest.mark.new_only("messages")
def test_irish_withholding_warned_once_per_merged_row(run):
    b = Book()
    b.interest("2026-09-03", 100, "EUR", month="AUG-2026")
    b.interest("2026-09-03", "125", "USD", month="AUG-2026")
    b.syep_interest("2026-09-03", "12.5", "USD", month="AUG-2026")
    b.interest_tax("2026-09-03", -20, "EUR", month="AUG-2026")
    b.interest_tax("2026-09-04", -25, "USD", month="AUG-2026")
    r = run(b.report())
    assert [(x["Value"], x["ForeignTax"]) for x in r.obr.rows] == [("210.00", "40.00")]
    assert len(r.msgs("OBR-13")) == 1


@pytest.mark.spec("S-RW-04", "IN-32", "LED-02")
def test_payer_found_through_isin_before_change(run):
    b = Book()
    oke = stock("ZKEO", currency="USD", description="ZKEO INC")
    new = stock("1234567D", currency="USD", description="ZKEO INC")
    b.buy(oke, "2025-03-03", 10, 100)
    b.isin_change(oke, new, "2026-08-17")
    b.dividend(replace(new, symbol="ZKEO"), "2026-11-14", 10)
    r = run(b.report(), companies=[company(oke, "ZKEO Inc.")])
    assert r.div.rows[0]["PayerName"] == "ZKEO Inc."


@pytest.mark.spec("S-RW-05", "OBR-30", "DIV-30")
@pytest.mark.legacy_xfail("B62")
def test_tbill_maturity_booked_the_evening_before(run):
    b = Book()
    tb = bill("912797ZZ1", maturity="2026-06-25")
    b.buy(tb, "2026-03-10", 30000, "98.75")
    b.bill_maturity(tb, "2026-06-24")
    r = run(b.report(), rates=Rates().with_rate("2026-06-25", USD="1.25"))
    row = r.obr.one(Type="8")
    assert row["Date"] == "2026-06-25"
    assert row["Value"] == "300.00"


@pytest.mark.spec("S-RW-06", "IN-44", "IN-47")
@pytest.mark.new_only("rate download")
def test_older_year_needs_no_rates_beyond_its_end(run, tmp_path):
    from support.drivers import NewDriver
    b = Book()
    a = stock("AAA", currency="USD")
    b.buy(a, "2024-03-04", 10, 100)
    b.sell(a, "2025-03-03", 10, 150)
    b.dividend(stock("DDD", currency="USD"), "2026-05-11", 24)   # later report adds 2026 data
    work = tmp_path / "w"
    (work / "cache").mkdir(parents=True)
    from datetime import date
    (work / "cache" / "bsrate-2026-01-05.xml").write_text(Rates(end=date(2026, 1, 5)).xml(), encoding="utf-8")
    case = Case(reports=[b.report()], year=2025, rates=None,
                env={"IB_EDAVKI_RATES_URL": (tmp_path / "offline.xml").as_uri()})
    r = NewDriver().run(case, work)
    r.assert_ok()
    assert r.exit_code == 0
    assert close(r.kdvp.long(a.isin).sales[0].value, D(120))


@pytest.mark.new_only("unit test of the rewrite")
def test_rates_download_identifies_itself(monkeypatch):
    """Banka Slovenije answers 403 to Python's default User-Agent."""
    import urllib.request

    from ib_edavki import rates

    seen = {}

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b"<x/>"

    def fake_urlopen(req, timeout=None):
        seen["ua"] = req.get_header("User-agent")
        return Resp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    rates.download("https://www.bsi.si/_data/tecajnice/dtecbs-l.xml")
    assert seen["ua"].startswith("ib-edavki/")
