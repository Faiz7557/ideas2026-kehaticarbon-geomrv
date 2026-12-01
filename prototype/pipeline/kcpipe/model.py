"""Step `model`: AGB v0 quantile regression forest vs ESA CCI v6 2022, spatial block CV gate (TRD §5.3).

The gate measures agreement with CCI, not field truth; the engine keeps using FRL classes in R1 (TRD §5.5).
"""

import json

import numpy as np
import rasterio
from quantile_forest import RandomForestQuantileRegressor
from rasterio.warp import Resampling, reproject
from rasterio.windows import from_bounds

from kcpipe import rio
from kcpipe.aoi import AOI

CCI = "/vsicurl/https://dap.ceda.ac.uk/neodc/esacci/biomass/data/agb/maps/v6.0/geotiff/2022/N00E110_ESACCI-BIOMASS-L4-AGB-MERGED-100m-2022-fv6.0.tif"
AGG = 5  # 20 m -> 100 m
QUANTILES = [0.05, 0.5, 0.95]
GATE_R2, GATE_COV = 0.6, 0.9
SEED = 2026
MAX_TRAIN = 8000


def spatial_block_folds(xy: np.ndarray, block_m: float = 2000, k: int = 5, seed: int = SEED) -> np.ndarray:
    """Fold id per sample; all samples of one block_m x block_m block share a fold."""
    bx = np.floor(xy[:, 0] / block_m).astype(np.int64)
    by = np.floor(xy[:, 1] / block_m).astype(np.int64)
    blocks, inv = np.unique(np.stack([bx, by], 1), axis=0, return_inverse=True)
    order = np.random.default_rng(seed).permutation(len(blocks))
    fold_of_block = np.empty(len(blocks), dtype=np.int64)
    fold_of_block[order] = np.arange(len(blocks)) % k
    return fold_of_block[inv.ravel()]


def coverage90(y: np.ndarray, p05: np.ndarray, p95: np.ndarray) -> float:
    return float(np.mean((y >= p05) & (y <= p95)))


def gate_passed(r2: float, cov: float) -> bool:
    return r2 >= GATE_R2 and cov >= GATE_COV


def metrics(y: np.ndarray, q: np.ndarray) -> dict:
    p05, p50, p95 = q[:, 0], q[:, 1], q[:, 2]
    ss_res = float(np.sum((y - p50) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    cov = coverage90(y, p05, p95)
    return {"r2": round(r2, 3), "rmse": round(float(np.sqrt(np.mean((y - p50) ** 2))), 2),
            "bias": round(float(np.mean(p50 - y)), 2), "coverage90": round(cov, 3), "passed": gate_passed(r2, cov)}


def _block_mean(arr: np.ndarray) -> np.ndarray:
    h, w = (arr.shape[-2] // AGG) * AGG, (arr.shape[-1] // AGG) * AGG
    a = arr[..., :h, :w].reshape(*arr.shape[:-2], h // AGG, AGG, w // AGG, AGG)
    with np.errstate(invalid="ignore"):
        return np.nanmean(np.nanmean(a, axis=-1), axis=-2)


def cci_on_grid(a: AOI, shape_100: tuple[int, int]) -> np.ndarray:
    prof = rio.profile(a)
    t20 = prof["transform"]
    dst_t = rasterio.Affine(t20.a * AGG, 0, t20.c, 0, t20.e * AGG, t20.f)
    lon0, lat0, lon1, lat1 = a.bbox
    with rasterio.open(CCI) as src:
        win = from_bounds(lon0 - 0.02, lat0 - 0.02, lon1 + 0.02, lat1 + 0.02, src.transform).round_offsets().round_lengths()
        data = src.read(1, window=win).astype("float32")
        src_t = src.window_transform(win)
        nodata = src.nodata
    if nodata is not None:
        data[data == nodata] = np.nan
    out = np.full(shape_100, np.nan, dtype="float32")
    reproject(data, out, src_transform=src_t, src_crs="EPSG:4326", dst_transform=dst_t, dst_crs=prof["crs"],
              resampling=Resampling.bilinear, src_nodata=np.nan, dst_nodata=np.nan)
    return out


def run(a: AOI) -> dict:
    feats = rio.read_named(a.out / "features_20m.tif")
    names = list(feats)
    x20 = np.stack([feats[n] for n in names])
    x100 = _block_mean(x20)
    y100 = cci_on_grid(a, x100.shape[1:])
    rows, cols = np.indices(y100.shape)
    xy = np.stack([cols.ravel() * 100.0, rows.ravel() * 100.0], 1)
    X = x100.reshape(len(names), -1).T
    y = y100.ravel()
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    X, y, xy = X[ok], y[ok], xy[ok]
    rng = np.random.default_rng(SEED)
    if len(y) > MAX_TRAIN:
        idx = rng.choice(len(y), MAX_TRAIN, replace=False)
        X, y, xy = X[idx], y[idx], xy[idx]

    folds = spatial_block_folds(xy)
    pred = np.zeros((len(y), 3), dtype="float32")
    for f in range(5):
        tr, te = folds != f, folds == f
        m = RandomForestQuantileRegressor(n_estimators=80, min_samples_leaf=5, random_state=SEED, n_jobs=-1).fit(X[tr], y[tr])
        pred[te] = m.predict(X[te], quantiles=QUANTILES)
    res = metrics(y, pred)

    model = RandomForestQuantileRegressor(n_estimators=80, min_samples_leaf=5, random_state=SEED, n_jobs=-1).fit(X, y)
    flat = x20.reshape(len(names), -1).T
    valid = np.all(np.isfinite(flat), axis=1)
    q = np.full((flat.shape[0], 3), np.nan, dtype="float32")
    vi = np.nonzero(valid)[0]
    for s in range(0, len(vi), 200_000):
        part = vi[s:s + 200_000]
        q[part] = model.predict(flat[part], quantiles=QUANTILES)
    shape = x20.shape[1:]
    p05, p50, p95 = (q[:, i].reshape(shape) for i in range(3))
    for k, v in {"p05": p05, "p50": p50, "p95": p95, "width": p95 - p05}.items():
        rio.write(a.out / f"agb_{k}.tif", a, v.astype("float32"))
    out = {**res, "n_samples": len(y), "model_version": "agb-qrf-v0", "method": "spatial_block_cv_2km_5fold vs ESA CCI",
           "reference": "ESA CCI v6 2022 (bukan plot lapangan)"}
    (a.out / "validation.json").write_text(json.dumps(out, indent=2))
    return out
