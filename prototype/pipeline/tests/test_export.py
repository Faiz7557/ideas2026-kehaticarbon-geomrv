from pathlib import Path

import numpy as np
from pmtiles.reader import MmapSource, Reader
from rio_cogeo.cogeo import cog_validate

from kcpipe import aoi, export, rio


def test_colormap_matches_design_brief():
    assert export.CARBON_STOPS == ["#F5F1E3", "#1D5C3C"]
    img = export.ramp(np.array([[0.0, 110.0, np.nan]]), 0, 110, export.CARBON_STOPS, 7)
    assert tuple(img[:3, 0, 0]) == (0xF5, 0xF1, 0xE3)
    assert tuple(img[:3, 0, 1]) == (0x1D, 0x5C, 0x3C)
    assert img[3, 0, 2] == 0


def test_cog_valid(tmp_path: Path):
    a = aoi.load("bjn")
    src = rio.write(tmp_path / "plain.tif", a, np.random.default_rng(1).random((2, *_shape(a))).astype("float32"))
    dst = export.write_cog(src, tmp_path / "cog.tif")
    valid, errors, _ = cog_validate(dst)
    assert valid, errors


def test_pmtiles_header_zoom_8_15_png(tmp_path: Path):
    a = aoi.load("bjn")
    h, w = _shape(a)
    rgba = np.zeros((4, h, w), dtype="uint8")
    rgba[1:4] = 200
    dst = export.write_pmtiles(rgba, a, tmp_path / "t.pmtiles")
    with open(dst, "rb") as f:
        header = Reader(MmapSource(f)).header()
    assert header["min_zoom"] == 8 and header["max_zoom"] == 15
    assert header["tile_type"].name == "PNG"


def _shape(a):
    p = rio.profile(a)
    return p["height"], p["width"]
