import pytest
from shapely.geometry import box

from app.engines.watch import classify_alert

TARIFF = 6_600_000
MULT = 10
PERMIT = box(0, 0, 100, 100)  # 1 ha, metres
FOREST = box(100, 0, 300, 100)


def test_outside_permit_in_forest_is_pelanggaran():
    alert = box(50, 0, 150, 30)  # 0.3 ha, half outside the permit and inside forest
    r = classify_alert(alert, [PERMIT], [FOREST], TARIFF, MULT)
    assert r.severity == "pelanggaran"
    assert r.triage_days == 7
    assert r.area_outside_ha == pytest.approx(0.15)
    assert r.area_outside_forest_ha == pytest.approx(0.15)
    assert r.pnbp_exposure_rp == pytest.approx(0.15 * TARIFF * MULT)
    assert r.inside_permit is False


def test_outside_nonforest_is_perlu_cek():
    alert = box(-60, 0, 0, 30)
    r = classify_alert(alert, [PERMIT], [FOREST], TARIFF, MULT)
    assert r.severity == "perlu_cek"
    assert r.triage_days == 14
    assert r.pnbp_exposure_rp == 0


def test_inside_is_pantau():
    r = classify_alert(box(10, 10, 40, 40), [PERMIT], [FOREST], TARIFF, MULT)
    assert r.severity == "pantau"
    assert r.inside_permit is True
    assert r.triage_days is None


def test_small_forest_overlap_below_threshold_is_perlu_cek():
    alert = box(95, 0, 105, 50)  # 0.025 ha outside, in forest: below 0.1 ha
    assert classify_alert(alert, [PERMIT], [FOREST], TARIFF, MULT).severity == "perlu_cek"
