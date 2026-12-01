import pytest

from app.engines import ledger

TC = {"hutan_tanaman": 100.4, "kebun_campur": 77.6, "tegalan": 16.9}
C_PAD = 3.0
DIESEL = dict(l_per_day=4000, days=20, ef=0.00268)


def _run(area, ratio=1, rate=5.5, removals=0.0):
    return ledger.well_ledger(area, TC, C_PAD, DIESEL["l_per_day"], DIESEL["days"], DIESEL["ef"], ratio, rate, removals)


NO_SITING = {"hutan_tanaman": 2.0, "kebun_campur": 2.0}
WITH_SITING = {"hutan_tanaman": 0.5, "kebun_campur": 1.0, "tegalan": 2.0}


def test_paper_case_without_siting():
    r = _run(NO_SITING)
    assert r.land_t == pytest.approx(1261, abs=1)
    assert r.diesel_t == pytest.approx(214, abs=1)
    assert r.total_t == pytest.approx(1476, abs=1)
    assert r.payback["1:1_alami"] == pytest.approx(67, abs=1)
    assert r.payback["1:1_tanam"] == pytest.approx(20, abs=1)
    assert r.payback["3:1_tanam"] == pytest.approx(6.7, abs=0.1)


def test_paper_case_with_siting():
    r = _run(WITH_SITING)
    assert r.land_t == pytest.approx(554, abs=1)
    assert r.total_t == pytest.approx(768, abs=1)
    assert r.payback["1:1_alami"] == pytest.approx(40, abs=1)
    assert r.payback["1:1_tanam"] == pytest.approx(12, abs=1)
    assert r.payback["3:1_tanam"] == pytest.approx(4.0, abs=0.1)


def test_reduction_is_48_percent():
    before, after = _run(NO_SITING).total_t, _run(WITH_SITING).total_t
    assert (before - after) / before == pytest.approx(0.48, abs=0.005)


def test_removals_reduce_debt():
    assert _run(NO_SITING).total_t - _run(NO_SITING, removals=100).total_t == pytest.approx(100)


def test_curve_starts_at_debt_and_crosses():
    r = _run(WITH_SITING, ratio=1, rate=18.4)
    assert r.curve[0] == (0, pytest.approx(r.total_t), 0.0)
    crossed = [y for y, debt, rem in r.curve if rem >= debt]
    assert crossed and crossed[0] == 12


def test_zero_rate_raises_valueerror():
    with pytest.raises(ValueError):
        ledger.payback_years(100, 1, 1, 0)
