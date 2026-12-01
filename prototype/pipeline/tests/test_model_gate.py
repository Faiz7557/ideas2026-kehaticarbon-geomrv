import numpy as np
import pytest

from kcpipe import model


def test_blocks_do_not_leak():
    rng = np.random.default_rng(0)
    xy = rng.uniform(0, 20_000, size=(3000, 2))
    folds = model.spatial_block_folds(xy)
    block = (np.floor(xy[:, 0] / 2000).astype(int), np.floor(xy[:, 1] / 2000).astype(int))
    seen: dict[tuple[int, int], int] = {}
    for bx, by, f in zip(*block, folds, strict=True):
        assert seen.setdefault((bx, by), f) == f
    assert set(folds) == {0, 1, 2, 3, 4}


def test_coverage90_computation():
    y = np.array([1, 2, 3, 4, 10.0])
    assert model.coverage90(y, np.zeros(5), np.full(5, 5.0)) == pytest.approx(0.8)


def test_gate_flag_matches_thresholds():
    assert model.gate_passed(0.6, 0.9)
    assert not model.gate_passed(0.59, 0.95)
    assert not model.gate_passed(0.8, 0.89)


def test_metrics_perfect_prediction():
    y = np.array([10.0, 20, 30, 40])
    q = np.stack([y - 1, y, y + 1], 1)
    m = model.metrics(y, q)
    assert m["r2"] == 1 and m["rmse"] == 0 and m["coverage90"] == 1 and m["passed"]
