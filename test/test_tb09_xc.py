"""Regression checks for restart-safe TB09 XC configuration."""

import pytest

from swan.dft import xc_specification


def test_pbe_unchanged():
    assert xc_specification("PBE") == "PBE"


def test_tb09_fixed_c_is_serializable():
    assert xc_specification("TB09", 1.265) == {"name": "TB09", "c": 1.265}


def test_tb09_auto_c():
    assert xc_specification("TB09") == {"name": "TB09"}


def test_invalid_xc_and_c():
    with pytest.raises(ValueError):
        xc_specification("SCAN")
    with pytest.raises(ValueError):
        xc_specification("PBE", 1.265)
    with pytest.raises(ValueError):
        xc_specification("TB09", -1.0)


def test_gpaw_constructs_tb09_from_spec():
    # Verify GPAW's XC factory accepts the restart-safe dict form.
    from gpaw.xc import XC

    functional = XC(xc_specification("TB09", 1.265))
    assert functional.name == "TB09"
    assert functional.c == pytest.approx(1.265)
