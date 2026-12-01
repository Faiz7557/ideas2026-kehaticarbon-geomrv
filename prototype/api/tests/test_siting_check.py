import pytest
from shapely.geometry import box

from app.siting_check import validate
from tests.siting_fixture import DIESEL_T, PARAMS, TARGET, result

AOI = box(111.80, -7.20, 112.00, -7.00)


def _check(res, zones=()):
    return validate(res, TARGET, AOI, list(zones), DIESEL_T, PARAMS)


def test_valid_result_passes():
    assert _check(result()) == []


@pytest.mark.parametrize(
    "mutate,code",
    [
        (lambda r: r.update(engine_version="evil-1"), "engine_version"),
        (lambda r: r["options"][3]["pad_xy"].__setitem__(slice(None), [[p[0] + 0.05, p[1]] for p in r["options"][3]["pad_xy"]]), "pad_reach"),
        (lambda r: r["options"][1].update(area_total_ha=9.0), "area_consistency"),
        (lambda r: r["options"][1]["cost_components"].update(karbon=1e9), "cost_components_sum"),
        (lambda r: r["options"][2].update(well_debt_t=r["options"][2]["co2_loss_t"]), "diesel"),
        (lambda r: r["options"][2].update(label="A"), "labels"),
        (lambda r: r["options"][2].update(cost_rp=1.0, cost_components={"pnbp": 1.0, "karbon": 0, "lsd": 0, "bio": 0, "konstruksi": 0}), "rank_order"),
    ],
)
def test_tampered_result_rejected(mutate, code):
    r = result()
    mutate(r)
    assert code in _check(r)


def test_pad_in_settlement_rejected():
    r = result()
    k_pad = r["options"][0]["pad_xy"]
    xs, ys = [p[0] for p in k_pad], [p[1] for p in k_pad]
    settlement = box(min(xs), min(ys), max(xs), max(ys)).buffer(0.0005)
    assert "pad_in_constraint_zone" in _check(r, [settlement])


def test_pad_outside_aoi_rejected():
    tiny = box(111.899, -7.101, 111.901, -7.099)
    assert "pad_outside_aoi" in validate(result(), TARGET, tiny, [], DIESEL_T, PARAMS)
