import hashlib

import numpy as np

from kcpipe import zones


def _landscape():
    rng = np.random.default_rng(2026)
    wc = np.full((200, 200), 40, dtype="uint8")
    mndwi = rng.uniform(-0.5, 0.5, size=wc.shape).astype("float32")
    mndwi[20:60, 20:60] = 0.3  # 1600 cells = 64 ha of flooded paddy
    mndwi[100:105, 100:105] = 0.3  # 1 ha, too small on its own
    wc[150:200, 0:50] = 10
    return wc, mndwi


def test_lsd_demo_deterministic():
    wc, mndwi = _landscape()
    a = zones.lsd_mask(wc, mndwi)
    b = zones.lsd_mask(wc.copy(), mndwi.copy())
    assert hashlib.sha1(a.tobytes()).hexdigest() == hashlib.sha1(b.tobytes()).hexdigest()


def test_lsd_min_area_5ha():
    wc, mndwi = _landscape()
    mndwi[:] = -1
    mndwi[100:105, 100:105] = 0.3  # 25 cells = 1 ha
    mndwi[0:12, 0:12] = 0.3  # 144 cells = 5.76 ha
    m = zones.lsd_mask(wc, mndwi)
    assert not m[100:105, 100:105].any()
    assert m[0:12, 0:12].all()


def test_lsd_only_on_cropland():
    wc, mndwi = _landscape()
    mndwi[150:200, 0:50] = 0.4
    assert not zones.lsd_mask(wc, mndwi)[150:200, 0:50].any()


def test_forest_fallback_min_100ha():
    wc = np.full((300, 300), 40, dtype="uint8")
    wc[0:50, 0:50] = 10  # 100 ha
    wc[200:210, 200:210] = 10  # 4 ha
    f = zones.forest_fallback(wc)
    assert f[0:50, 0:50].all() and not f[200:210, 200:210].any()


def test_settlement_buffer_100m():
    wc = np.full((50, 50), 40, dtype="uint8")
    wc[25, 25] = 50
    b = zones.settlement_buffer(wc)
    assert b[25, 30] and not b[25, 31]  # 5 cells = 100 m
