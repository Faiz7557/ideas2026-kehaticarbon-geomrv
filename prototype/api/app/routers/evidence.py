"""Proof pages: economics (TRD §6.4), trust (/trust), retrospective (/retro), admin reset."""

import importlib.util
import time
from dataclasses import asdict
from pathlib import Path

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app import db, params
from app.deps import User, current_user, require_role
from app.engines import economics as eco
from app.errors import ApiError

router = APIRouter(prefix="/v1", tags=["evidence"])

PROV = {"forest_ha_per_well": "asumsi", "pnbp_rp_ha_yr": "fakta", "permit_years": "asumsi", "rehab_rp_ha": "asumsi",
        "avoided_co2_t": "estimasi", "carbon_price_rp_t": "fakta", "wells_per_year": "asumsi", "capex_rp": "asumsi",
        "opex_rp_yr": "asumsi", "discount": "asumsi", "horizon_yr": "asumsi"}
RETRO_LABEL = "Rekonstruksi ilustratif; koordinat sumur asli tidak publik."


class EconIn(BaseModel):
    params: dict[str, float]


def _ranges() -> dict[str, tuple[float, float]]:
    out = {}
    for p in params.load()["parameters"]:
        field = eco.PARAM_KEYS.get(p["key"])
        if field:
            out[field] = (p["low"], p["high"])
    return out


@router.get("/economics/presets")
def presets(_: User = Depends(current_user)) -> dict:
    notes = {"phe_tinggi": ("Tarif PNBP dasar dipertahankan (sesuai Tabel V paper).", "Base PNBP tariff kept (as in paper Table V).")}
    return {"presets": [{"key": k, "params": asdict(v), "note_id": notes.get(k, ("", ""))[0], "note_en": notes.get(k, ("", ""))[1]}
                        for k, v in eco.PRESETS.items()], "ranges": _ranges(), "tornado_ranges": eco.TORNADO_RANGES}


@router.post("/economics/compute")
def compute(body: EconIn, _: User = Depends(current_user)) -> dict:
    t0 = time.perf_counter()
    base = asdict(eco.PRESETS["phe_dasar"])
    rng = _ranges()
    for k, v in body.params.items():
        if k not in base:
            raise ApiError(400, "invalid_param", f"Parameter tidak dikenal: {k}", f"Unknown parameter: {k}")
        lo, hi = rng.get(k, (None, None))
        if (lo is not None and v < lo) or (hi is not None and v > hi):
            raise ApiError(400, "param_out_of_range", f"{k} di luar rentang {lo}–{hi}.", f"{k} is outside {lo}–{hi}.")
    p = eco.params_from_dict({**base, **body.params})
    res = eco.compute(p)
    bars = eco.tornado(p, eco.TORNADO_RANGES)
    return {"params": asdict(p), "result": asdict(res), "tornado": [asdict(b) for b in bars], "provenance_by_param": PROV,
            "compute_ms": round((time.perf_counter() - t0) * 1000, 2)}


@router.get("/trust")
def trust(_: User = Depends(current_user)) -> dict:
    p = params.load()
    return {
        "validation_runs": db.fetch_all(
            "SELECT aoi_id, model_version, method, n_samples, r2::float8 AS r2, rmse::float8 AS rmse, bias::float8 AS bias, "
            "coverage90::float8 AS coverage90, gate_r2_min::float8 AS gate_r2_min, gate_cov_min::float8 AS gate_cov_min, passed, reference, created_at "
            "FROM ref.validation_run ORDER BY aoi_id, created_at DESC"),
        "parameters": p["parameters"],
        "carbon_classes": p["carbon_classes"],
        "data_sources": db.fetch_all("SELECT id, name, provider, url, license, acquired_on, provenance::text AS provenance, note FROM ref.data_source ORDER BY id"),
        "kehati_inventory": db.fetch_all(
            "SELECT site, inventory, shannon_h::float8 AS shannon_h, kgc_per_tree_kajian::float8 AS kgc_per_tree_kajian, "
            "kgc_per_tree_reanalysis::float8 AS kgc_per_tree_reanalysis, stock_tc_kajian::float8 AS stock_tc_kajian, "
            "stock_tc_reanalysis::float8 AS stock_tc_reanalysis, note FROM ref.kehati_inventory ORDER BY site"),
        "engine_carbon_source": "frl_class",
    }


@router.get("/retro")
def retro(_: User = Depends(current_user)) -> dict:
    from app.routers.siting import load_run

    row = db.fetch_one("SELECT r.id FROM app.siting_run r JOIN app.well_target t ON t.id = r.target_id WHERE t.is_retro ORDER BY r.created_at DESC LIMIT 1")
    if row is None:
        raise ApiError(404, "not_found", "Run retrospektif belum ada.", "No retrospective run yet.")
    run = load_run(row["id"])
    if len(run["options"]) < 2:
        raise ApiError(404, "not_found", "Run retrospektif tanpa alternatif.", "Retrospective run has no alternative.")
    actual, optimized = run["options"][0], run["options"][1]
    return {"run_id": run["run_id"], "target_id": run["target_id"], "aoi_id": run["aoi_id"], "actual": actual, "optimized": optimized,
            "delta": optimized["delta_vs_conventional"], "label": RETRO_LABEL, "provenance": "demo"}


@router.post("/admin/reset-demo")
def reset_demo(_: User = require_role("admin")) -> dict:
    import os

    path = Path(os.environ.get("SEED_DIR") or Path(__file__).resolve().parents[3] / "db" / "seed") / "030_demo_state.py"
    if not path.exists():
        raise ApiError(503, "seed_missing", "Seed demo tidak tersedia di server ini.", "Demo seed is not available on this server.")
    spec = importlib.util.spec_from_file_location("seed030", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    from app.config import get_settings

    return mod.seed_demo_state(get_settings().database_url, reset=True)


CSV_COLS = ["rank", "label", "area_total_ha", "area_forest_ha", "area_lsd_ha", "co2_loss_t", "well_debt_t", "cost_rp", "dist_to_target_m", "provenance"]


@router.get("/export/siting/{run_id}.geojson")
def export_geojson(run_id: str, _: User = Depends(current_user)):
    from fastapi.responses import JSONResponse

    from app.routers.siting import load_run

    run = load_run(run_id)
    if run is None:
        raise ApiError(404, "not_found", "Run siting tidak ditemukan.", "Siting run not found.")
    feats = []
    for o in run["options"]:
        props = {k: o[k] for k in CSV_COLS if k in o} | {"provenance": "estimasi", "target_id": run["target_id"]}
        feats.append({"type": "Feature", "geometry": o["pad"], "properties": props | {"part": "pad"}})
        if o["road"]:
            feats.append({"type": "Feature", "geometry": o["road"], "properties": props | {"part": "road"}})
    return JSONResponse({"type": "FeatureCollection", "features": feats},
                        headers={"Content-Disposition": f'attachment; filename="siting-{run_id}.geojson"'})


@router.get("/export/siting/{run_id}.csv")
def export_csv(run_id: str, _: User = Depends(current_user)):
    import csv
    import io

    from fastapi.responses import Response

    from app.routers.siting import load_run

    run = load_run(run_id)
    if run is None:
        raise ApiError(404, "not_found", "Run siting tidak ditemukan.", "Siting run not found.")
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(CSV_COLS)
    for o in run["options"]:
        w.writerow([o.get(k, "estimasi") if k != "provenance" else "estimasi" for k in CSV_COLS])
    return Response(buf.getvalue(), media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="siting-{run_id}.csv"'})


@router.get("/export/ledger.csv")
def export_ledger(user: User = Depends(current_user)):
    import csv
    import io

    from fastapi.responses import Response

    from app.routers.wells import list_wells

    buf = io.StringIO()
    w = csv.writer(buf)
    cols = ["name", "aoi_id", "status", "land_t", "diesel_t", "removals_t", "total_t", "payback_yr", "provenance"]
    w.writerow(cols)
    for row in list_wells(user)["wells"]:
        w.writerow([row[c] for c in cols])
    return Response(buf.getvalue(), media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="ledger.csv"'})
