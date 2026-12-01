"use client";

import Link from "next/link";
import { useLang, useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance } from "@/components/ui/provenance";
import { StatTile } from "@/components/ui/stat-tile";
import { StatusChip } from "@/components/ui/status-chip";
import { formatNum } from "@/lib/format";
import { WELL_STATUS } from "@/lib/status";
import { useApi } from "@/lib/use-api";

interface WellRow { id: string; aoi_id: string; name: string; status: string; land_t: number; diesel_t: number; removals_t: number; total_t: number; payback_yr: number }

export function LedgerPage() {
  const t = useT();
  const lang = useLang();
  const { data } = useApi<{ wells: WellRow[] }>("/v1/wells");
  const wells = data?.wells ?? [];
  const total = wells.reduce((s, w) => s + w.total_t, 0);
  const land = wells.reduce((s, w) => s + w.land_t, 0);
  const diesel = wells.reduce((s, w) => s + w.diesel_t, 0);
  return (
    <>
      <PageHeader
        question={t("Berapa utang karbon tiap sumur, dan kapan lunas?", "How large is each well's carbon debt, and when is it repaid?")}
        headline={wells.length ? t(`${wells.length} sumur menanggung ${formatNum(total, lang, 0)} tCO₂; karbon lahan ${formatNum(land / Math.max(diesel, 1), lang, 1)}× emisi solar rig.`,
          `${wells.length} wells carry ${formatNum(total, lang, 0)} tCO₂; land carbon is ${formatNum(land / Math.max(diesel, 1), lang, 1)}× rig diesel.`) : "…"}
      />
      <div className="mb-5 grid max-w-4xl gap-3 sm:grid-cols-3">
        <StatTile label={t("Utang karbon total", "Total carbon debt")} value={`${formatNum(total, lang, 0)} t`} tag="estimasi" />
        <StatTile label={t("Karbon lahan", "Land carbon")} value={`${formatNum(land, lang, 0)} t`} tag="estimasi" meaning={t("Kelas FRL KLHK × luas", "KLHK FRL classes × area")} />
        <StatTile label={t("Solar rig", "Rig diesel")} value={`${formatNum(diesel, lang, 0)} t`} tag="asumsi" meaning={t("4.000 L/hari × 20 hari", "4,000 L/day × 20 days")} />
      </div>
      <div className="overflow-x-auto rounded-[14px] border border-line bg-panel">
        <table className="tabular w-full min-w-[640px] text-[13px]">
          <thead className="text-left text-[12px] text-ink-3">
            <tr className="border-b border-line">
              <th className="p-3 font-medium">{t("Sumur", "Well")}</th><th className="p-3 font-medium">Status</th>
              <th className="p-3 text-right font-medium">{t("Lahan", "Land")} <Provenance kind="estimasi" /></th>
              <th className="p-3 text-right font-medium">{t("Solar", "Diesel")} <Provenance kind="asumsi" /></th>
              <th className="p-3 text-right font-medium">{t("Serapan wajib", "Mandatory removal")}</th>
              <th className="p-3 text-right font-medium">{t("Total (tCO₂)", "Total (tCO₂)")}</th>
              <th className="p-3 text-right font-medium">{t("Lunas", "Repaid in")}</th>
            </tr>
          </thead>
          <tbody>
            {wells.map((w) => (
              <tr key={w.id} className="border-b border-line last:border-0 hover:bg-panel-2">
                <td className="p-3"><Link className="font-semibold text-ink underline" href={`/ledger/${w.id}`}>{w.name}</Link> <span className="font-mono text-[11px] text-ink-3">{w.aoi_id}</span></td>
                <td className="p-3"><StatusChip status={WELL_STATUS[w.status][0]} label={t(WELL_STATUS[w.status][1], WELL_STATUS[w.status][2])} /></td>
                <td className="p-3 text-right">{formatNum(w.land_t, lang, 0)}</td>
                <td className="p-3 text-right">{formatNum(w.diesel_t, lang, 0)}</td>
                <td className="p-3 text-right">{w.removals_t ? `−${formatNum(w.removals_t, lang, 0)}` : "—"}</td>
                <td className="p-3 text-right font-semibold">{formatNum(w.total_t, lang, 0)}</td>
                <td className="p-3 text-right">{formatNum(w.payback_yr, lang, 1)} {t("th", "yr")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-2 text-[12px] text-ink-3">{t("Semua sumur di halaman ini adalah data Demo.", "All wells on this page are Demo data.")} <Provenance kind="demo" /></p>
    </>
  );
}
