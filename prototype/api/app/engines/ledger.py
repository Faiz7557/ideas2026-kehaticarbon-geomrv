"""Well Carbon Ledger (paper Persamaan 4, TRD §6.3).

D_w = sum_k A_k (C_k - C_pad) 44/12 + V t EF ;  T = D_w / (A_r s), A_r = ratio x opened area.
"""

import math
from dataclasses import dataclass

from app.engines.units import CO2_PER_C


@dataclass(frozen=True)
class LedgerResult:
    land_t: float
    diesel_t: float
    total_t: float  # after removals already credited (mandatory account, P50)
    payback: dict[str, float]  # "1:1_alami", "1:1_tanam", "3:1_tanam" (years)
    curve: list[tuple[int, float, float]]  # (year, debt, cumulative removal) for the chosen ratio/rate


# Standard scenarios shown next to the chosen one (TRD §6.3 table; rates from ref.parameter).
SCENARIOS = {"1:1_alami": (1.0, "alami"), "1:1_tanam": (1.0, "tanam"), "3:1_tanam": (3.0, "tanam")}


def land_carbon_t(area_by_class_ha: dict[str, float], tc_ha: dict[str, float], c_pad: float) -> float:
    missing = set(area_by_class_ha) - set(tc_ha)
    if missing:
        raise KeyError(f"no carbon stock for classes: {sorted(missing)}")
    return sum(a * (tc_ha[k] - c_pad) * CO2_PER_C for k, a in area_by_class_ha.items())


def diesel_t(l_per_day: float, days: float, ef_t_per_l: float) -> float:
    return l_per_day * days * ef_t_per_l


def payback_years(debt_t: float, opened_ha: float, ratio: float, rate_t_ha_yr: float) -> float:
    if rate_t_ha_yr <= 0 or ratio <= 0 or opened_ha <= 0:
        raise ValueError("ratio, opened area and removal rate must be > 0")
    return max(debt_t, 0.0) / (ratio * opened_ha * rate_t_ha_yr)


def well_ledger(
    area_by_class_ha: dict[str, float],
    tc_ha: dict[str, float],
    c_pad: float,
    l_per_day: float,
    days: float,
    ef: float,
    ratio: float,
    rate: float,
    removals_t: float = 0.0,
    rates: dict[str, float] | None = None,
) -> LedgerResult:
    """`rates` maps 'alami'/'tanam' to tCO2/ha/yr for the standard scenarios (defaults: TRD §6.1 seed values)."""
    land = land_carbon_t(area_by_class_ha, tc_ha, c_pad)
    diesel = diesel_t(l_per_day, days, ef)
    total = land + diesel - removals_t
    opened = sum(area_by_class_ha.values())
    rates = rates or {"alami": 5.5, "tanam": 18.4}
    payback = {key: payback_years(land + diesel, opened, r, rates[kind]) for key, (r, kind) in SCENARIOS.items()}

    years = math.ceil(payback_years(total, opened, ratio, rate)) if total > 0 else 0
    yearly = ratio * opened * rate
    curve = [(y, total, yearly * y) for y in range(0, max(years, 1) + 1)]
    return LedgerResult(land_t=land, diesel_t=diesel, total_t=total, payback=payback, curve=curve)
