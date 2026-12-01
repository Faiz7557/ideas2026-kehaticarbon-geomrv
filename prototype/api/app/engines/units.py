"""Shared units and conversions (TRD §6)."""

CELL_HA = 0.04  # 20 m x 20 m raster cell
CO2_PER_C = 44 / 12  # tCO2 per tC


def annuity(n: float, r: float) -> float:
    """Present value of 1 per year for n years at rate r: (1 - (1+r)^-n) / r."""
    if r == 0:
        return float(n)
    return (1 - (1 + r) ** -n) / r
