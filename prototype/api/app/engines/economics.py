"""Economics engine (TRD §6.4, paper Tabel IV–V and Gambar 2)."""

from dataclasses import asdict, dataclass, replace

from app.engines.units import annuity


@dataclass(frozen=True)
class EconParams:
    forest_ha_per_well: float  # A
    pnbp_rp_ha_yr: float  # tarif
    permit_years: float  # L
    rehab_rp_ha: float
    avoided_co2_t: float  # E
    carbon_price_rp_t: float  # p
    wells_per_year: float  # N
    capex_rp: float
    opex_rp_yr: float
    discount: float = 0.10
    horizon_yr: float = 5


@dataclass(frozen=True)
class EconResult:
    cash_per_well_rp: float
    carbon_per_well_rp: float
    npv_cash_rp: float
    npv_total_rp: float
    payback_yr: float | None
    breakeven_wells: float | None


@dataclass(frozen=True)
class TornadoBar:
    key: str
    low_npv_rp: float
    high_npv_rp: float


def compute(p: EconParams) -> EconResult:
    a_l = annuity(p.permit_years, p.discount)
    a_h = annuity(p.horizon_yr, p.discount)
    cash = p.forest_ha_per_well * p.pnbp_rp_ha_yr * a_l + p.forest_ha_per_well * p.rehab_rp_ha
    carbon = p.avoided_co2_t * p.carbon_price_rp_t
    net_cash = p.wells_per_year * cash - p.opex_rp_yr
    net_total = p.wells_per_year * (cash + carbon) - p.opex_rp_yr
    payback = p.capex_rp / net_cash if net_cash > 0 else None
    breakeven = (p.capex_rp / a_h + p.opex_rp_yr) / cash if cash > 0 else None
    return EconResult(
        cash_per_well_rp=cash,
        carbon_per_well_rp=carbon,
        npv_cash_rp=-p.capex_rp + net_cash * a_h,
        npv_total_rp=-p.capex_rp + net_total * a_h,
        payback_yr=payback,
        breakeven_wells=breakeven,
    )


def tornado(base: EconParams, ranges: dict[str, tuple[float, float]]) -> list[TornadoBar]:
    """Cash NPV with one parameter at its low/high bound, others at base; widest bar first."""
    def npv(key: str, value: float) -> float:
        return compute(replace(base, **{key: value})).npv_cash_rp

    bars = [TornadoBar(key, npv(key, lo), npv(key, hi)) for key, (lo, hi) in ranges.items()]
    return sorted(bars, key=lambda b: abs(b.high_npv_rp - b.low_npv_rp), reverse=True)


def params_from_dict(d: dict) -> EconParams:
    return EconParams(**{k: float(v) for k, v in d.items() if k in EconParams.__dataclass_fields__})


def to_dict(p: EconParams) -> dict:
    return asdict(p)


_JT, _M = 1e6, 1e9

PRESETS: dict[str, EconParams] = {
    "pilot_hutan": EconParams(1.5, 6.6 * _JT, 10, 25 * _JT, 707, 80_000, 10, 1.25 * _M, 0.70 * _M),
    "phe_rendah": EconParams(0.5, 2.2 * _JT, 5, 10 * _JT, 200, 40_000, 40, 3.0 * _M, 2.5 * _M),
    "phe_dasar": EconParams(1.5, 6.6 * _JT, 10, 25 * _JT, 707, 80_000, 80, 3.0 * _M, 2.5 * _M),
    # TRD §6.4 note: paper Tabel V "PHE, tinggi" only matches with the base PNBP tariff kept at Rp6.6 M/ha/yr
    # (with Rp26.4 M the cash NPV would be Rp487 B). The preset follows the paper; the UI says so.
    "phe_tinggi": EconParams(3.0, 6.6 * _JT, 20, 50 * _JT, 1200, 208_600, 160, 3.0 * _M, 2.5 * _M),
}

# Tornado bounds (TRD §6.4). OPEX runs 4.0 -> 1.5 B (low bound = higher cost).
TORNADO_RANGES: dict[str, tuple[float, float]] = {
    "pnbp_rp_ha_yr": (2.2 * _JT, 26.4 * _JT),
    "forest_ha_per_well": (0.5, 3.0),
    "wells_per_year": (40, 160),
    "rehab_rp_ha": (10 * _JT, 50 * _JT),
    "permit_years": (5, 20),
    "opex_rp_yr": (4.0 * _M, 1.5 * _M),
}

# Map ref.parameter econ_* keys to EconParams fields (seed 011).
PARAM_KEYS: dict[str, str] = {
    "econ_forest_ha_per_well": "forest_ha_per_well",
    "econ_pnbp_rp_ha_yr": "pnbp_rp_ha_yr",
    "econ_permit_years": "permit_years",
    "econ_rehab_rp_ha": "rehab_rp_ha",
    "econ_avoided_co2_t": "avoided_co2_t",
    "econ_carbon_price_rp_t": "carbon_price_rp_t",
    "econ_wells_per_year": "wells_per_year",
    "econ_capex_rp": "capex_rp",
    "econ_opex_rp_yr": "opex_rp_yr",
    "econ_discount": "discount",
    "econ_horizon_yr": "horizon_yr",
}
