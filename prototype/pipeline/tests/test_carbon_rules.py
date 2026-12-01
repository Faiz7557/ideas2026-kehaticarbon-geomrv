import numpy as np
import pytest

from kcpipe import carbon

# (worldcover, in_forest, in_lsd) -> (class id name, tC/ha) per TRD §5.5
TRUTH = [
    (10, 1, 0, "hutan_tanaman", 100.4),
    (10, 0, 0, "kebun_campur", 77.6),
    (20, 0, 0, "semak_kering", 74.6),
    (30, 0, 0, "rumput", 5.0),
    (40, 0, 1, "sawah", 12.4),
    (40, 0, 0, "tegalan", 16.9),
    (50, 0, 0, "permukiman", 2.8),
    (60, 0, 0, "tanah_terbuka", 3.0),
    (90, 0, 0, "semak_basah", 23.9),
]


def _codes():
    return {c.id: c for c in carbon.class_table()}


def test_class_table_parsed_from_seed():
    assert len(carbon.class_table()) == 9


@pytest.mark.parametrize("wc,forest,lsd,name,tc", TRUTH)
def test_carbon_truth_table(wc, forest, lsd, name, tc):
    cid = carbon.classify(np.array([[wc]]), np.array([[forest]]), np.array([[lsd]]))
    cls = _codes()[name]
    assert cid[0, 0] == cls.code
    assert carbon.stocks(cid)[0][0, 0] == pytest.approx(tc)


@pytest.mark.parametrize("wc", [80, 95, 100, 0])
def test_water_and_other_are_code_zero(wc):
    assert carbon.classify(np.array([[wc]]), np.array([[0]]), np.array([[0]]))[0, 0] == 0


def test_constraint_classes_flagged():
    flagged = {c.id for c in carbon.class_table() if c.is_constraint}
    assert flagged == {"permukiman"}


def test_co2_loss_formula():
    cid = np.array([[_codes()["hutan_tanaman"].code, 0, _codes()["permukiman"].code]], dtype="uint8")
    _, loss = carbon.stocks(cid)
    assert loss[0, 0] == pytest.approx((100.4 - 3.0) * 44 / 12, rel=1e-5)
    assert loss[0, 1] == 0
    assert loss[0, 2] == 0  # 2.8 < C_pad
