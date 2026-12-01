"""Step `zones`: kawasan hutan, LSD-Demo, permukiman (+buffer), air (TRD §5.4) as rasters and vectors."""

import json

import geopandas as gpd
import numpy as np
from rasterio.features import rasterize, shapes
from scipy import ndimage
from shapely.geometry import shape

from kcpipe import rio
from kcpipe.aoi import AOI, CELL_M

CELL_HA = CELL_M * CELL_M / 10_000
LSD_MIN_HA = 5
FOREST_FALLBACK_MIN_HA = 100
SETTLE_BUFFER_M = 100  # ref.parameter buffer_permukiman_m


def clusters_at_least(mask: np.ndarray, min_ha: float) -> np.ndarray:
    """Keeps 8-connected components of `mask` whose area is >= min_ha. Deterministic."""
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return np.zeros_like(mask, dtype=bool)
    sizes = np.bincount(lab.ravel())
    keep = sizes * CELL_HA >= min_ha
    keep[0] = False
    return keep[lab]


def lsd_mask(worldcover: np.ndarray, mndwi_wet_max: np.ndarray) -> np.ndarray:
    """LSD-Demo: cropland whose wet-season max MNDWI > 0 (flooded paddy), clusters >= 5 ha."""
    return clusters_at_least((worldcover == 40) & (np.nan_to_num(mndwi_wet_max, nan=-1) > 0), LSD_MIN_HA)


def forest_fallback(worldcover: np.ndarray) -> np.ndarray:
    return clusters_at_least(worldcover == 10, FOREST_FALLBACK_MIN_HA)


def settlement_buffer(worldcover: np.ndarray, buffer_m: float = SETTLE_BUFFER_M) -> np.ndarray:
    built = worldcover == 50
    if not built.any():
        return built
    dist = ndimage.distance_transform_edt(~built) * CELL_M
    return dist <= buffer_m


def forest_from_klhk(a: AOI, shape_hw: tuple[int, int]) -> np.ndarray | None:
    gj = json.loads((a.raw / "forest_klhk.geojson").read_text())
    if not gj["features"]:
        return None
    gdf = gpd.GeoDataFrame.from_features(gj["features"], crs=4326).to_crs(a.crs_work)
    prof = rio.profile(a)
    return rasterize(((g, 1) for g in gdf.geometry if g is not None), out_shape=shape_hw,
                     transform=prof["transform"], fill=0, dtype="uint8").astype(bool)


def vectorize(mask: np.ndarray, a: AOI, min_ha: float = 0) -> gpd.GeoDataFrame:
    prof = rio.profile(a)
    geoms = [shape(g) for g, v in shapes(mask.astype("uint8"), mask=mask, transform=prof["transform"]) if v == 1]
    geoms = [g for g in geoms if g.area / 10_000 >= min_ha]
    return gpd.GeoDataFrame(geometry=geoms, crs=a.crs_work)


def run(a: AOI) -> dict:
    wc = rio.read(a.raw / "worldcover.tif")
    mndwi = rio.read(a.raw / "mndwi_wet_max.tif")
    forest = forest_from_klhk(a, wc.shape)
    source = "klhk"
    if forest is None or not forest.any():
        forest, source = forest_fallback(wc), "fallback"
    lsd = lsd_mask(wc, mndwi)
    settle = wc == 50
    buf = settlement_buffer(wc)
    water = wc == 80
    rio.write(a.out / "zones.tif", a, [forest, lsd, settle, buf, water],
              ["kawasan_hutan", "lsd", "permukiman", "permukiman_buffer", "air"], dtype="uint8")

    gpkg = a.out / "zones.gpkg"
    gpkg.unlink(missing_ok=True)
    layers = {"kawasan_hutan": (forest, 1.0), "lsd": (lsd, LSD_MIN_HA), "permukiman": (settle, 0.5), "air": (water, 0.5)}
    areas = {}
    for name, (mask, min_ha) in layers.items():
        gdf = vectorize(mask, a, min_ha)
        gdf["provenance"] = "demo" if name == "lsd" or (name == "kawasan_hutan" and source == "fallback") else "fakta"
        if len(gdf):
            gdf.to_crs(4326).to_file(gpkg, layer=name, driver="GPKG")
        areas[name] = round(float(mask.sum()) * CELL_HA, 1)
    (a.out / "zones.json").write_text(json.dumps({"forest_source": source, "area_ha": areas}, indent=2))
    return {"forest_source": source, **areas}
