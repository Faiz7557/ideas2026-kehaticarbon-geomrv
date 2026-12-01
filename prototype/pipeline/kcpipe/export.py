"""Step `export`: analysis COGs + display PMTiles (TRD §5.3 `export`, Design Brief §5.2 colours)."""

import json
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import numpy as np
from rio_cogeo.cogeo import cog_translate
from rio_cogeo.profiles import cog_profiles

from kcpipe import rio
from kcpipe.aoi import AOI, OUT
from kcpipe.cost import BANDS

VERSION = f"v0-{date.today()}"
CARBON_STOPS = ["#F5F1E3", "#1D5C3C"]  # krem -> hijau tua, 7 classes
COST_STOPS = ["#F7F0E8", "#4A2470"]  # krem -> plum, log scale
GREY_STOPS = ["#F2F2F2", "#3A3A3A"]
WORLDCOVER = {10: "#006400", 20: "#FFBB22", 30: "#FFFF4C", 40: "#F096FF", 50: "#FA0000", 60: "#B4B4B4", 80: "#0064C8", 90: "#0096A0"}
# Default prices (seed 011) for the static cost preview layer only; runtime siting uses live parameters.
PREVIEW = {"pnbp": 6_600_000 * 6.1446, "carbon": 80_000, "lsd": 3 * 300_000_000, "vbio": 8_874_300, "constr": 150_000_000}


def cogs_dir(a: AOI) -> Path:
    p = OUT / "cogs" / a.id
    p.mkdir(parents=True, exist_ok=True)
    return p


def hex_rgb(h: str) -> np.ndarray:
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype="float32")


def ramp(values: np.ndarray, lo: float, hi: float, stops: list[str], classes: int | None = None) -> np.ndarray:
    """Maps values to RGBA (uint8, 4 x H x W) along a two-stop ramp; NaN -> transparent."""
    t = np.clip((np.nan_to_num(values, nan=lo) - lo) / (hi - lo or 1), 0, 1)
    if classes:
        t = np.floor(t * (classes - 1) + 0.5) / (classes - 1)
    a, b = hex_rgb(stops[0]), hex_rgb(stops[1])
    rgb = a[:, None, None] + (b - a)[:, None, None] * t[None]
    alpha = np.where(np.isnan(values), 0, 255)[None]
    return np.concatenate([rgb, alpha]).astype("uint8")


def categorical(codes: np.ndarray, palette: dict[int, str]) -> np.ndarray:
    out = np.zeros((4, *codes.shape), dtype="uint8")
    for k, h in palette.items():
        m = codes == k
        out[:3, m] = hex_rgb(h)[:, None].astype("uint8")
        out[3, m] = 255
    return out


def write_cog(src: Path, dst: Path) -> Path:
    prof = cog_profiles.get("deflate")
    prof.update(blockxsize=256, blockysize=256)
    cog_translate(src, dst, prof, overview_level=0, quiet=True)
    return dst


def write_pmtiles(rgba: np.ndarray, a: AOI, dst: Path) -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        src = rio.write(Path(tmp) / "rgba.tif", a, rgba, dtype="uint8")
        rio_bin = Path(sys.executable).with_name("rio.exe" if sys.platform == "win32" else "rio")
        subprocess.run([str(rio_bin), "pmtiles", str(src), str(dst), "-f", "PNG", "--rgba", "--zoom-levels", "8..15",
                        "--resampling", "nearest", "--silent", "--tile-size", "256"], check=True)
    return dst


def cost_preview(stack: dict[str, np.ndarray]) -> np.ndarray:
    c = (stack["in_forest"] * PREVIEW["pnbp"] + PREVIEW["carbon"] * stack["co2_loss_t_ha"] + stack["in_lsd"] * PREVIEW["lsd"]
         + PREVIEW["vbio"] * stack["bio_index"] + PREVIEW["constr"] * (1 + 0.05 * stack["slope_deg"]))
    return np.where(stack["hard_constraint"] > 0, np.nan, c).astype("float32")


def run(a: AOI) -> dict:
    d = cogs_dir(a)
    layers: list[dict] = []
    stack = rio.read_named(a.out / "cost_stack.tif")
    write_cog(a.out / "cost_stack.tif", d / f"cost_stack-{VERSION}.tif")
    layers.append({"kind": "cost_stack", "format": "cog", "file": f"cost_stack-{VERSION}.tif", "units": "-", "bands": BANDS,
                   "provenance": "estimasi", "source_ids": ["esa_worldcover_2021", "pc_cop_dem_glo30", "osm_roads", "demo_generated"]})

    agb = {k: (rio.read(a.out / f"agb_{k}.tif") if (a.out / f"agb_{k}.tif").exists() else None) for k in ("p05", "p50", "p95", "width")}
    tc = rio.read(a.out / "carbon_tc_ha.tif")
    nan = np.full(tc.shape, np.nan, dtype="float32")
    with tempfile.TemporaryDirectory() as tmp:
        inspect = rio.write(Path(tmp) / "inspect.tif", a, [stack["class_id"], tc, *(agb[k] if agb[k] is not None else nan for k in ("p05", "p50", "p95"))],
                            ["class_id", "carbon_tc_ha", "agb_p05", "agb_p50", "agb_p95"])
        write_cog(inspect, d / f"inspect-{VERSION}.tif")
    layers.append({"kind": "inspect", "format": "cog", "file": f"inspect-{VERSION}.tif", "units": "-",
                   "bands": ["class_id", "carbon_tc_ha", "agb_p05", "agb_p50", "agb_p95"], "provenance": "estimasi", "source_ids": []})

    s2 = rio.read(a.raw / "s2_dry.tif")
    rgb = np.clip(np.stack([s2[2], s2[1], s2[0]]) / 0.3 * 255, 0, 255)
    rgba = np.concatenate([rgb, np.where(np.isnan(s2[0]), 0, 255)[None]]).astype("uint8")
    display = {
        "s2_rgb": (rgba, "-", "fakta", {"label_id": "Sentinel-2 warna asli, kemarau 2025", "label_en": "Sentinel-2 true colour, dry season 2025"}, ["pc_s2_l2a"]),
        "landcover": (categorical(rio.read(a.raw / "worldcover.tif"), WORLDCOVER), "-", "fakta", {"categories": WORLDCOVER}, ["esa_worldcover_2021"]),
        "carbon_tc_ha": (ramp(np.where(tc > 0, tc, np.nan), 0, 110, CARBON_STOPS, 7), "tC/ha", "fakta",
                         {"stops": [[0, CARBON_STOPS[0]], [110, CARBON_STOPS[1]]]}, ["esa_worldcover_2021"]),
        "bio_index": (ramp(stack["bio_index"], 0, 1, CARBON_STOPS), "-", "estimasi", {"stops": [[0, CARBON_STOPS[0]], [1, CARBON_STOPS[1]]]}, ["esa_worldcover_2021"]),
        "cost_preview_rp_ha": (ramp(np.log10(cost_preview(stack)), 8, 9.5, COST_STOPS), "Rp/ha", "estimasi",
                               {"stops": [[1e8, COST_STOPS[0]], [10 ** 9.5, COST_STOPS[1]]], "scale": "log"}, ["demo_generated"]),
    }
    if agb["p50"] is not None:
        display["agb_p50"] = (ramp(agb["p50"], 0, 200, CARBON_STOPS), "t/ha", "estimasi", {"stops": [[0, CARBON_STOPS[0]], [200, CARBON_STOPS[1]]]}, ["esa_cci_biomass_v6"])
        display["agb_width"] = (ramp(agb["width"], 0, 150, GREY_STOPS), "t/ha", "estimasi", {"stops": [[0, GREY_STOPS[0]], [150, GREY_STOPS[1]]]}, ["esa_cci_biomass_v6"])
    for kind, (img, units, prov, legend, sources) in display.items():
        write_pmtiles(img, a, d / f"{kind}-{VERSION}.pmtiles")
        layers.append({"kind": kind, "format": "pmtiles", "file": f"{kind}-{VERSION}.pmtiles", "units": units,
                       "legend": legend, "provenance": prov, "source_ids": sources})

    (d / "layers.json").write_text(json.dumps({"version": VERSION, "layers": layers}, indent=2))
    return {"version": VERSION, "layers": len(layers)}
