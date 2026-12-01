"""Step `carbon`: FRL carbon classes (TRD §5.5) -> class_id, carbon_tc_ha, co2_loss_t_ha."""

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from kcpipe import rio
from kcpipe.aoi import AOI

SEED = Path(__file__).resolve().parents[2] / "db" / "seed" / "010_carbon_class.sql"
C_PAD = 3.0  # tC/ha, bare land (KB F-21)
CO2_PER_C = 44 / 12


@dataclass(frozen=True)
class CarbonClass:
    id: str
    code: int
    tc_ha: float
    is_constraint: bool


def class_table() -> list[CarbonClass]:
    """Parses the seed SQL so pipeline and API share one source of class values."""
    rows = re.findall(
        r"\('(\w+)',\s*(\d+),\s*'[^']*',\s*'[^']*',\s*([\d.]+),\s*[\d.]+,\s*'\{[\d,]+\}',\s*(?:'\w+'|NULL),\s*(true|false)",
        SEED.read_text(encoding="utf-8"),
    )
    return [CarbonClass(r[0], int(r[1]), float(r[2]), r[3] == "true") for r in rows]


def classify(worldcover: np.ndarray, in_forest: np.ndarray, in_lsd: np.ndarray) -> np.ndarray:
    """class_id codes: 0 constraint/other, 1..9 per TRD §5.5."""
    wc = worldcover
    f = in_forest.astype(bool)
    lsd = in_lsd.astype(bool)
    out = np.zeros(wc.shape, dtype="uint8")
    out[(wc == 10) & f] = 1
    out[(wc == 10) & ~f] = 2
    out[wc == 20] = 3
    out[wc == 30] = 4
    out[(wc == 40) & lsd] = 5
    out[(wc == 40) & ~lsd] = 6
    out[wc == 50] = 7
    out[wc == 60] = 8
    out[wc == 90] = 9
    return out


def stocks(class_id: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(carbon_tc_ha, co2_loss_t_ha) per cell; co2 loss = max(C_k - C_pad, 0) * 44/12."""
    lut_tc = np.zeros(256, dtype="float32")
    for c in class_table():
        lut_tc[c.code] = c.tc_ha
    tc = lut_tc[class_id]
    loss = np.where(class_id > 0, np.maximum(tc - C_PAD, 0) * CO2_PER_C, 0).astype("float32")
    return tc, loss


def run(a: AOI) -> dict:
    wc = rio.read(a.raw / "worldcover.tif")
    z = rio.read_named(a.out / "zones.tif")
    cid = classify(wc, z["kawasan_hutan"], z["lsd"])
    tc, loss = stocks(cid)
    rio.write(a.out / "class_id.tif", a, cid, dtype="uint8")
    rio.write(a.out / "carbon_tc_ha.tif", a, tc)
    rio.write(a.out / "co2_loss_t_ha.tif", a, loss)
    names = {c.code: c.id for c in class_table()}
    codes, counts = np.unique(cid, return_counts=True)
    return {names.get(int(k), "kendala"): round(float(n) * 0.04, 1) for k, n in zip(codes, counts, strict=True)}
