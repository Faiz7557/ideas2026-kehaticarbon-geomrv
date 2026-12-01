# /// script
# dependencies = ["rasterio>=1.4", "numpy", "matplotlib", "pillow"]
# ///
"""Build the "Kontur" frame assets (spec 2026-12-01-nuansa-kontur §5.3) from pipeline rasters.

Writes <out>/s2-bjn.webp (Sentinel-2 true colour crop), <out>/kontur-bjn.svg (DEM contour lines on the
same pixel grid) and <out>/meta.json. Run once; the outputs are committed to web/public/kontur/.

Usage (cwd prototype/): py pipeline/scripts/make_kontur.py --raw <dir with s2_dry.tif + dem.tif> --out web/public/kontur
    [--window col,row,width,height] [--interval 10] [--preview]
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import rasterio  # noqa: E402
from PIL import Image  # noqa: E402
from rasterio.fill import fillnodata  # noqa: E402
from rasterio.warp import transform_bounds  # noqa: E402
from rasterio.windows import Window, bounds as window_bounds  # noqa: E402


def true_colour(s2: np.ndarray) -> np.ndarray:
    """Bands B02,B03,B04,... -> uint8 RGB with the same stretch as kcpipe/export.py.
    Nodata (cloud-masked river edges) is filled from neighbours so it does not show as black streaks."""
    bands = []
    for b in (s2[2], s2[1], s2[0]):
        b = b.astype("float32")
        ok = np.isfinite(b)
        bands.append(fillnodata(np.where(ok, b, 0), mask=ok.astype("uint8"), max_search_distance=40) if not ok.all() else b)
    rgb = np.stack(bands, axis=-1)
    return np.nan_to_num(np.clip(rgb / 0.3 * 255, 0, 255)).astype("uint8")


def contour_paths(dem: np.ndarray, interval: float, step: int = 2, min_points: int = 8) -> list[str]:
    """SVG path data for every contour line, in pixel coordinates (x right, y down)."""
    z = np.where(np.isfinite(dem), dem, np.nanmin(dem))
    levels = np.arange(np.floor(z.min() / interval) * interval + interval, z.max(), interval)
    cs = plt.contour(z, levels=levels)
    paths = []
    for segs in cs.allsegs:
        for seg in segs:
            if len(seg) < min_points:  # drop specks (DEM noise in flat paddy land)
                continue
            pts = seg[::step] if len(seg) > 2 * step else seg
            paths.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts))
    plt.close("all")
    return paths


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--window", default=None, help="col,row,width,height in raster pixels")
    ap.add_argument("--interval", type=float, default=10.0)
    ap.add_argument("--quality", type=int, default=70)
    ap.add_argument("--min-points", type=int, default=8)
    ap.add_argument("--preview", action="store_true", help="also write preview.png with contours over the image")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)

    with rasterio.open(a.raw / "s2_dry.tif") as s2f, rasterio.open(a.raw / "dem.tif") as demf:
        assert s2f.shape == demf.shape and s2f.transform == demf.transform, "s2 and dem must share the grid"
        win = Window(*map(int, a.window.split(","))) if a.window else Window(0, 0, s2f.width, s2f.height)
        rgb = true_colour(s2f.read(window=win))
        dem = demf.read(1, window=win, masked=True).filled(np.nan).astype("float64")
        bbox = transform_bounds(s2f.crs, "EPSG:4326", *window_bounds(win, s2f.transform))

    h, w = rgb.shape[:2]
    Image.fromarray(rgb).save(a.out / "s2-bjn.webp", "WEBP", quality=a.quality, method=6)
    paths = contour_paths(dem, a.interval, min_points=a.min_points)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke="#000" '
           f'stroke-width="1.2" stroke-linejoin="round" stroke-linecap="round">'
           + "".join(f'<path d="{d}"/>' for d in paths) + "</svg>")
    (a.out / "kontur-bjn.svg").write_text(svg, encoding="utf-8")
    meta = {"width": w, "height": h, "bbox_wgs84": [round(v, 5) for v in bbox], "interval_m": a.interval,
            "sources": ["Copernicus Sentinel-2", "Copernicus DEM GLO-30"], "aoi": "bjn"}
    (a.out / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    if a.preview:
        fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
        plt.imshow(rgb)
        plt.contour(np.nan_to_num(dem, nan=np.nanmin(dem)), levels=np.arange(0, np.nanmax(dem), a.interval), colors="w", linewidths=0.5)
        plt.axis("off")
        fig.savefig(a.out / "preview.png", bbox_inches="tight", pad_inches=0)
    for f in ("s2-bjn.webp", "kontur-bjn.svg", "meta.json"):
        print(f, (a.out / f).stat().st_size, "bytes")
    print("paths", len(paths), "size", w, "x", h)


if __name__ == "__main__":
    main()
