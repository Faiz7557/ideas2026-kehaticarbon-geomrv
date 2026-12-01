"use client";

import { useState } from "react";
import { useLang, useMe, useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance } from "@/components/ui/provenance";
import { StatTile } from "@/components/ui/stat-tile";
import { StatusChip } from "@/components/ui/status-chip";
import { ApiError } from "@/lib/api";
import { formatNum } from "@/lib/format";
import type { StatusKey } from "@/lib/status";
import { useApi } from "@/lib/use-api";

interface Site { id: string; name: string; account: "wajib" | "sukarela"; status: string; area_ha: number; planted_on: string; years: number;
  removal_p05_t: number; removal_p50_t: number; removal_p95_t: number; survival_pct: number | null; density_per_ha: number | null;
  events: { id: string; observed_on: string; method: string; density_per_ha: number; survival_pct: number; passed: boolean; evidence_url: string | null }[] }
interface Payload { sites: Site[]; offset_ready_t: number; thresholds: { density_min: number; density_max: number; survival_min: number } }

const ST: Record<string, [StatusKey, string, string]> = {
  planned: ["menunggu", "Rencana", "Planned"], planted: ["menunggu", "Ditanam", "Planted"], monitoring: ["pantau", "Dipantau", "Monitoring"],
  passed: ["lolos", "Lolos", "Passed"], failed: ["gagal", "Gagal", "Failed"], verified: ["terverifikasi", "Terverifikasi", "Verified"],
};

export function RestorationPage() {
  const t = useT();
  const lang = useLang();
  const me = useMe();
  const { data, reload } = useApi<Payload>("/v1/restoration/sites");
  const [msg, setMsg] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const sites = data?.sites ?? [];
  const mandatory = sites.filter((s) => s.account === "wajib" && s.status === "passed").reduce((x, s) => x + s.removal_p50_t, 0);

  async function post(url: string, body?: FormData) {
    setBusy(true);
    setMsg(null);
    try {
      const r = await fetch(`/api${url}`, { method: "POST", body, credentials: "same-origin" });
      const j = await r.json();
      if (!r.ok) throw new ApiError(r.status, j.error);
      reload();
    } catch (e) {
      setMsg(e instanceof ApiError ? t(e.body.message_id, e.body.message_en) : t("Gagal.", "Failed."));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <PageHeader question={t("Apakah restorasi berhasil, dan berapa yang siap jadi offset?", "Is restoration working, and how much is offset-ready?")}
        headline={data ? t(`Siap offset ${formatNum(data.offset_ready_t, lang, 0)} tCO₂ (batas bawah, rekening sukarela terverifikasi). Restorasi wajib mengurangi utang sumur ${formatNum(mandatory, lang, 0)} tCO₂ dan tidak pernah dijual sebagai offset.`,
          `Offset-ready ${formatNum(data.offset_ready_t, lang, 0)} tCO₂ (lower bound, verified voluntary account). Mandatory restoration reduces well debt by ${formatNum(mandatory, lang, 0)} tCO₂ and is never sold as offset.`) : "…"} />
      <div className="mb-5 grid max-w-4xl gap-3 sm:grid-cols-3">
        <StatTile label={t("Siap offset (batas bawah)", "Offset-ready (lower bound)")} value={`${formatNum(data?.offset_ready_t ?? 0, lang, 0)} t`} tag="estimasi" meaning={t("Σ P5 sukarela terverifikasi", "Σ P5 verified voluntary")} />
        <StatTile label={t("Pengurang utang sumur", "Well debt reduction")} value={`${formatNum(mandatory, lang, 0)} t`} tag="estimasi" meaning={t("Σ P50 wajib lolos", "Σ P50 mandatory passed")} />
        <StatTile label={t("Syarat lolos", "Pass rule")} value={data ? `${formatNum(data.thresholds.density_min, lang, 0)}–${formatNum(data.thresholds.density_max, lang, 0)}` : "…"} tag="fakta" meaning={t(`batang/ha dan tumbuh ≥ ${data?.thresholds.survival_min ?? 75}% (KLHK 2021)`, `stems/ha and survival ≥ ${data?.thresholds.survival_min ?? 75}% (KLHK 2021)`)} />
      </div>
      {msg && <p role="alert" className="mb-3 rounded-[10px] bg-act-soft px-3 py-2 text-[13px] text-act-ink">{msg}</p>}
      <div className="grid gap-3 lg:grid-cols-2">
        {sites.map((s) => (
          <article key={s.id} className="rounded-[14px] border border-line bg-panel p-4 text-[13px]">
            <header className="flex flex-wrap items-center gap-2">
              <h2 className="text-[15px] font-semibold text-ink">{s.name}</h2>
              <StatusChip status={ST[s.status][0]} label={t(ST[s.status][1], ST[s.status][2])} />
              <span className="rounded-full bg-rail px-2 text-[11px] font-medium text-ink-2">{s.account === "wajib" ? t("Rekening wajib", "Mandatory account") : t("Rekening sukarela", "Voluntary account")}</span>
              <span className="ml-auto"><Provenance kind="demo" /></span>
            </header>
            <dl className="tabular mt-3 grid grid-cols-3 gap-2">
              <div><dt className="text-ink-3">{t("Luas", "Area")}</dt><dd className="font-semibold">{formatNum(s.area_ha, lang, 1)} ha</dd></div>
              <div><dt className="text-ink-3">{t("Serapan P50", "Removal P50")}</dt><dd className="font-semibold">{formatNum(s.removal_p50_t, lang, 0)} t</dd></div>
              <div><dt className="text-ink-3">{t("Batas bawah (P5)", "Lower bound (P5)")}</dt><dd className="font-semibold">{formatNum(s.removal_p05_t, lang, 0)} t</dd></div>
            </dl>
            <p className="mt-2 text-[12px] text-ink-3">{t(`Ditanam ${s.planted_on}; pemantauan terakhir: ${s.density_per_ha ?? "—"} batang/ha, tumbuh ${s.survival_pct ?? "—"}%.`, `Planted ${s.planted_on}; latest monitoring: ${s.density_per_ha ?? "—"} stems/ha, ${s.survival_pct ?? "—"}% survival.`)}</p>
            {(me?.role === "hsse" || me?.role === "admin") && (
              <form className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4" onSubmit={(e) => { e.preventDefault(); post(`/v1/restoration/sites/${s.id}/events`, new FormData(e.currentTarget)); }}>
                <input name="observed_on" type="date" required defaultValue={new Date().toISOString().slice(0, 10)} className="h-9 rounded-[8px] border border-line-2 px-2" />
                <select name="method" className="h-9 rounded-[8px] border border-line-2 px-2"><option value="drone">drone</option><option value="plot">plot</option></select>
                <input name="density_per_ha" type="number" min={0} required placeholder={t("batang/ha", "stems/ha")} className="h-9 rounded-[8px] border border-line-2 px-2" />
                <input name="survival_pct" type="number" min={0} max={100} required placeholder={t("% tumbuh", "% survival")} className="h-9 rounded-[8px] border border-line-2 px-2" />
                <input name="file" type="file" accept=".csv,image/png,image/jpeg" className="col-span-2 text-[12px]" />
                <button disabled={busy} className="col-span-2 h-9 rounded-[8px] bg-ink font-semibold text-white disabled:opacity-60">{t("Catat pemantauan", "Record monitoring")}</button>
              </form>
            )}
            {(me?.role === "verifikator" || me?.role === "admin") && s.account === "sukarela" && s.status === "passed" && (
              <button type="button" disabled={busy} onClick={() => post(`/v1/restoration/sites/${s.id}/verify`)} className="mt-3 h-10 w-full rounded-[10px] bg-verified font-semibold text-white disabled:opacity-60">{t("Verifikasi untuk offset", "Verify for offset")}</button>
            )}
            {s.account === "wajib" && <p className="mt-2 text-[12px] text-ink-3">{t("Rekening wajib tidak bisa diverifikasi sebagai offset (tanpa hitung ganda).", "The mandatory account cannot be verified as an offset (no double counting).")}</p>}
          </article>
        ))}
      </div>
    </>
  );
}
