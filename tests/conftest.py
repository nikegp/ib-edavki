"""Test configuration.

Every scenario test runs through a driver (see support/drivers.py):

    pytest                     # the rewrite if it is installed, otherwise the legacy tool
    pytest --driver=legacy     # the pre-rewrite ib_edavki.py
    pytest --driver=new        # the rewrite

Markers:
    spec(*ids)          traceability to rule and scenario IDs in docs/spec (no effect on running)
    legacy_xfail(*ids)  the legacy tool is known to fail this (defect or behaviour the spec changes,
                        IDs from docs/spec/10-legacy-bugs.md); strict xfail under --driver=legacy
    new_only(reason)    feature that exists only in the rewrite; skipped under --driver=legacy
"""
from __future__ import annotations

import pytest

from support.drivers import DRIVERS, Case, new_tool_available


def pytest_addoption(parser):
    parser.addoption("--driver", default="auto", choices=["auto", "legacy", "new"],
                     help="which tool the scenario tests run against")


def pytest_configure(config):
    config.addinivalue_line("markers", "spec(*ids): rule/scenario IDs from docs/spec")
    config.addinivalue_line("markers", "legacy_xfail(*ids): known failure of the legacy tool")
    config.addinivalue_line("markers", "new_only(reason): only the rewrite has this feature")


def driver_name(config) -> str:
    name = config.getoption("--driver")
    if name == "auto":
        name = "new" if new_tool_available() else "legacy"
    return name


def pytest_report_header(config):
    return f"ib-edavki driver: {driver_name(config)}"


def pytest_collection_modifyitems(config, items):
    if driver_name(config) != "legacy":
        return
    for item in items:
        m = item.get_closest_marker("legacy_xfail")
        if m is not None:
            item.add_marker(pytest.mark.xfail(strict=True, reason="legacy: " + ", ".join(m.args)))
        m = item.get_closest_marker("new_only")
        if m is not None:
            item.add_marker(pytest.mark.skip(reason="legacy tool has no such feature: " + (m.args[0] if m.args else "")))


@pytest.fixture(scope="session")
def driver(pytestconfig):
    return DRIVERS[driver_name(pytestconfig)]()


@pytest.fixture
def run(driver, tmp_path_factory):
    """run(case) or run(reports, **case_fields) -> Result"""
    def _run(case=None, /, **kw):
        if not isinstance(case, Case):
            if case is not None:
                kw["reports"] = case if isinstance(case, list) else [case]
            case = Case(**kw)
        return driver.run(case, tmp_path_factory.mktemp("case"))
    return _run


@pytest.fixture
def is_legacy(driver):
    return driver.name == "legacy"
