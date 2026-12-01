from dataclasses import replace

import pytest

from app.engines import economics as eco
from app.engines.units import annuity

M = 1e9
JT = 1e6


def approx_m(v, tol=0.05):
    return pytest.approx(v * M, abs=tol * M)


def test_annuity_reference():
    assert annuity(10, 0.1) == pytest.approx(6.1446, abs=1e-4)


def test_preset_pilot_hutan():
    r = eco.compute(eco.PRESETS["pilot_hutan"])
    assert r.cash_per_well_rp == pytest.approx(98.3 * JT, abs=0.05 * JT)
    assert r.npv_cash_rp == approx_m(-0.18)
    assert r.npv_total_rp == approx_m(1.97)
    assert r.payback_yr == pytest.approx(4.4, abs=0.05)


def test_preset_phe_rendah_no_payback():
    r = eco.compute(eco.PRESETS["phe_rendah"])
    assert r.cash_per_well_rp == pytest.approx(9.2 * JT, abs=0.05 * JT)
    assert r.npv_cash_rp == approx_m(-11.1)
    assert r.npv_total_rp == approx_m(-9.9)
    assert r.payback_yr is None


def test_preset_phe_dasar():
    r = eco.compute(eco.PRESETS["phe_dasar"])
    assert r.npv_cash_rp == approx_m(17.3)
    assert r.npv_total_rp == approx_m(34.5)
    assert r.payback_yr == pytest.approx(0.6, abs=0.05)
    assert r.breakeven_wells == pytest.approx(33.5, abs=0.1)


def test_preset_phe_tinggi():
    r = eco.compute(eco.PRESETS["phe_tinggi"])
    assert r.cash_per_well_rp == pytest.approx(318.6 * JT, abs=0.05 * JT)
    assert r.npv_cash_rp == approx_m(180.7)
    assert r.npv_total_rp == approx_m(332.6)
    assert r.payback_yr is not None and r.payback_yr < 1


def test_pilot_breakeven():
    assert eco.compute(eco.PRESETS["pilot_hutan"]).breakeven_wells == pytest.approx(10.5, abs=0.1)


def test_tornado_matches_paper_fig2():
    bars = {b.key: b for b in eco.tornado(eco.PRESETS["phe_dasar"], eco.TORNADO_RANGES)}
    expected = {
        "pnbp_rp_ha_yr": (5.0, 72.7),
        "forest_ha_per_well": (-2.5, 47.2),
        "wells_per_year": (2.4, 47.2),
        "rehab_rp_ha": (10.5, 28.7),
        "permit_years": (10.3, 24.5),
        "opex_rp_yr": (11.7, 21.1),
    }
    assert set(bars) == set(expected)
    for key, (lo, hi) in expected.items():
        assert bars[key].low_npv_rp == approx_m(lo, 0.1), key
        assert bars[key].high_npv_rp == approx_m(hi, 0.1), key


def test_zero_wells_returns_none():
    base = eco.PRESETS["phe_dasar"]
    r = eco.compute(replace(base, wells_per_year=0))
    assert r.payback_yr is None
    zero_cash = eco.compute(replace(base, forest_ha_per_well=0, rehab_rp_ha=0))
    assert zero_cash.breakeven_wells is None
    assert zero_cash.payback_yr is None
