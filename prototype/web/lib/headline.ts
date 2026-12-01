import { formatNum, formatRp, type Lang } from "./format";

export interface HeadlineInput {
  status: "ok" | "no_feasible_site";
  already_optimal: boolean;
  rejected_counts: Record<string, number>;
  reach_m: number;
  options: { label: string; well_debt_t: number; cost_rp: number; area_lsd_ha: number }[];
}

const REASON: Record<string, [string, string]> = {
  permukiman: ["permukiman", "settlement"],
  air: ["air", "water"],
  lainnya: ["lahan tak terklasifikasi", "unclassified land"],
  lereng: ["lereng > 15°", "slope > 15°"],
  luar_aoi: ["di luar AOI", "outside the AOI"],
  tanpa_akses: ["tanpa akses jalan", "no road access"],
};

/** Generated first sentence of the Siting page (Design Brief §2, App Flow §5). */
export function sitingHeadline(r: HeadlineInput, lang: Lang): string {
  const id = lang === "id";
  if (r.status === "no_feasible_site") {
    const parts = Object.entries(r.rejected_counts).filter(([, n]) => n > 0).sort((a, b) => b[1] - a[1]);
    const total = parts.reduce((s, [, n]) => s + n, 0);
    const list = parts.map(([k, n]) => `${formatNum(n, lang, 0)} ${(REASON[k] ?? [k, k])[id ? 0 : 1]}`).join(", ");
    const reach = formatNum(r.reach_m, lang, 0);
    return id
      ? `Tidak ada lokasi sah dalam ${reach} m. ${formatNum(total, lang, 0)} kandidat gugur: ${list}.`
      : `No valid site within ${reach} m. ${formatNum(total, lang, 0)} candidates rejected: ${list}.`;
  }
  const [k, a] = r.options;
  if (r.already_optimal || !a) {
    return id ? "Lokasi konvensional sudah yang termurah untuk target ini." : "The conventional site is already the cheapest for this target.";
  }
  const dCo2 = k.well_debt_t - a.well_debt_t;
  const pct = Math.round((dCo2 / k.well_debt_t) * 100);
  const dRp = formatRp(k.cost_rp - a.cost_rp, lang);
  const lsd = a.area_lsd_ha > 0.005
    ? (id ? `, menyentuh ${formatNum(a.area_lsd_ha, lang, 1)} ha LSD` : `, touching ${formatNum(a.area_lsd_ha, lang, 1)} ha of LSD`)
    : (id ? ", tanpa menyentuh LSD" : ", without touching LSD");
  if (dCo2 <= 0) {
    return id
      ? `Lokasi ${a.label} lebih murah ${dRp} dibanding lokasi konvensional, tetapi menambah ${formatNum(-dCo2, lang, 0)} tCO₂${lsd}.`
      : `Site ${a.label} is ${dRp} cheaper than the conventional site but adds ${formatNum(-dCo2, lang, 0)} tCO₂${lsd}.`;
  }
  const co2 = formatNum(dCo2, lang, 0);
  return id
    ? `Lokasi ${a.label} memangkas ${co2} tCO₂ (−${pct}% utang karbon sumur) dan ${dRp} dibanding lokasi konvensional${lsd}.`
    : `Site ${a.label} cuts ${co2} tCO₂ (−${pct}% of the well's carbon debt) and ${dRp} versus the conventional site${lsd}.`;
}
