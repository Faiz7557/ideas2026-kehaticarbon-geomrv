"""Step `watch`: Sentinel-1 VV change candidates (TRD §6.5).

# ponytail: ambang tetap -3 dB, tanpa filter speckle adaptif; naikkan ke pendekatan RADD/GFW di R2.
"""

import json

import geopandas as gpd
import numpy as np
from rasterio.features import shapes
from scipy import ndimage
from shapely.geometry import shape

from kcpipe import rio
from kcpipe.aoi import AOI

THRESHOLD_DB = -3.0
MIN_HA = 0.1
CELL_HA = 0.04


def log_ratio_db(vv_a: np.ndarray, vv_b: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return (10 * np.log10(vv_b / vv_a)).astype("float32")


def change_mask(vv_a: np.ndarray, vv_b: np.ndarray, worldcover: np.ndarray) -> np.ndarray:
    """lr <= -3 dB on tree/shrub cover, in 8-connected patches of >= 0.1 ha."""
    lr = log_ratio_db(vv_a, vv_b)
    m = (np.nan_to_num(lr, nan=0) <= THRESHOLD_DB) & np.isin(worldcover, (10, 20))
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    if n == 0:
        return m
    sizes = np.bincount(lab.ravel())
    keep = sizes * CELL_HA >= MIN_HA - 1e-9
    keep[0] = False
    return keep[lab]


def run(a: AOI) -> dict:
    vv_a = rio.read(a.raw / "s1_a.tif")[0]
    vv_b = rio.read(a.raw / "s1_b.tif")[0]
    wc = rio.read(a.raw / "worldcover.tif")
    m = change_mask(vv_a, vv_b, wc)
    lr = log_ratio_db(vv_a, vv_b)
    lab, _ = ndimage.label(m, structure=np.ones((3, 3)))
    prof = rio.profile(a)
    rows = []
    for g, v in shapes(lab.astype("int32"), mask=m, transform=prof["transform"]):
        geom = shape(g)
        rows.append({"geometry": geom, "area_ha": round(geom.area / 10_000, 3),
                     "min_lr_db": round(float(np.nanmin(lr[lab == int(v)])), 2)})
    gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=a.crs_work) if rows else gpd.GeoDataFrame(
        {"area_ha": [], "min_lr_db": []}, geometry=[], crs=a.crs_work)
    gdf.to_crs(4326).to_file(a.out / "change.geojson", driver="GeoJSON")
    meta = json.loads((a.out / "fetch.json").read_text())
    return {"candidates": len(gdf), "area_ha": round(float(gdf["area_ha"].sum()) if len(gdf) else 0, 2),
            "period_a": meta["s1_period_a"], "period_b": meta["s1_period_b"]}
