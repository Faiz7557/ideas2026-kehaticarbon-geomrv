"""Step `cost`: 8-band cost stack with the physical components of Persamaan 3 (TRD §6.1)."""

import geopandas as gpd
import numpy as np
from rasterio.features import rasterize
from scipy import ndimage

from kcpipe import rio
from kcpipe.aoi import AOI, CELL_M
from kcpipe.features import slope_deg

BANDS = ["in_forest", "in_lsd", "co2_loss_t_ha", "bio_index", "slope_deg", "hard_constraint", "road_mask", "class_id"]
# hard_constraint codes (DECISIONS 2026-12-01)
HARD_NONE, HARD_SETTLE, HARD_WATER, HARD_OTHER = 0, 1, 2, 3
# §6.1.1 naturalness by WorldCover class
NAT = {10: 0.8, 20: 0.6, 90: 0.7, 30: 0.3, 40: 0.2, 60: 0.05, 50: 0.0}
TREE_WINDOW_M = 500


def bio_index(worldcover: np.ndarray, window_m: float = TREE_WINDOW_M) -> np.ndarray:
    """I_b = 0.6 nat(class) + 0.4 frac_tree_500m (Estimasi, proxy)."""
    lut = np.zeros(256, dtype="float32")
    for k, v in NAT.items():
        lut[k] = v
    size = max(1, round(window_m / CELL_M))
    frac = ndimage.uniform_filter((worldcover == 10).astype("float32"), size=size, mode="nearest")
    return (0.6 * lut[worldcover] + 0.4 * frac).astype("float32")


def hard_constraint(settle_buffer: np.ndarray, worldcover: np.ndarray, class_id: np.ndarray) -> np.ndarray:
    hc = np.zeros(worldcover.shape, dtype="uint8")
    hc[settle_buffer.astype(bool)] = HARD_SETTLE
    hc[(class_id == 0) & (hc == HARD_NONE)] = HARD_OTHER
    hc[worldcover == 80] = HARD_WATER  # water wins: new roads may never cross it
    return hc


def road_mask(a: AOI, shape_hw: tuple[int, int]) -> np.ndarray:
    gdf = gpd.read_file(a.raw / "roads.gpkg").to_crs(a.crs_work)
    if gdf.empty:
        return np.zeros(shape_hw, dtype="uint8")
    return rasterize(((g, 1) for g in gdf.geometry), out_shape=shape_hw, transform=rio.profile(a)["transform"],
                     fill=0, all_touched=True, dtype="uint8")


def run(a: AOI) -> dict:
    wc = rio.read(a.raw / "worldcover.tif")
    z = rio.read_named(a.out / "zones.tif")
    cid = rio.read(a.out / "class_id.tif")
    stack = {
        "in_forest": z["kawasan_hutan"],
        "in_lsd": z["lsd"],
        "co2_loss_t_ha": rio.read(a.out / "co2_loss_t_ha.tif"),
        "bio_index": bio_index(wc),
        "slope_deg": slope_deg(rio.read(a.raw / "dem.tif")),
        "hard_constraint": hard_constraint(z["permukiman_buffer"], wc, cid),
        "road_mask": road_mask(a, wc.shape),
        "class_id": cid,
    }
    rio.write(a.out / "cost_stack.tif", a, [stack[b].astype("float32") for b in BANDS], BANDS)
    hc = stack["hard_constraint"]
    return {
        "cells": int(wc.size),
        "road_cells": int(stack["road_mask"].sum()),
        "hard": {k: int((hc == v).sum()) for k, v in [("settle", 1), ("water", 2), ("other", 3)]},
    }
