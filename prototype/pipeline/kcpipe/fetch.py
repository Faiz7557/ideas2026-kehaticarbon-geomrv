"""Step `fetch`: public data clipped to the AOI grid (TRD §5.2). Writes out/<aoi>/raw/."""

import json
import urllib.parse
import urllib.request
from datetime import date, timedelta

import numpy as np
import planetary_computer as pc
import pystac_client
from odc.stac import load as stac_load

from kcpipe import rio
from kcpipe.aoi import AOI

STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"
S2_BANDS = ["B02", "B03", "B04", "B08", "B11", "B12"]
S2_KEEP_SCL = (4, 5, 6, 7, 11)  # vegetation, bare, water, unclassified, snow; drops clouds/shadows
DRY = "2025-06-01/2025-09-30"
WET = "2026-01-01/2026-03-31"
KLHK = "https://geoportal.menlhk.go.id/server/rest/services/SIGAP_Interaktif/Kawasan_Hutan/MapServer/0/query"


def _catalog():
    return pystac_client.Client.open(STAC, modifier=pc.sign_inplace)


def _search(a: AOI, coll: str, dt: str | None = None, query: dict | None = None, limit: int = 40):
    items = list(_catalog().search(collections=[coll], bbox=a.bbox, datetime=dt, query=query, max_items=limit).items())
    if not items:
        raise RuntimeError(f"no {coll} items for {a.id} {dt}")
    return items


def s2_median(a: AOI, dt: str) -> tuple[np.ndarray, np.ndarray]:
    """Cloud-masked median of S2_BANDS (reflectance 0-1) and the per-pixel max MNDWI over the period."""
    items = _search(a, "sentinel-2-l2a", dt, {"eo:cloud_cover": {"lt": 40}}, limit=25)
    ds = stac_load(items, bands=[*S2_BANDS, "SCL"], geobox=rio.geobox(a), groupby="solar_day",
                   chunks={"x": 1024, "y": 1024}, resampling={"SCL": "nearest", "*": "bilinear"})
    clear = ds[S2_BANDS].where(ds["SCL"].isin(S2_KEEP_SCL))
    med = clear.median("time", skipna=True).compute()
    g, s = clear["B03"].astype("float32"), clear["B11"].astype("float32")
    mndwi_max = ((g - s) / (g + s)).max("time", skipna=True).compute().values.astype("float32")
    return np.stack([med[b].values.astype("float32") / 10_000 for b in S2_BANDS]), mndwi_max


def s1_median(a: AOI, dt: str) -> np.ndarray:
    items = [i for i in _search(a, "sentinel-1-rtc", dt, limit=40) if {"vv", "vh"} <= set(i.assets)]
    if not items:
        raise RuntimeError(f"no dual-pol sentinel-1-rtc items for {a.id} {dt}")
    # odc-stac does not infer "vh" from the collection metadata, so declare both bands explicitly.
    band = {"data_type": "float32", "nodata": -32768}
    cfg = {"sentinel-1-rtc": {"assets": {"vv": band, "vh": band}}}
    ds = stac_load(items, bands=["vv", "vh"], geobox=rio.geobox(a), groupby="solar_day",
                   chunks={"x": 1024, "y": 1024}, stac_cfg=cfg)
    med = ds.where(ds > 0).median("time", skipna=True).compute()
    return np.stack([med["vv"].values, med["vh"].values]).astype("float32")


def single(a: AOI, coll: str, band: str, resampling: str) -> np.ndarray:
    items = _search(a, coll, limit=10)
    ds = stac_load(items, bands=[band], geobox=rio.geobox(a), resampling=resampling, chunks={"x": 1024, "y": 1024})
    arr = ds[band]
    arr = arr.max("time") if "time" in arr.dims else arr
    return arr.compute().values


def s1_periods(run_day: date) -> tuple[str, str]:
    b0 = run_day - timedelta(days=60)
    a0 = b0 - timedelta(days=60)
    return f"{a0}/{b0 - timedelta(days=1)}", f"{b0}/{run_day}"


def roads(a: AOI) -> int:
    import osmnx as ox

    lon0, lat0, lon1, lat1 = a.bbox
    gdf = ox.features_from_bbox((lon0, lat0, lon1, lat1), tags={"highway": True})
    gdf = gdf[gdf.geometry.geom_type.isin(["LineString", "MultiLineString"])][["highway", "geometry"]].reset_index(drop=True)
    gdf["highway"] = gdf["highway"].astype(str)
    gdf.to_file(a.raw / "roads.gpkg", driver="GPKG")
    return len(gdf)


def klhk_forest(a: AOI) -> str:
    lon0, lat0, lon1, lat1 = a.bbox
    q = urllib.parse.urlencode({
        "geometry": f"{lon0},{lat0},{lon1},{lat1}", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "outSR": 4326, "f": "geojson",
    })
    path = a.raw / "forest_klhk.geojson"
    try:
        with urllib.request.urlopen(f"{KLHK}?{q}", timeout=30) as r:
            gj = json.loads(r.read())
        if gj.get("type") != "FeatureCollection":
            raise ValueError("not a FeatureCollection")
        path.write_text(json.dumps(gj))
        return "klhk" if gj["features"] else "fallback"
    except Exception:  # noqa: BLE001 - any failure falls back to the TRD §5.4 demo rule
        path.write_text(json.dumps({"type": "FeatureCollection", "features": []}))
        return "fallback"


def run(a: AOI, run_day: date | None = None) -> dict:
    run_day = run_day or date.today()
    names = [f"{b}" for b in S2_BANDS]
    have = lambda f: (a.raw / f).exists()
    if not have("s2_dry.tif"):
        dry, _ = s2_median(a, DRY)
        rio.write(a.raw / "s2_dry.tif", a, dry, names)
    if not (have("s2_wet.tif") and have("mndwi_wet_max.tif")):
        wet, wet_mndwi_max = s2_median(a, WET)
        rio.write(a.raw / "s2_wet.tif", a, wet, names)
        rio.write(a.raw / "mndwi_wet_max.tif", a, wet_mndwi_max)
    pa, pb = s1_periods(run_day)
    if not have("s1_a.tif"):
        rio.write(a.raw / "s1_a.tif", a, s1_median(a, pa), ["vv", "vh"])
    if not have("s1_b.tif"):
        rio.write(a.raw / "s1_b.tif", a, s1_median(a, pb), ["vv", "vh"])
    if not have("worldcover.tif"):
        rio.write(a.raw / "worldcover.tif", a, single(a, "esa-worldcover", "map", "mode"), dtype="uint8", nodata=0)
    if not have("dem.tif"):
        rio.write(a.raw / "dem.tif", a, single(a, "cop-dem-glo-30", "data", "bilinear"))
    n_roads = roads(a)
    forest_source = klhk_forest(a)
    meta = {"run_day": str(run_day), "s1_period_a": pa, "s1_period_b": pb, "roads": n_roads, "forest_source": forest_source}
    (a.out / "fetch.json").write_text(json.dumps(meta, indent=2))
    return meta
