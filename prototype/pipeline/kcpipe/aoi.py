"""AOI config and the shared 20 m working grid (TRD §5.1)."""

from dataclasses import dataclass
from pathlib import Path

import yaml
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "aoi.yaml"
OUT = ROOT / "out"
CELL_M = 20


@dataclass(frozen=True)
class AOI:
    id: str
    name: str
    bbox: tuple[float, float, float, float]  # lon_min, lat_min, lon_max, lat_max
    scenario: str
    crs_work: int = 32749
    note: str = ""

    @property
    def out(self) -> Path:
        p = OUT / self.id
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def raw(self) -> Path:
        p = self.out / "raw"
        p.mkdir(parents=True, exist_ok=True)
        return p

    def utm_bounds(self) -> tuple[float, float, float, float]:
        """Bounding box in the working CRS, snapped outward to the 20 m grid."""
        t = Transformer.from_crs(4326, self.crs_work, always_xy=True)
        x0, y0, x1, y1 = self.bbox
        xs, ys = zip(*[t.transform(x, y) for x in (x0, x1) for y in (y0, y1)], strict=True)
        snap = lambda v, up: (int(v // CELL_M) + (1 if up and v % CELL_M else 0)) * CELL_M
        return snap(min(xs), False), snap(min(ys), False), snap(max(xs), True), snap(max(ys), True)

    def area_km2(self) -> float:
        x0, y0, x1, y1 = self.utm_bounds()
        return (x1 - x0) * (y1 - y0) / 1e6


def _raw() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def ids() -> list[str]:
    return list(_raw()["aois"])


def load(aoi_id: str) -> AOI:
    cfg = _raw()
    a = cfg["aois"][aoi_id]
    return AOI(aoi_id, a["name"], tuple(a["bbox"]), a["scenario"], a.get("crs_work", 32749), cfg.get("note", ""))
