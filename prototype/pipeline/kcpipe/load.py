"""Step `load`: upsert pipeline outputs into Postgres (`ref.*` + demo `app.well_target`). Needs DATABASE_URL.

Raster URLs are COG_BASE_URL/<aoi>/<file>; for local dev serve pipeline/out/cogs with `npx serve --cors -l 8081`.
"""

import json
import os
from datetime import date

import geopandas as gpd
import psycopg
from shapely.geometry import MultiLineString, MultiPolygon, box
from shapely.geometry.base import BaseGeometry

from kcpipe.aoi import AOI, OUT

ZONE_LAYERS = {"kawasan_hutan": "kawasan_hutan", "lsd": "lsd", "permukiman": "permukiman", "air": "air"}
ACQUIRED = ["pc_s2_l2a", "pc_s1_rtc", "esa_worldcover_2021", "pc_cop_dem_glo30", "osm_roads", "esa_cci_biomass_v6"]


def _multi(g: BaseGeometry) -> BaseGeometry:
    if g.geom_type == "Polygon":
        return MultiPolygon([g])
    if g.geom_type == "LineString":
        return MultiLineString([g])
    return g


def _simplified(gdf: gpd.GeoDataFrame, tol_m: float = 10) -> gpd.GeoDataFrame:
    g = gdf.to_crs(32749)
    g["geometry"] = g.geometry.simplify(tol_m, preserve_topology=True)
    return g[~g.geometry.is_empty].to_crs(4326)


def run(a: AOI) -> dict:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    base = os.environ.get("COG_BASE_URL", "http://localhost:8081").rstrip("/")
    cogs = OUT / "cogs" / a.id
    meta = json.loads((cogs / "layers.json").read_text())
    zones_meta = json.loads((a.out / "zones.json").read_text())
    counts: dict[str, int] = {}
    with psycopg.connect(url) as conn:
        conn.execute(
            """INSERT INTO ref.aoi (id, name, geom, crs_work, scenario, note, provenance)
               VALUES (%s, %s, ST_GeomFromText(%s, 4326), %s, %s, %s, 'demo')
               ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name, geom = EXCLUDED.geom, scenario = EXCLUDED.scenario,
               note = EXCLUDED.note""",
            (a.id, a.name, box(*a.bbox).wkt, a.crs_work, a.scenario, a.note),
        )
        conn.execute("UPDATE ref.data_source SET acquired_on = %s WHERE id = ANY(%s)", (date.today(), ACQUIRED))

        conn.execute("UPDATE ref.raster_layer SET is_active = false WHERE aoi_id = %s", (a.id,))
        for lyr in meta["layers"]:
            conn.execute(
                """INSERT INTO ref.raster_layer (id, aoi_id, kind, version, format, url, res_m, units, bands, legend,
                   source_ids, provenance, is_active)
                   VALUES (%s, %s, %s, %s, %s, %s, 20, %s, %s, %s, %s, %s, true)
                   ON CONFLICT (aoi_id, kind, version) DO UPDATE SET url = EXCLUDED.url, units = EXCLUDED.units,
                   bands = EXCLUDED.bands, legend = EXCLUDED.legend, source_ids = EXCLUDED.source_ids,
                   provenance = EXCLUDED.provenance, is_active = true""",
                (f"{a.id}:{lyr['kind']}:{meta['version']}", a.id, lyr["kind"], meta["version"], lyr["format"],
                 f"{base}/{a.id}/{lyr['file']}", lyr["units"], json.dumps(lyr.get("bands", [])),
                 json.dumps(lyr.get("legend", {})), lyr.get("source_ids", []), lyr["provenance"]),
            )
        counts["raster_layer"] = len(meta["layers"])

        conn.execute("DELETE FROM ref.zone WHERE aoi_id = %s", (a.id,))
        gpkg = a.out / "zones.gpkg"
        import pyogrio

        present = {name for name, _ in pyogrio.list_layers(gpkg)}
        for layer, kind in ZONE_LAYERS.items():
            if layer not in present:  # empty layers are not written by `zones`
                continue
            gdf = _simplified(gpd.read_file(gpkg, layer=layer))
            demo = layer == "lsd" or (layer == "kawasan_hutan" and zones_meta["forest_source"] == "fallback")
            src = "demo_generated" if demo else ("klhk_kawasan_hutan" if layer == "kawasan_hutan" else "esa_worldcover_2021")
            name = "Perkiraan sawah, diperlakukan sebagai LSD (Demo)" if layer == "lsd" else None
            with conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO ref.zone (aoi_id, kind, name, geom, source_id, provenance) "
                    "VALUES (%s, %s, %s, ST_Multi(ST_GeomFromText(%s, 4326)), %s, %s)",
                    [(a.id, kind, name, _multi(g).wkt, src, "demo" if demo else "fakta") for g in gdf.geometry],
                )
            counts[kind] = len(gdf)
        bank = gpd.read_file(a.out / "bank_kehati.geojson")
        for g in bank.geometry:
            conn.execute(
                "INSERT INTO ref.zone (aoi_id, kind, name, geom, source_id, provenance) "
                "VALUES (%s, 'bank_kehati', 'Bank restorasi Kehati (Demo)', ST_Multi(ST_GeomFromText(%s, 4326)), 'demo_generated', 'demo')",
                (a.id, _multi(g).wkt),
            )
        counts["bank_kehati"] = len(bank)

        conn.execute("DELETE FROM ref.road WHERE aoi_id = %s", (a.id,))
        roads = gpd.read_file(a.raw / "roads.gpkg").to_crs(4326)
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO ref.road (aoi_id, highway, geom, source_id) VALUES (%s, %s, ST_Multi(ST_GeomFromText(%s, 4326)), 'osm_roads')",
                [(a.id, h, _multi(g).wkt) for h, g in zip(roads["highway"], roads.geometry, strict=True)],
            )
        counts["road"] = len(roads)

        v = json.loads((a.out / "validation.json").read_text()) if (a.out / "validation.json").exists() else None
        if v:
            conn.execute("DELETE FROM ref.validation_run WHERE aoi_id = %s AND model_version = %s", (a.id, v["model_version"]))
            conn.execute(
                """INSERT INTO ref.validation_run (aoi_id, model_version, method, n_samples, r2, rmse, bias, coverage90, reference)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (a.id, v["model_version"], v["method"], v["n_samples"], v["r2"], v["rmse"], v["bias"], v["coverage90"], v["reference"]),
            )

        fetch_meta = json.loads((a.out / "fetch.json").read_text())
        conn.execute("DELETE FROM ref.change_candidate WHERE aoi_id = %s", (a.id,))
        change = gpd.read_file(a.out / "change.geojson")
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO ref.change_candidate (aoi_id, period_a, period_b, geom, area_ha, min_lr_db) "
                "VALUES (%s, %s::daterange, %s::daterange, ST_Multi(ST_GeomFromText(%s, 4326)), %s, %s)",
                [(a.id, "[" + fetch_meta["s1_period_a"].replace("/", ",") + "]", "[" + fetch_meta["s1_period_b"].replace("/", ",") + "]",
                  _multi(g).wkt, ar, lr) for g, ar, lr in zip(change.geometry, change["area_ha"], change["min_lr_db"], strict=True)],
            )
        counts["change_candidate"] = len(change)

        targets = [t for t in json.loads((OUT / "targets.json").read_text()) if t["aoi"] == a.id]
        for t in targets:
            conn.execute(
                """INSERT INTO app.well_target (id, aoi_id, name, geom, is_retro, provenance)
                   VALUES (%s, %s, %s, ST_SetSRID(ST_Point(%s, %s), 4326), %s, 'demo')
                   ON CONFLICT (id) DO UPDATE SET aoi_id = EXCLUDED.aoi_id, name = EXCLUDED.name, geom = EXCLUDED.geom,
                   is_retro = EXCLUDED.is_retro""",
                (t["id"], a.id, t["name"], t["lon"], t["lat"], t["is_retro"]),
            )
        counts["well_target"] = len(targets)
    return counts
