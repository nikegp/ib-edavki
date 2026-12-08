"""Test configuration.

Every scenario test runs the tool through `support.drivers.Driver`: it writes the case's reports
and configuration to a temporary folder, runs `ib_edavki.cli.main` with the network disabled and
collects what the tool produced.

Markers:
    spec(*ids)          traceability to rule and scenario IDs in docs/spec (no effect on running)
"""
from __future__ import annotations

import pytest

from support.drivers import Case, Driver


def pytest_configure(config):
    config.addinivalue_line("markers", "spec(*ids): rule/scenario IDs from docs/spec")


@pytest.fixture(scope="session")
def driver():
    return Driver()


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
