"""Facts for the AI writer, assembled from stored runs and the engine only (never from the request body)."""

from dataclasses import asdict

from app.engines import economics as eco


def _rp(v: float, lang: str) -> str:
    a = abs(v)
    sign = "−" if v < 0 else ""
    for lim, id_, en in ((1e12, "triliun", "T"), (1e9, "miliar", "B"), (1e6, "juta", "M")):
        if a >= lim:
            n = f"{a / lim:.1f}".rstrip("0").rstrip(".")
            return f"{sign}Rp{n.replace('.', ',')} {id_}" if lang == "id" else f"{sign}Rp {n} {en}"
    return f"{sign}Rp{a:,.0f}".replace(",", ".") if lang == "id" else f"{sign}Rp {a:,.0f}"


def _n(v: float, lang: str, d: int = 0) -> str:
    s = f"{v:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") if lang == "id" else s


def siting_facts(run: dict, lang: str) -> dict:
    opts = run["options"]
    k = opts[0] if opts else None
    a = opts[1] if len(opts) > 1 else None
    f = {"target": run["target_id"], "status": run["status"], "already_optimal": run["already_optimal"]}
    if k and a:
        d = a["delta_vs_conventional"]
        f.update(k_debt_t=_n(k["well_debt_t"], lang), a_label=a["label"], a_debt_t=_n(a["well_debt_t"], lang), co2_t=_n(d["co2_t"], lang),
                 debt_pct=_n(d["debt_pct"] * 100, lang), cost_rp=_rp(d["cost_rp"], lang), a_lsd_ha=_n(a["area_lsd_ha"], lang, 1),
                 a_forest_ha=_n(a["area_forest_ha"], lang, 1), a_road_m=_n(a["road_length_m"], lang))
    return f


def memo_facts(p: eco.EconParams, lang: str) -> dict:
    r = eco.compute(p)
    return {"npv_cash": _rp(r.npv_cash_rp, lang), "npv_total": _rp(r.npv_total_rp, lang), "cash_per_well": _rp(r.cash_per_well_rp, lang),
            "breakeven": _n(r.breakeven_wells or 0, lang), "payback": _n(r.payback_yr, lang, 1) if r.payback_yr is not None else None,
            "wells": _n(p.wells_per_year, lang), "params": asdict(p)}


def template(kind: str, f: dict, lang: str) -> str:
    id_ = lang == "id"
    if kind == "siting":
        if f["status"] == "no_feasible_site":
            return "Tidak ada lokasi sah dalam radius jangkauan untuk target ini." if id_ else "No valid site lies within reach of this target."
        if f["already_optimal"] or "co2_t" not in f:
            return "Lokasi konvensional sudah yang termurah untuk target ini." if id_ else "The conventional site is already the cheapest for this target."
        if id_:
            return (f"Untuk target {f['target']}, lokasi {f['a_label']} memangkas utang karbon sumur sebesar {f['co2_t']} tCO₂ ({f['debt_pct']}%) "
                    f"dibanding lokasi konvensional, dari {f['k_debt_t']} menjadi {f['a_debt_t']} tCO₂. Biaya lokasi turun {f['cost_rp']}. "
                    f"Lokasi ini menyentuh {f['a_forest_ha']} ha kawasan hutan dan {f['a_lsd_ha']} ha LSD, dengan jalan akses baru {f['a_road_m']} m.")
        return (f"For target {f['target']}, site {f['a_label']} cuts the well's carbon debt by {f['co2_t']} tCO₂ ({f['debt_pct']}%) versus the conventional "
                f"site, from {f['k_debt_t']} to {f['a_debt_t']} tCO₂. Site cost falls by {f['cost_rp']}. It touches {f['a_forest_ha']} ha of forest area "
                f"and {f['a_lsd_ha']} ha of LSD, with a new access road of {f['a_road_m']} m.")
    pay = f["payback"]
    if id_:
        return (f"Pada {f['wells']} sumur ter-siting per tahun, nilai kas per sumur {f['cash_per_well']} dan NPV lima tahun arus kas saja {f['npv_cash']}. "
                f"Titik impas tercapai pada sekitar {f['breakeven']} sumur per tahun" + (f", dengan payback {pay} tahun." if pay else "; payback tidak tercapai.")
                + f" Nilai bayangan karbon menaikkan NPV menjadi {f['npv_total']}, tetapi diperlakukan sebagai upside.")
    return (f"At {f['wells']} sited wells per year, cash value per well is {f['cash_per_well']} and the five-year cash-only NPV is {f['npv_cash']}. "
            f"Break-even is about {f['breakeven']} wells per year" + (f", with a {pay}-year payback." if pay else "; payback is not reached.")
            + f" The shadow carbon value lifts NPV to {f['npv_total']}, treated as upside only.")
