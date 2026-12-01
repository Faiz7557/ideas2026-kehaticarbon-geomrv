import numpy as np
import pytest

from kcpipe import cost, zones
from kcpipe.features import slope_deg


def test_band_order_contract():
    assert cost.BANDS == ["in_forest", "in_lsd", "co2_loss_t_ha", "bio_index", "slope_deg", "hard_constraint", "road_mask", "class_id"]


def test_bio_index_formula():
    wc = np.full((60, 60), 40, dtype="uint8")
    assert cost.bio_index(wc)[30, 30] == pytest.approx(0.6 * 0.2)
    wc[:] = 10
    assert cost.bio_index(wc)[30, 30] == pytest.approx(0.6 * 0.8 + 0.4 * 1.0)
    for code, nat in {20: 0.6, 90: 0.7, 30: 0.3, 60: 0.05, 50: 0.0}.items():
        assert cost.bio_index(np.full((30, 30), code, dtype="uint8"))[15, 15] == pytest.approx(0.6 * nat)


def test_hard_constraint_includes_settlement_buffer_100m_water_slope():
    wc = np.full((40, 40), 40, dtype="uint8")
    wc[10, 10] = 50
    wc[30, 30] = 80
    cid = np.full(wc.shape, 6, dtype="uint8")
    cid[10, 10] = 7
    cid[30, 30] = 0
    cid[0, 39] = 0  # unclassified land
    hc = cost.hard_constraint(zones.settlement_buffer(wc), wc, cid)
    assert hc[10, 10] == cost.HARD_SETTLE and hc[10, 15] == cost.HARD_SETTLE and hc[10, 16] == cost.HARD_NONE
    assert hc[30, 30] == cost.HARD_WATER
    assert hc[0, 39] == cost.HARD_OTHER
    # Slope is its own band; a 1:1 ramp is 45 degrees.
    dem = np.tile(np.arange(20, dtype="float32") * 20, (20, 1))
    assert slope_deg(dem)[10, 10] == pytest.approx(45, abs=0.01)
