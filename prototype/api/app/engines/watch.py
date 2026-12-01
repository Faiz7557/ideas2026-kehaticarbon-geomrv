"""Footprint Watch alert classification (TRD §6.5). Geometries are in a metric CRS (EPSG:32749)."""

from dataclasses import dataclass

from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

M2_PER_HA = 10_000
MIN_BREACH_HA = 0.1
TRIAGE_DAYS = {"pelanggaran": 7, "perlu_cek": 14, "pantau": None}


@dataclass(frozen=True)
class AlertClass:
    inside_permit: bool
    area_ha: float
    area_outside_ha: float
    area_outside_forest_ha: float
    severity: str  # pelanggaran | perlu_cek | pantau
    pnbp_exposure_rp: float  # Estimasi, per year
    triage_days: int | None


def classify_alert(
    alert: BaseGeometry,
    permits: list[BaseGeometry],
    forest: list[BaseGeometry],
    tariff_rp_ha_yr: float,
    multiplier: float,
) -> AlertClass:
    permit_u = unary_union(permits) if permits else None
    outside = alert.difference(permit_u) if permit_u is not None else alert
    outside_forest = outside.intersection(unary_union(forest)) if forest else outside.difference(outside)

    area = alert.area / M2_PER_HA
    out_ha = outside.area / M2_PER_HA
    out_forest_ha = outside_forest.area / M2_PER_HA

    if out_ha <= 1e-9:
        severity = "pantau"
    elif out_forest_ha >= MIN_BREACH_HA:
        severity = "pelanggaran"
    else:
        severity = "perlu_cek"

    exposure = out_forest_ha * tariff_rp_ha_yr * multiplier if severity == "pelanggaran" else 0.0
    return AlertClass(
        inside_permit=severity == "pantau",
        area_ha=area,
        area_outside_ha=out_ha,
        area_outside_forest_ha=out_forest_ha,
        severity=severity,
        pnbp_exposure_rp=exposure,
        triage_days=TRIAGE_DAYS[severity],
    )
