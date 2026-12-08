from __future__ import annotations

from decimal import Decimal

import pytest

from . import forms

D = Decimal


def close(a, b, tol="0.00006") -> bool:
    return a is not None and b is not None and abs(D(a) - D(b)) <= D(tol)


def eur(amount, rate) -> Decimal:
    return D(amount) / D(rate)


def assert_schema_valid(result):
    try:
        import lxml  # noqa: F401, PLC0415
    except ImportError:
        pytest.skip("lxml not installed")
    for name in sorted(result.forms_present()):
        errors = forms.schema_errors(name, result.form_bytes(name))
        assert not errors, f"{name} is not schema-valid: {errors[:5]}"


def rows_summary(lst):
    return [(r.kind, r.date, r.qty, r.value) for r in lst.rows]
