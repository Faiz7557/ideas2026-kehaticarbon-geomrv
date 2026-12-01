import pytest

from kcpipe import aoi


@pytest.mark.parametrize("aoi_id", ["bjn", "blr"])
def test_aoi_bbox_inside_java(aoi_id):
    lon0, lat0, lon1, lat1 = aoi.load(aoi_id).bbox
    assert 105 < lon0 < lon1 < 115
    assert -9 < lat0 < lat1 < -5.5


@pytest.mark.parametrize("aoi_id", ["bjn", "blr"])
def test_aoi_area_km2_between_300_and_600(aoi_id):
    assert 300 <= aoi.load(aoi_id).area_km2() <= 600


def test_utm_bounds_snapped_to_grid():
    x0, y0, x1, y1 = aoi.load("bjn").utm_bounds()
    assert all(v % 20 == 0 for v in (x0, y0, x1, y1))
