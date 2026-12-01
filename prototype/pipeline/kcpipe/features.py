"""Step `features`: 20 m feature stack for the AGB model (TRD §5.3)."""

import numpy as np

from kcpipe import rio
from kcpipe.aoi import AOI, CELL_M

S2 = ["B02", "B03", "B04", "B08", "B11", "B12"]


def slope_deg(dem: np.ndarray, cell_m: float = CELL_M) -> np.ndarray:
    gy, gx = np.gradient(np.nan_to_num(dem.astype("float64")), cell_m)
    return np.degrees(np.arctan(np.hypot(gx, gy))).astype("float32")


def _nd(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return ((a - b) / (a + b)).astype("float32")


def build(a: AOI) -> dict[str, np.ndarray]:
    dry = dict(zip(S2, rio.read(a.raw / "s2_dry.tif"), strict=True))
    wet = dict(zip(S2, rio.read(a.raw / "s2_wet.tif"), strict=True))
    vv, vh = rio.read(a.raw / "s1_b.tif")
    dem = rio.read(a.raw / "dem.tif")
    f = {f"{b}_dry": dry[b] for b in S2}
    f["ndvi_dry"] = _nd(dry["B08"], dry["B04"])
    f["ndvi_wet"] = _nd(wet["B08"], wet["B04"])
    with np.errstate(divide="ignore", invalid="ignore"):
        f["evi_dry"] = (2.5 * (dry["B08"] - dry["B04"]) / (dry["B08"] + 6 * dry["B04"] - 7.5 * dry["B02"] + 1)).astype("float32")
        f["vh_vv"] = (vh / vv).astype("float32")
    f["ndmi_dry"] = _nd(dry["B08"], dry["B11"])
    f["mndwi_dry"] = _nd(dry["B03"], dry["B11"])
    f["mndwi_wet"] = _nd(wet["B03"], wet["B11"])
    f["vv"], f["vh"] = vv, vh
    f["elevation"] = dem.astype("float32")
    f["slope_deg"] = slope_deg(dem)
    return f


def run(a: AOI) -> dict:
    f = build(a)
    rio.write(a.out / "features_20m.tif", a, list(f.values()), list(f.keys()))
    return {"bands": len(f)}
