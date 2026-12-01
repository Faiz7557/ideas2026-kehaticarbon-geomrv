"use client";

import { Bar, BarChart, CartesianGrid, Legend, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useEffect, useRef, useState } from "react";
import { useLang, useT } from "@/components/ui/lang";
import { AiBrief } from "@/components/ui/ai-brief";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance, type ProvenanceKind } from "@/components/ui/provenance";
import { StatTile } from "@/components/ui/stat-tile";
import { api } from "@/lib/api";
import { formatNum, formatRp } from "@/lib/format";
import { useApi } from "@/lib/use-api";

type P = Record<string, number>;
interface Preset { key: string; params: P; note_id: string; note_en: string }
interface Out { params: P; result: { cash_per_well_rp: number; npv_cash_rp: number; npv_total_rp: number; payback_yr: number | null; breakeven_wells: number | null };
  tornado: { key: string; low_npv_rp: number; high_npv_rp: number }[]; provenance_by_param: Record<string, ProvenanceKind> }

const LABEL: Record<string, [string, string, string]> = {
  forest_ha_per_well: ["Luas hutan dihindari", "Forest avoided", "ha/sumur"], pnbp_rp_ha_yr: ["Tarif PNBP", "PNBP tariff", "Rp/ha/th"],
  permit_years: ["Sisa umur izin", "Permit years saved", "th"], rehab_rp_ha: ["Rehabilitasi", "Rehabilitation", "Rp/ha"],
  avoided_co2_t: ["Emisi dihindari", "Avoided emissions", "tCO₂/sumur"], carbon_price_rp_t: ["Harga karbon", "Carbon price", "Rp/t"],
  wells_per_year: ["Sumur ter-siting/th", "Sited wells/yr", "sumur"], capex_rp: ["CAPEX", "CAPEX", "Rp"], opex_rp_yr: ["OPEX", "OPEX", "Rp/th"],
};
const PRESET_NAME: Record<string, [string, string]> = { pilot_hutan: ["Pilot, hutan", "Pilot, forest"], phe_rendah: ["PHE rendah", "PHE low"], phe_dasar: ["PHE dasar", "PHE base"], phe_tinggi: ["PHE tinggi", "PHE high"] };

export function EconomicsPage() {
  const t = useT();
  const lang = useLang();
  const { data: pre } = useApi<{ presets: Preset[]; ranges: Record<string, [number, number]> }>("/v1/economics/presets");
  const [preset, setPreset] = useState("phe_dasar");
  const [p, setP] = useState<P | null>(null);
  const [out, setOut] = useState<Out | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    const base = pre?.presets.find((x) => x.key === preset)?.params;
    if (base) setP(base); // eslint-disable-line react-hooks/set-state-in-effect
  }, [pre, preset]);

  useEffect(() => {
    if (!p) return;
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => api<Out>("/v1/economics/compute", { method: "POST", json: { params: p } }).then(setOut).catch(() => null), 250);
  }, [p]);

  const r = out?.result;
  const note = pre?.presets.find((x) => x.key === preset);
  const bars = (out?.tornado ?? []).map((b) => ({ name: t(LABEL[b.key]?.[0] ?? b.key, LABEL[b.key]?.[1] ?? b.key), low: b.low_npv_rp / 1e9, high: b.high_npv_rp / 1e9 }));
  const base = (r?.npv_cash_rp ?? 0) / 1e9;
  return (
    <>
      <PageHeader question={t("Apakah platform ini layak secara ekonomi?", "Does the platform pay for itself?")}
        headline={r ? t(`NPV 5 tahun (arus kas saja) ${formatRp(r.npv_cash_rp, lang)}; titik impas ±${formatNum(r.breakeven_wells ?? 0, lang, 0)} sumur ter-siting per tahun.`,
          `5-year NPV (cash only) ${formatRp(r.npv_cash_rp, lang)}; break-even at about ${formatNum(r.breakeven_wells ?? 0, lang, 0)} sited wells per year.`) : "…"} />
      <div role="tablist" className="mb-4 inline-flex flex-wrap rounded-[10px] border border-line bg-panel p-1 text-[13px]">
        {Object.keys(PRESET_NAME).map((k) => (
          <button key={k} role="tab" aria-selected={preset === k} onClick={() => setPreset(k)} className={`rounded-[8px] px-3 py-1.5 ${preset === k ? "bg-ink text-white" : "text-ink-2"}`}>{t(...PRESET_NAME[k])}</button>
        ))}
      </div>
      <div className="mb-4"><AiBrief endpoint="/v1/ai/memo" body={p ? { preset, params: Object.fromEntries(Object.entries(p).filter(([k]) => k in LABEL)) } : null} /></div>
      {note?.note_id && <p className="mb-3 rounded-[10px] bg-plan-soft px-3 py-2 text-[13px] text-plan-ink">{t(note.note_id, note.note_en)}</p>}
      <div className="mb-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <StatTile label={t("Nilai kas per sumur", "Cash value per well")} value={r ? formatRp(r.cash_per_well_rp, lang) : "…"} tag="asumsi" meaning={t("PNBP + rehabilitasi dihindari", "Avoided PNBP + rehabilitation")} />
        <StatTile label={t("NPV 5 th (kas)", "5-yr NPV (cash)")} value={r ? formatRp(r.npv_cash_rp, lang) : "…"} tag="asumsi" />
        <StatTile label={t("NPV 5 th (kas + karbon)", "5-yr NPV (cash + carbon)")} value={r ? formatRp(r.npv_total_rp, lang) : "…"} tag="asumsi" meaning={t("Karbon hanya upside", "Carbon is upside only")} />
        <StatTile label="Payback" value={r ? (r.payback_yr === null ? t("Tidak tercapai", "Not reached") : `${formatNum(r.payback_yr, lang, 1)} ${t("th", "yr")}`) : "…"} tag="asumsi" />
      </div>
      <div className="grid gap-4 xl:grid-cols-[340px_minmax(0,1fr)]">
        <section className="space-y-3 rounded-[14px] border border-line bg-panel p-4" aria-label={t("Asumsi", "Assumptions")}>
          {p && Object.keys(LABEL).map((k) => {
            const [lo, hi] = pre?.ranges[k] ?? [0, p[k] * 2];
            return (
              <label key={k} className="block text-[12px] font-medium text-ink-3">
                <span className="flex items-center gap-2">{t(LABEL[k][0], LABEL[k][1])} <Provenance kind={out?.provenance_by_param[k] ?? "asumsi"} />
                  <span className="tabular ml-auto text-ink">{k.endsWith("_rp") || k.endsWith("rp_yr") || k.includes("rp_ha") || k.endsWith("_rp_t") ? formatRp(p[k], lang) : formatNum(p[k], lang, 1)}</span></span>
                <input type="range" min={lo} max={hi} step={(hi - lo) / 100} value={p[k]} onChange={(e) => setP({ ...p, [k]: Number(e.target.value) })} className="mt-1 w-full accent-[var(--accent)]" />
              </label>
            );
          })}
        </section>
        <section className="rounded-[14px] border border-line bg-panel p-4 xl:self-start">
          <h2 className="text-[15px] font-semibold text-ink">{t("Sensitivitas NPV kas (miliar Rp)", "Cash NPV sensitivity (Rp billion)")}</h2>
          <p className="mb-2 text-[12px] text-ink-3">{t("Satu parameter digeser ke batas bawah/atas, lainnya tetap di kasus terpilih (Gambar 2 paper). Garis hitam = kasus terpilih; garis merah putus = NPV 0.", "One parameter at its low/high bound, others held (paper Figure 2). Black line = selected case; dashed red line = NPV 0.")}</p>
          <div className="h-80">
            <ResponsiveContainer>
              <BarChart data={bars} layout="vertical" margin={{ left: 24, right: 16 }} barCategoryGap={8}>
                <CartesianGrid stroke="rgb(24 26 28 / .08)" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 12 }} tickFormatter={(v) => formatNum(v, lang, 0)} />
                <YAxis type="category" dataKey="name" width={140} tick={{ fontSize: 12 }} />
                <Tooltip formatter={(v) => formatRp(Number(v) * 1e9, lang)} />
                <ReferenceLine x={base} stroke="#17191C" />
                <ReferenceLine x={0} stroke="#C8372D" strokeDasharray="3 3" />
                <Bar dataKey="low" name={t("Batas bawah", "Low bound")} fill="#D9822B" />
                <Bar dataKey="high" name={t("Batas atas", "High bound")} fill="#2E6FB0" />
                <Legend verticalAlign="top" height={28} iconType="square" wrapperStyle={{ fontSize: 12 }} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>
    </>
  );
}
