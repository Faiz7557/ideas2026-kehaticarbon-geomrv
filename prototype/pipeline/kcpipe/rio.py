"""Small raster I/O helpers on the shared 20 m grid."""

from pathlib import Path

import numpy as np
import rasterio
from odc.geo.geobox import GeoBox
from rasterio.transform import from_origin

from kcpipe.aoi import AOI, CELL_M


def geobox(a: AOI) -> GeoBox:
    x0, y0, x1, y1 = a.utm_bounds()
    return GeoBox.from_bbox((x0, y0, x1, y1), crs=f"EPSG:{a.crs_work}", resolution=CELL_M)


def profile(a: AOI, count: int = 1, dtype: str = "float32", nodata=None) -> dict:
    x0, y0, x1, y1 = a.utm_bounds()
    w, h = int((x1 - x0) / CELL_M), int((y1 - y0) / CELL_M)
    return {
        "driver": "GTiff", "width": w, "height": h, "count": count, "dtype": dtype, "nodata": nodata,
        "crs": f"EPSG:{a.crs_work}", "transform": from_origin(x0, y1, CELL_M, CELL_M),
        "compress": "deflate", "tiled": True, "blockxsize": 256, "blockysize": 256,
    }


def write(path: Path, a: AOI, arrays: np.ndarray | list[np.ndarray], names: list[str] | None = None,
          dtype: str = "float32", nodata=None) -> Path:
    stack = np.stack(arrays) if isinstance(arrays, list) else (arrays[None] if arrays.ndim == 2 else arrays)
    with rasterio.open(path, "w", **profile(a, stack.shape[0], dtype, nodata)) as dst:
        dst.write(stack.astype(dtype))
        if names:
            dst.descriptions = tuple(names)
    return path


def read(path: Path) -> np.ndarray:
    with rasterio.open(path) as src:
        arr = src.read()
    return arr[0] if arr.shape[0] == 1 else arr


def read_named(path: Path) -> dict[str, np.ndarray]:
    with rasterio.open(path) as src:
        return {name: src.read(i + 1) for i, name in enumerate(src.descriptions)}
