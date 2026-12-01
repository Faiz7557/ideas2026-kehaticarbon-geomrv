"""Step `targets`: demo well targets, retrospective target and Kehati bank (TRD §5.4). seed=2026."""

import json

import numpy as np
from pyproj import Transformer
from scipy import ndimage

from kcpipe import rio, zones
from kcpipe.aoi import AOI, CELL_M, OUT

SEED = 2026
REACH_M = 1500
GRID = 25  # candidate spacing, cells (500 m)
MIN_SPACING_M = 3000
PREFIX = {"bjn": ["T-01", "T-02", "T-03"], "blr": ["T-04", "T-05", "T-06"]}
CARBON_CODES = [1, 2, 3, 4, 5, 6, 8, 9]  # excludes settlement (7) and constraint (0)


def disk(radius_cells: int) -> np.ndarray:
    y, x = np.ogrid[-radius_cells:radius_cells + 1, -radius_cells:radius_cells + 1]
    return (x * x + y * y) <= radius_cells * radius_cells


def class_variety(class_id: np.ndarray, radius_m: float = REACH_M) -> np.ndarray:
    """Number of distinct carbon classes within radius, evaluated on a 5x coarser grid for speed."""
    step = 5
    coarse = class_id[::step, ::step]
    k = disk(int(radius_m / CELL_M / step))
    out = np.zeros(coarse.shape, dtype="uint8")
    for code in CARBON_CODES:
        out += (ndimage.maximum_filter((coarse == code).astype("uint8"), footprint=k, mode="constant") > 0).astype("uint8")
    full = np.repeat(np.repeat(out, step, axis=0), step, axis=1)
    return full[: class_id.shape[0], : class_id.shape[1]]


def eligible(stack: dict[str, np.ndarray], margin_m: float = REACH_M) -> np.ndarray:
    ok = (stack["hard_constraint"] == 0) & (stack["slope_deg"] <= 15) & (stack["class_id"] > 0)
    m = int(margin_m / CELL_M)
    ok[:m, :] = ok[-m:, :] = False
    ok[:, :m] = ok[:, -m:] = False
    return ok


def forest_edge_distance_m(in_forest: np.ndarray) -> np.ndarray:
    """Distance (m) from each non-forest cell to the nearest forest cell."""
    f = in_forest.astype(bool)
    if not f.any():
        return np.full(f.shape, np.inf)
    return ndimage.distance_transform_edt(~f) * CELL_M


def lsd80_exists(in_lsd: np.ndarray, hard: np.ndarray, rows: int = 9, cols: int = 10) -> np.ndarray:
    """Cells that can be the centre of a 3.5 ha pad with >= 80 % LSD and no constraint."""
    share = ndimage.uniform_filter(in_lsd.astype("float32"), size=(rows, cols), mode="constant")
    blocked = ndimage.maximum_filter((hard > 0).astype("uint8"), size=(rows, cols), mode="constant")
    return (share >= 0.8 - 1e-6) & (blocked == 0)


def pick(score_ok: np.ndarray, n: int, taken: list[tuple[int, int]], rng: np.random.Generator,
         grid: int = GRID) -> list[tuple[int, int]]:
    rows, cols = np.nonzero(score_ok[::grid, ::grid])
    cand = [(int(r) * grid, int(c) * grid) for r, c in zip(rows, cols, strict=True)]
    rng.shuffle(cand)
    out: list[tuple[int, int]] = []
    for rc in cand:
        if all(np.hypot(rc[0] - t[0], rc[1] - t[1]) * CELL_M >= MIN_SPACING_M for t in taken + out):
            out.append(rc)
        if len(out) == n:
            break
    return out


def choose_targets(a_id: str, stack: dict[str, np.ndarray]) -> dict[str, tuple[int, int]]:
    rng = np.random.default_rng(SEED)
    ok = eligible(stack) & (class_variety(stack["class_id"]) >= 2)
    ids = PREFIX[a_id]
    chosen: dict[str, tuple[int, int]] = {}
    first_ok = ok.copy()
    if a_id == "blr":  # T-04 sits near a forest edge so the Watch demo can breach into forest (TRD §5.4)
        d = forest_edge_distance_m(stack["in_forest"])
        first_ok &= (d > 0) & (d <= 300)
    elif a_id == "bjn":  # T-01 sees both LSD and dry cropland, so siting can show the LSD trade-off
        near_lsd = ndimage.maximum_filter(stack["in_lsd"].astype("uint8"), footprint=disk(int(REACH_M / CELL_M))) > 0
        first_ok &= near_lsd
    # The first target's band (e.g. 0-300 m from forest) is narrower than the 500 m grid, so search it at 100 m.
    picked = pick(first_ok, 1, [], rng, grid=5) or pick(ok, 1, [], rng)
    picked += pick(ok, len(ids) - len(picked), picked, rng)
    for tid, rc in zip(ids, picked, strict=False):
        chosen[tid] = rc
    if a_id == "bjn":
        lsd80 = ndimage.maximum_filter(lsd80_exists(stack["in_lsd"], stack["hard_constraint"]).astype("uint8"),
                                       footprint=disk(int(REACH_M / CELL_M))) > 0
        r = pick(eligible(stack) & lsd80, 1, list(chosen.values()), rng) or pick(eligible(stack) & lsd80, 1, [], rng)
        if r:
            chosen["R-01"] = r[0]
    return chosen


def bank_mask(worldcover: np.ndarray, hard: np.ndarray, near_rc: tuple[int, int], max_m: float = 2000) -> np.ndarray:
    """5-10 ha of grass/crop, non-constraint, next to tree cover, <= 2 km from the first target."""
    tree_adj = ndimage.binary_dilation(worldcover == 10, iterations=1) & (worldcover != 10)
    ok = np.isin(worldcover, (30, 40)) & (hard == 0)
    seeds = np.argwhere(ok & tree_adj)
    if len(seeds) == 0:
        return np.zeros_like(ok)
    d = np.hypot(seeds[:, 0] - near_rc[0], seeds[:, 1] - near_rc[1]) * CELL_M
    for idx in np.argsort(d):
        if d[idx] > max_m:
            break
        r, c = seeds[idx]
        win = np.zeros_like(ok)
        win[max(r - 7, 0):r + 8, max(c - 7, 0):c + 8] = True
        m = win & ok
        if 125 <= m.sum() <= 250:  # 5-10 ha
            return m
    return np.zeros_like(ok)


def run(a: AOI) -> dict:
    stack = rio.read_named(a.out / "cost_stack.tif")
    chosen = choose_targets(a.id, stack)
    prof = rio.profile(a)
    to_ll = Transformer.from_crs(a.crs_work, 4326, always_xy=True)
    t = prof["transform"]
    targets = []
    for tid, (r, c) in chosen.items():
        x, y = t * (c + 0.5, r + 0.5)
        lon, lat = to_ll.transform(x, y)
        targets.append({"id": tid, "aoi": a.id, "lon": round(lon, 6), "lat": round(lat, 6), "is_retro": tid.startswith("R-"),
                        "name": f"Target demo {tid}" if not tid.startswith("R-") else "Retrospektif R-01 (rekonstruksi ilustratif)"})
    wc = rio.read(a.raw / "worldcover.tif")
    first = chosen[PREFIX[a.id][0]]
    bank = bank_mask(wc, stack["hard_constraint"], first)
    gdf = zones.vectorize(bank, a)
    gdf.to_crs(4326).to_file(a.out / "bank_kehati.geojson", driver="GeoJSON")

    path = OUT / "targets.json"
    existing = json.loads(path.read_text()) if path.exists() else []
    merged = [x for x in existing if x["aoi"] != a.id] + targets
    path.write_text(json.dumps(sorted(merged, key=lambda x: x["id"]), indent=2))
    return {"targets": [x["id"] for x in targets], "bank_ha": round(float(bank.sum()) * 0.04, 2)}
