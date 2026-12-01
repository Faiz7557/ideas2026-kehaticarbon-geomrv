import numpy as np

from kcpipe import targets, watch


def _stack(size=400):
    """West: forest (class 1); east: tegalan (6) with an LSD sawah block (5); settlement block in the middle."""
    cid = np.full((size, size), 6, dtype="uint8")
    cid[:, : size // 3] = 1
    lsd = np.zeros_like(cid)
    lsd[200:260, 250:330] = 1
    cid[lsd == 1] = 5
    hard = np.zeros_like(cid)
    hard[180:200, 180:200] = 1
    cid[180:200, 180:200] = 7
    forest = (cid == 1).astype("uint8")
    return {"class_id": cid, "in_lsd": lsd, "in_forest": forest, "hard_constraint": hard,
            "slope_deg": np.zeros(cid.shape, dtype="float32")}


def test_targets_have_mixed_classes_within_1500m():
    s = _stack()
    variety = targets.class_variety(s["class_id"])
    for r, c in targets.choose_targets("blr", s).values():
        assert variety[r, c] >= 2


def test_targets_not_in_constraint():
    s = _stack()
    for r, c in targets.choose_targets("bjn", s).values():
        assert s["hard_constraint"][r, c] == 0 and s["class_id"][r, c] != 0


def test_targets_deterministic_seed_2026():
    assert targets.choose_targets("bjn", _stack()) == targets.choose_targets("bjn", _stack())


def test_t04_within_300m_of_forest_edge():
    s = _stack()
    r, c = targets.choose_targets("blr", s)["T-04"]
    d = targets.forest_edge_distance_m(s["in_forest"])[r, c]
    assert 0 < d <= 300


def test_r01_has_lsd80_candidate_within_1500m():
    s = _stack()
    r, c = targets.choose_targets("bjn", s)["R-01"]
    ok = targets.lsd80_exists(s["in_lsd"], s["hard_constraint"])
    rr, cc = np.nonzero(ok)
    assert (np.hypot(rr - r, cc - c) * 20 <= 1500).any()


def test_change_threshold_minus3db_and_min_area_0_1ha():
    wc = np.full((50, 50), 10, dtype="uint8")
    a = np.ones((50, 50), dtype="float32")
    b = a.copy()
    b[10:12, 10:12] = 0.4  # -3.98 dB, 4 cells = 0.16 ha -> kept
    b[30, 30] = 0.4  # 1 cell = 0.04 ha -> dropped
    b[40:42, 40:42] = 0.6  # -2.2 dB -> above threshold
    m = watch.change_mask(a, b, wc)
    assert m[10:12, 10:12].all()
    assert not m[30, 30] and not m[40:42, 40:42].any()
    wc[10:12, 10:12] = 40  # cropland is ignored
    assert not watch.change_mask(a, b, wc)[10:12, 10:12].any()
