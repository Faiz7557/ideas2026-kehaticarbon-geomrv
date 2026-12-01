"""Economic model of the paper (Bab 3.4 and Lampiran A). Single source for every Rupiah figure.

Run alone:  python economics.py   -> prints all results and asserts the numbers quoted in content.py.
Units: Rp juta (million) unless stated. Discount 10%, horizon 5 years.

Model (Persamaan 5-7 in the paper):
  V      = a * (tau * AF(r, L) + rho)          cash value avoided per sited well (PNBP PV + rehabilitation)
  V_c    = dE * p_c                             shadow value of avoided carbon per well
  NPV    = -I0 + sum_t (N * V - O) / (1 + r)^t
  N*     = (O + I0 / AF(r, 5)) / V              break-even number of sited wells per year
"""
import numpy as np

R = 0.10              # discount rate
H = 5                 # horizon, years
FX = 16_300           # Rp per USD
RIG_DAY_USD = 15_000  # 750 HP land rig at USD 20/HP/day (estimate)
RIG_DAY = RIG_DAY_USD * FX / 1e6   # Rp juta per rig-day = 244.5

# (low, base, high) ranges of the assumptions table. tau high 26.4 is the L2 class (4x L1); the high
# scenario keeps tau at L1 because L2 applies only to specific forest-area classes (tested in the tornado).
P = {
    "a":   (0.5, 1.5, 3.0),         # forest area avoided, ha per well
    "tau": (2.2, 6.6, 26.4),        # PNBP, Rp juta/ha/year
    "L":   (5, 10, 20),             # remaining permit years saved
    "rho": (10, 25, 50),            # rehabilitation/compensation, Rp juta/ha
    "dE":  (200, 707, 1200),        # avoided emissions, tCO2 per well
    "pc":  (0.040, 0.080, 0.2086),  # carbon shadow price, Rp juta/tCO2 (IDX Rp40-80 rb; ARR USD 12.8)
}
TAU_HIGH_SCEN = 6.6

# Platform cost (Rp juta), itemised. Totals equal the paper's assumptions table.
CAPEX_PILOT_ITEMS = [
    ("Pengukuran 60 plot SNI 7724 (Rp10 juta/plot)", 600),
    ("Drone pemetaan dan perangkat lunak fotogrametri", 126),
    ("Pengembangan platform (model, Smart Siting, Ledger, dasbor)", 500),
    ("Kontinjensi (±2%)", 24),
]
OPEX_PILOT_ITEMS = [
    ("Komputasi awan dan penyimpanan", 123),
    ("2 analis GIS/data (Rp175 juta/orang/tahun)", 350),
    ("Pengukuran ulang 20 plot per tahun", 200),
    ("Operasi drone (baterai, asuransi, perawatan)", 27),
]
CAPEX_PHE_ITEMS = [
    ("Perluasan jaringan plot ke 3 regional (120 plot)", 1200),
    ("3 set drone dan perangkat lunak", 378),
    ("Integrasi ke sistem perencanaan sumur dan keamanan TI", 1000),
    ("Pelatihan, SOP, dan manajemen perubahan", 422),
]
OPEX_PHE_ITEMS = [
    ("Komputasi awan dan penyimpanan (3 regional)", 370),
    ("6 analis GIS/data (3 tim × 2 orang)", 1050),
    ("Pengukuran ulang 60 plot per tahun", 600),
    ("Operasi drone 3 tim", 90),
    ("Citra resolusi tinggi untuk konfirmasi peringatan", 250),
    ("Pemeliharaan dan pembaruan perangkat lunak", 140),
]
SCALE = {  # name: (CAPEX, OPEX, wells low/base/high)
    "pilot": (sum(v for _, v in CAPEX_PILOT_ITEMS), sum(v for _, v in OPEX_PILOT_ITEMS), (5, 10, 20)),
    "phe":   (sum(v for _, v in CAPEX_PHE_ITEMS), sum(v for _, v in OPEX_PHE_ITEMS), (40, 80, 160)),
}
BASE = {k: P[k][1] for k in ("a", "tau", "L", "rho")}


# --------------------------------------------------------------------------- core
def af(r, n):
    """Annuity factor: PV of 1 per year for n years."""
    return (1 - (1 + r) ** -n) / r


def value_cash(a, tau, L, rho):
    return a * (tau * af(R, L) + rho)


def cashflows(I0, O, wells, v):
    """Year 0..H cash flows; wells is an int or a list of H yearly counts."""
    ws = wells if isinstance(wells, (list, tuple)) else [wells] * H
    return [-I0] + [n * v - O for n in ws]


def npv(cf, r=R):
    return sum(c / (1 + r) ** t for t, c in enumerate(cf))


def irr(cf):
    """Bisection on NPV(r) = 0; None if there is no root in (-0.99, 100)."""
    lo, hi = -0.99, 100.0
    if npv(cf, lo) * npv(cf, hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(cf, lo) * npv(cf, mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def payback(cf, discounted=False):
    """Years until cumulative (discounted) cash flow turns non-negative, linear within a year; None if never."""
    cum = 0.0
    for t, c in enumerate(cf):
        c = c / (1 + R) ** t if discounted else c
        if t > 0 and cum < 0 <= cum + c:
            return t - 1 + (-cum) / c
        cum += c
    return None


def breakeven(I0, O, v):
    return (O + I0 / af(R, H)) / v


def scenario(scale, level):
    """level 0 = low, 1 = base, 2 = high."""
    I0, O, wells = SCALE[scale]
    a, L, rho, dE, pc = (P[k][level] for k in ("a", "L", "rho", "dE", "pc"))
    tau = P["tau"][level] if level < 2 else TAU_HIGH_SCEN
    v, vc, n = value_cash(a, tau, L, rho), dE * pc, wells[level]
    cf, cfc = cashflows(I0, O, n, v), cashflows(I0, O, n, v + vc)
    return dict(v=v, vc=vc, n=n, net=n * v - O, cf=cf, npv=npv(cf), npv_c=npv(cfc), irr=irr(cf),
                irr_c=irr(cfc), pb=payback(cf), dpb=payback(cf, True),
                bcr=n * v * af(R, H) / (I0 + O * af(R, H)))


# --------------------------------------------------------------------------- analyses
def tornado():
    """One-at-a-time sensitivity of PHE base NPV (cash only), Rp miliar."""
    I0, O, (_, n, _) = SCALE["phe"]

    def run(n_=n, O_=O, **kw):
        return npv(cashflows(I0, O_, n_, value_cash(**{**BASE, **kw}))) / 1e3
    return [
        ("tau", run(tau=2.2), run(tau=26.4)),
        ("a", run(a=0.5), run(a=3.0)),
        ("n", run(n_=40), run(n_=160)),
        ("rho", run(rho=10), run(rho=50)),
        ("L", run(L=5), run(L=20)),
        ("O", run(O_=4000), run(O_=1500)),
    ]


def switching_values():
    """Value of each parameter at which PHE base NPV = 0, the others held at base."""
    I0, O, (_, n, _) = SCALE["phe"]
    need = (O + I0 / af(R, H)) / n
    a, tau, L, rho = BASE["a"], BASE["tau"], BASE["L"], BASE["rho"]
    return dict(V_perlu=need, a=need / (tau * af(R, L) + rho), n=breakeven(I0, O, value_cash(**BASE)),
                O=n * value_cash(**BASE) - I0 / af(R, H), tau=(need / a - rho) / af(R, L))


def phe_npv(**kw):
    """PHE base NPV (cash, Rp juta) with any of a, tau, L, rho, n, O, I0 overridden."""
    I0, O, (_, n, _) = SCALE["phe"]
    I0, O, n = kw.pop("I0", I0), kw.pop("O", O), kw.pop("n", n)
    return npv(cashflows(I0, O, n, value_cash(**{**BASE, **kw})))


def switch(name, lo, hi):
    """Bisection for the value of one parameter that makes PHE base NPV = 0; None if no root in [lo, hi]."""
    f = lambda x: phe_npv(**{name: x})
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(lo) * f(mid) <= 0 else (mid, hi)
    return (lo + hi) / 2


def ramp_up(wells=(20, 40, 60, 80, 80)):
    I0, O, _ = SCALE["phe"]
    cf = cashflows(I0, O, list(wells), value_cash(**BASE))
    return dict(wells=wells, cf=cf, npv=npv(cf), dpb=payback(cf, True), irr=irr(cf))


def standby_upside(hours=(0, 2, 4, 8, 24)):
    """PHE base if each sited well also avoids h hours of rig standby at the full day rate."""
    I0, O, (_, n, _) = SCALE["phe"]
    v = value_cash(**BASE)
    return [(h, h / 24 * RIG_DAY, npv(cashflows(I0, O, n, v + h / 24 * RIG_DAY)) / 1e3) for h in hours]


def unit_economics():
    out = {}
    v = value_cash(**BASE)
    for s in ("pilot", "phe"):
        I0, O, (_, n, _) = SCALE[s]
        ann = O + I0 / af(R, H)                  # annualised platform cost, Rp juta/year
        abated = n * P["dE"][1]                  # tCO2 avoided per year
        out[s] = dict(ann=ann, n=n, per_well=ann / n, per_well_hours=ann / n / RIG_DAY * 24,
                      value_ratio=v / (ann / n), cost_per_t=ann / abated * 1e6,
                      mac=(ann - n * v) / abated * 1e6, standby_days=ann / RIG_DAY, abated=abated)
    return out


def monte_carlo(n_iter=20_000, seed=42, tau_max=None):
    """Joint uncertainty at PHE scale, cash only; triangular(low, base, high) on every range.
    tau_max caps the PNBP tariff (e.g. 6.6 = class L1 only)."""
    rng = np.random.default_rng(seed)
    a, L, rho = (rng.triangular(*P[k], n_iter) for k in ("a", "L", "rho"))
    lo_t, mode_t, hi_t = P["tau"]
    tau = rng.triangular(lo_t, mode_t, tau_max or hi_t, n_iter)
    n = rng.triangular(40, 80, 160, n_iter)
    O = rng.triangular(1500, SCALE["phe"][1], 4000, n_iter)
    v = a * (tau * (1 - (1 + R) ** -L) / R + rho)
    res = (-SCALE["phe"][0] + (n * v - O) * af(R, H)) / 1e3
    return dict(p_pos=(res > 0).mean(), p10=np.percentile(res, 10), p50=np.percentile(res, 50),
                p90=np.percentile(res, 90), mean=res.mean(), n_iter=n_iter)


# Optional commercial scenario: licence to other onshore KKKS after TRL 7 (year 3 onwards).
LIC = dict(price=60, var_cost=15, fixed=500, wells=(0, 0, 20, 40, 60))   # Rp juta; wells in years 1..5


def licensing():
    cf = [0] + [w * (LIC["price"] - LIC["var_cost"]) - (LIC["fixed"] if w else 0) for w in LIC["wells"]]
    return dict(cf=cf, npv=npv(cf), rev=[w * LIC["price"] for w in LIC["wells"]])


# --------------------------------------------------------------------------- formatting (Indonesian)
def num(x, d=1):
    s = f"{abs(x):,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return ("−" if round(x, d) < 0 else "") + s


def M(x_juta, d=2):
    """Rp juta -> Rp miliar string."""
    return num(x_juta / 1e3, d)


# --------------------------------------------------------------------------- self-check
def check():
    """Every Rupiah number quoted in the paper body must come out of this model."""
    def near(x, y, tol=0.051):
        assert abs(x - y) <= tol, (x, y)
    pb, ph = scenario("pilot", 1), scenario("phe", 1)
    assert SCALE["pilot"][:2] == (1250, 700) and SCALE["phe"][:2] == (3000, 2500)
    near(value_cash(1.5, 6.6, 10, 0), 60.8); near(ph["v"], 98.3); near(ph["vc"], 56.6)
    near(pb["npv"] / 1e3, -0.18, 0.006); near(pb["npv_c"] / 1e3, 1.97, 0.006); near(pb["pb"], 4.4)
    near(ph["npv"] / 1e3, 17.3); near(ph["npv_c"] / 1e3, 34.5); near(ph["pb"], 0.6)
    lo, hi = scenario("phe", 0), scenario("phe", 2)
    near(lo["v"], 9.2); near(lo["npv"] / 1e3, -11.1); near(lo["npv_c"] / 1e3, -9.9)
    near(hi["v"], 318.6); near(hi["npv"] / 1e3, 180.7, 0.11); near(hi["npv_c"] / 1e3, 332.6, 0.11)
    near(breakeven(*SCALE["phe"][:2], ph["v"]), 33.5); near(breakeven(*SCALE["pilot"][:2], pb["v"]), 10.5)
    ue = unit_economics()
    near(ue["phe"]["per_well"], 41.1); near(ue["phe"]["per_well_hours"], 4.0, 0.1)
    near(ue["pilot"]["standby_days"], 4.2)
    import figures
    for (_, lo_, hi_), (_, flo, fhi) in zip(tornado(), figures.TORNADO):
        near(lo_, flo); near(hi_, fhi)


if __name__ == "__main__":
    check()
    for s in ("pilot", "phe"):
        for lv, nm in enumerate(("rendah", "dasar", "tinggi")):
            x = scenario(s, lv)
            print(f"{s:5} {nm:6} V={x['v']:7.1f} Vc={x['vc']:6.1f} N={x['n']:3} net={x['net']:8.0f} "
                  f"NPV={x['npv']/1e3:7.2f} NPVc={x['npv_c']/1e3:7.2f} IRR={x['irr']} IRRc={x['irr_c']} "
                  f"PB={x['pb']} DPB={x['dpb']} BCR={x['bcr']:.2f}")
    print("tornado", [(k, round(a, 2), round(b, 2)) for k, a, b in tornado()])
    print("switch", switching_values())
    print("ramp", ramp_up())
    print("standby", standby_upside())
    print("unit", unit_economics())
    print("mc", monte_carlo())
    print("lic", licensing())
    print("economics ok")
