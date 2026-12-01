"""Invariant checks for client-computed siting results (TRD §6.2.1). No rasters, shapely only.

# ponytail: klien bisa memalsukan hasil; diterima untuk demo internal R1. R2 menghitung ulang di server lingkungan TI PHE.
"""

from math import hypot

from shapely.geometry import Point
from shapely.geometry.base import BaseGeometry

from app.geo import line, polygon, to_utm

KNOWN_ENGINES = {"siting-ts-1.0.0"}
MIN_OVERLAP_M2 = 50  # simplified zone outlines may graze a pad edge


def validate(result: dict, target_lonlat: tuple[float, float], aoi_geom: BaseGeometry, forbidden: list[BaseGeometry],
             diesel_t: float, params: dict) -> list[str]:
    """Returns the names of failed invariants; empty means the result is accepted."""
    failed: list[str] = []
    fail = lambda code: failed.append(code) if code not in failed else None  # noqa: E731

    if result.get("engine_version") not in KNOWN_ENGINES:
        fail("engine_version")
    options = result.get("options") or []
    if result.get("status") == "no_feasible_site":
        return failed
    if not options:
        return [*failed, "no_options"]

    target = to_utm(Point(target_lonlat))
    reach = float(params.get("reach_m", 1500))
    width = float(params.get("road_width_m", 10))
    forbidden_utm = [to_utm(z) for z in forbidden]

    for o in options:
        pad = polygon(o["pad_xy"])
        pad_u = to_utm(pad)
        if not aoi_geom.covers(pad):
            fail("pad_outside_aoi")
        minx, miny, maxx, maxy = pad_u.bounds
        if pad_u.centroid.distance(target) > reach + hypot(maxx - minx, maxy - miny) / 2 + 1:
            fail("pad_reach")
        road = line(o.get("road_xy"))
        expected = pad_u.area / 10_000 + float(o.get("road_length_m", 0)) * width / 10_000
        if abs(o["area_total_ha"] - expected) > 0.05 * expected:
            fail("area_consistency")
        if road is None and o.get("road_length_m", 0) > 0:
            fail("area_consistency")
        comp_sum = sum(o["cost_components"].values())
        if abs(comp_sum - o["cost_rp"]) > 0.005 * max(abs(o["cost_rp"]), 1):
            fail("cost_components_sum")
        if abs((o["well_debt_t"] - o["co2_loss_t"]) - diesel_t) > 0.1:
            fail("diesel")
        if any(pad_u.intersection(z).area > MIN_OVERLAP_M2 for z in forbidden_utm):
            fail("pad_in_constraint_zone")

    labels = [o["label"] for o in options]
    expected_labels = ["K", "A", "B", "C"][: len(options)]
    if labels != expected_labels or [o["rank"] for o in options] != list(range(len(options))):
        fail("labels")
    alts = options[1:]
    if alts and alts[0]["cost_rp"] > min(o["cost_rp"] for o in alts):
        fail("rank_order")
    return failed
