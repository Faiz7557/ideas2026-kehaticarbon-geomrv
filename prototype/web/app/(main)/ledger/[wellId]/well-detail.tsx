"use client";

import { Area, AreaChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useState } from "react";
import { useLang, useMe, useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance } from "@/components/ui/provenance";
import { StatTile } from "@/components/ui/stat-tile";
import { StatusChip } from "@/components/ui/status-chip";
import { api } from "@/lib/api";
import { formatNum } from "@/lib/format";
import { useApi } from "@/lib/use-api";
import { WELL_STATUS } from "@/lib/status";

interface Ledger { land_t: number; diesel_t: number; removals_t: number; total_t: number; payback: Record<string, number>; payback_yr: number;
  curve: { year: number; debt_t: number; removal_t: number }[]; sites: { id: string; name: string; account: string; status: string; removal_p50_t: number }[] }
interface Well { id: string; name: string; status: string; aoi_id: string; restorasi_rasio: number; restorasi_laju: string; ledger: Ledger }

const NEXT: Record<string, string> = { planned: "drilling", drilling: "completed", completed: "restored" };

export function WellDetail({ wellId }: { wellId: string }) {
  const t = useT();
  const lang = useLang();
  const me = useMe();
  const { data: w, setData } = useApi<Well>(`/v1/wells/${wellId}`);
  const [busy, setBusy] = useState(false);
  const canEdit = me?.role === "perencana" || me?.role === "manajer" || me?.role === "admin";

  async function patch(body: Record<string, unknown>) {
    setBusy(true);
    try {
      setData(await api<Well>(`/v1/wells/${wellId}`, { method: "PATCH", json: body }));
    } finally {
      setBusy(false);
    }
  }
  if (!w) return <div className="h-96 animate-pulse rounded-[14px] bg-rail" aria-busy="true" />;
  const lg = w.ledger;
  const seg = (ratio: number, laju: string, id: string, en: string) => (
    <button key={id} type="button" disabled={!canEdit || busy} onClick={() => patch({ restorasi_rasio: ratio, restorasi_laju: laju })}
      aria-pressed={w.restorasi_rasio === ratio && w.restorasi_laju === laju}
      className={`rounded-[8px] px-3 py-1.5 text-[13px] ${w.restorasi_rasio === ratio && w.restorasi_laju === laju ? "bg-ink text-white" : "text-ink-2 hover:bg-rail"}`}>{t(id, en)}</button>
  );
  return (
    <>
      <PageHeader question={t(`Kapan utang karbon ${w.name} lunas?`, `When is ${w.name}'s carbon debt repaid?`)}
        headline={t(`Utang ${formatNum(lg.total_t, lang, 0)} tCO₂ lunas dalam ${formatNum(lg.payback_yr, lang, 1)} tahun dengan skenario restorasi terpilih.`,
          `A ${formatNum(lg.total_t, lang, 0)} tCO₂ debt is repaid in ${formatNum(lg.payback_yr, lang, 1)} years under the chosen restoration scenario.`)} />
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <StatusChip status={WELL_STATUS[w.status][0]} label={t(WELL_STATUS[w.status][1], WELL_STATUS[w.status][2])} />
        {canEdit && NEXT[w.status] && (
          <button type="button" disabled={busy} onClick={() => patch({ status: NEXT[w.status] })} className="h-9 rounded-[10px] bg-ink px-3 text-[13px] font-semibold text-white disabled:opacity-60">
            {t(`Ubah ke ${WELL_STATUS[NEXT[w.status]][1]}`, `Move to ${WELL_STATUS[NEXT[w.status]][2]}`)}
          </button>
        )}
        <Provenance kind="demo" />
      </div>
      <div className="mb-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <StatTile label={t("Karbon lahan", "Land carbon")} value={`${formatNum(lg.land_t, lang, 0)} t`} tag="estimasi" />
        <StatTile label={t("Solar rig", "Rig diesel")} value={`${formatNum(lg.diesel_t, lang, 0)} t`} tag="asumsi" />
        <StatTile label={t("Serapan restorasi wajib (P50)", "Mandatory restoration removal (P50)")} value={`${formatNum(lg.removals_t, lang, 0)} t`} tag="estimasi" />
        <StatTile label={t("Waktu lunas", "Payback")} value={`${formatNum(lg.payback_yr, lang, 1)} ${t("th", "yr")}`} tag="asumsi" />
      </div>
      <section className="rounded-[14px] border border-line bg-panel p-4">
        <div className="mb-3 flex flex-wrap items-center gap-2">
          <h2 className="mr-auto text-[15px] font-semibold text-ink">{t("Utang vs serapan kumulatif", "Debt vs cumulative removal")}</h2>
          <div role="group" className="inline-flex rounded-[10px] border border-line p-1">
            {seg(1, "alami", "1:1 · alami", "1:1 · natural")}{seg(1, "tanam", "1:1 · tanam", "1:1 · planted")}{seg(3, "tanam", "3:1 · tanam", "3:1 · planted")}
          </div>
        </div>
        <div className="h-72">
          <ResponsiveContainer>
            <AreaChart data={lg.curve} margin={{ left: 8, right: 8, top: 8 }}>
              <CartesianGrid stroke="rgb(24 26 28 / .08)" vertical={false} />
              <XAxis dataKey="year" tick={{ fontSize: 12 }} label={{ value: t("tahun", "year"), position: "insideBottomRight", offset: -4, fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => formatNum(v, lang, 0)} width={56} />
              <Tooltip formatter={(v) => `${formatNum(Number(v), lang, 0)} tCO₂`} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Area type="stepAfter" dataKey="debt_t" name={t("Utang karbon", "Carbon debt")} stroke="#C8372D" fill="#FBEAE7" strokeWidth={2} />
              <Area type="linear" dataKey="removal_t" name={t("Serapan kumulatif", "Cumulative removal")} stroke="#1E7F4C" fill="#E2F2E9" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <p className="mt-2 text-[12px] text-ink-3">{t("Laju serapan IPCC 2019 (alami 5,5; tanam 18,4 tCO₂/ha/th). Rekening sukarela tidak mengurangi utang ini.", "IPCC 2019 removal rates (natural 5.5; planted 18.4 tCO₂/ha/yr). Voluntary accounts never reduce this debt.")}</p>
      </section>
    </>
  );
}
