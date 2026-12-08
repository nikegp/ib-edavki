"""Locations of the cache and the updatable reference data (IN-46)."""
from __future__ import annotations

import os
from pathlib import Path

PACKAGE_DATA = Path(__file__).resolve().parent / "data"
SCHEMAS = Path(__file__).resolve().parent / "schemas"

BSI_URL = "https://www.bsi.si/_data/tecajnice/dtecbs-l.xml"
DATA_URL = "https://raw.githubusercontent.com/nikegp/ib-edavki/master/src/ib_edavki/data/"


def cache_dir() -> Path:
    env = os.environ.get("IB_EDAVKI_CACHE_DIR")
    if env:
        return Path(env)
    base = os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache")
    return Path(base) / "ib-edavki"


def data_dir() -> Path:
    env = os.environ.get("IB_EDAVKI_DATA_DIR")
    if env:
        return Path(env)
    base = os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share")
    return Path(base) / "ib-edavki"


def rates_url() -> str:
    return os.environ.get("IB_EDAVKI_RATES_URL", BSI_URL)


def data_url() -> str:
    url = os.environ.get("IB_EDAVKI_DATA_URL", DATA_URL)
    return url if url.endswith("/") else url + "/"
