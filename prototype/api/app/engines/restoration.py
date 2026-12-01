"""Restoration MRV rules (TRD §6.6): pass/fail, removal band, two accounts without double counting."""

from dataclasses import dataclass

BAND_LOW, BAND_HIGH = 0.6, 1.4  # Asumsi: +-40 % until plot-based intervals exist (R2)


@dataclass(frozen=True)
class Removal:
    p05: float
    p50: float
    p95: float


@dataclass(frozen=True)
class SiteState:
    account: str  # wajib | sukarela
    status: str  # planned | planted | monitoring | passed | failed | verified
    removal_p05_cum: float
    removal_p50_cum: float


def assess(density_per_ha: float, survival_pct: float, dmin: float = 625, dmax: float = 1100, smin: float = 75) -> bool:
    return dmin <= density_per_ha <= dmax and survival_pct >= smin


def annual_removal(area_ha: float, rate_t_ha_yr: float, survival_pct: float) -> Removal:
    p50 = area_ha * rate_t_ha_yr * survival_pct / 100
    return Removal(p05=p50 * BAND_LOW, p50=p50, p95=p50 * BAND_HIGH)


def offset_ready_t(sites: list[SiteState]) -> float:
    """Voluntary account only, verified only, lower bound (P5). Mandatory restoration is never an offset."""
    return sum(s.removal_p05_cum for s in sites if s.account == "sukarela" and s.status == "verified")


def ledger_removal_t(sites: list[SiteState]) -> float:
    """Mandatory account, passed sites, P50: reduces the linked well's debt D_w."""
    return sum(s.removal_p50_cum for s in sites if s.account == "wajib" and s.status == "passed")
