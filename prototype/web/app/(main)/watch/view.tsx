"use client";

import { useMemo, useState } from "react";
import { GeoMap, type MapFeature } from "@/components/map";
import { useLang, useMe, useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance } from "@/components/ui/provenance";
import { StatusChip } from "@/components/ui/status-chip";
import { api, ApiError } from "@/lib/api";
import { daysLeft, formatNum, formatRp } from "@/lib/format";
import type { StatusKey } from "@/lib/status";
import { useApi } from "@/lib/use-api";

interface Alert { id: string; aoi_id: string; well_name: string | null; severity: "pelanggaran" | "perlu_cek" | "pantau"; status: string; area_ha: number;
  area_outside_ha: number; area_outside_forest_ha: number; pnbp_exposure_rp: number; triage_due: string | null; provenance: "demo" | "estimasi";
  geom: GeoJSON.MultiPolygon; permit: GeoJSON.MultiPolygon | null; resolution_note: string | null }

const SEV: Record<string, StatusKey> = { pelanggaran: "pelanggaran", perlu_cek: "perlu_cek", pantau: "pantau" };
const NEXT: Record<string, { to: string; id: string; en: string; note?: boolean }[]> = {
  new: [{ to: "triaged", id: "Triase", en: "Triage" }, { to: "false_positive", id: "Bukan pembukaan lahan", en: "False positive", note: true }],
  triaged: [{ to: "confirmed", id: "Konfirmasi pelanggaran", en: "Confirm breach" }, { to: "false_positive", id: "Bukan pembukaan lahan", en: "False positive", note: true }],
  confirmed: [{ to: "resolved", id: "Tandai selesai", en: "Mark resolved", note: true }],
};
const STATUS_WORD: Record<string, [string, string]> = { new: ["Baru", "New"], triaged: ["Ditriase", "Triaged"], confirmed: ["Terkonfirmasi", "Confirmed"], resolved: ["Selesai", "Resolved"], false_positive: ["Positif palsu", "False positive"] };

export function WatchPage() {
  const t = useT();
  const lang = useLang();
  const me = useMe();
  const { data, reload } = useApi<{ alerts: Alert[] }>("/v1/alerts");
  const [sel, setSel] = useState<string | null>(null);
  const [note, setNote] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  const alerts = useMemo(() => data?.alerts ?? [], [data]);
  const a = alerts.find((x) => x.id === sel) ?? alerts[0];
  const breaches = alerts.filter((x) => x.severity === "pelanggaran" && !["resolved", "false_positive"].includes(x.status));
  const isHsse = me?.role === "hsse" || me?.role === "admin";

  async function act(fn: () => Promise<unknown>) {
    setMsg(null);
    try {
      await fn();
      setNote("");
      reload();
    } catch (e) {
      setMsg(e instanceof ApiError ? t(e.body.message_id, e.body.message_en) : t("Gagal.", "Failed."));
    }
  }

  const features: MapFeature[] = a ? [
    ...(a.permit ? [{ id: "permit", kind: "permit" as const, color: "#17191C", geojson: a.permit }] : []),
    { id: a.id, kind: "alert", color: a.severity === "pelanggaran" ? "#C8372D" : a.severity === "perlu_cek" ? "#B86E00" : "#2F62C9", geojson: a.geom },
  ] : [];
  const coords = a ? [...a.geom.coordinates.flat(2), ...(a.permit?.coordinates.flat(2) ?? [])] as number[][] : [];
  const bbox: [number, number, number, number] = coords.length
    ? [Math.min(...coords.map((c) => c[0])) - 0.003, Math.min(...coords.map((c) => c[1])) - 0.003, Math.max(...coords.map((c) => c[0])) + 0.003, Math.max(...coords.map((c) => c[1])) + 0.003]
    : [111.45, -7.2, 111.65, -7.02];

  return (
    <>
      <PageHeader question={t("Apakah pembukaan lahan tetap di dalam izin?", "Is land clearing staying inside the permit?")}
        headline={breaches.length ? t(`${breaches.length} pelanggaran aktif; eksposur PNBP ${formatRp(breaches.reduce((s, x) => s + x.pnbp_exposure_rp, 0), lang)} per tahun.`, `${breaches.length} active breaches; PNBP exposure ${formatRp(breaches.reduce((s, x) => s + x.pnbp_exposure_rp, 0), lang)} per year.`)
          : t("Belum ada pembukaan lahan di luar izin pada 60 hari terakhir.", "No clearing outside permits in the last 60 days.")} />
      <div className="mb-4 flex flex-wrap items-center gap-2">
        {isHsse && <button type="button" onClick={() => act(() => api("/v1/alerts/simulate", { method: "POST", json: {} }))} className="h-10 rounded-[10px] bg-ink px-4 text-[13px] font-semibold text-white">{t("Simulasikan pelanggaran (Demo)", "Simulate a breach (Demo)")}</button>}
        {msg && <span role="alert" className="text-[13px] text-act-ink">{msg}</span>}
      </div>
      <div className="grid gap-4 xl:grid-cols-[360px_minmax(0,1fr)]">
        <ul className="space-y-2">
          {alerts.map((x) => (
            <li key={x.id}>
              <button type="button" onClick={() => setSel(x.id)} aria-current={a?.id === x.id || undefined}
                className={`w-full rounded-[14px] border bg-panel p-3 text-left ${a?.id === x.id ? "border-accent" : "border-line"}`}>
                <div className="flex flex-wrap items-center gap-2"><StatusChip status={SEV[x.severity]} /><span className="text-[13px] font-semibold text-ink">{x.well_name ?? x.aoi_id}</span>
                  <span className="ml-auto text-[12px] text-ink-3">{t(...STATUS_WORD[x.status])}</span></div>
                <div className="tabular mt-1 text-[12px] text-ink-2">{formatNum(x.area_ha, lang, 2)} ha · {t("di luar izin", "outside permit")} {formatNum(x.area_outside_ha, lang, 2)} ha
                  {x.triage_due && ` · ${t("triase", "triage")} ${formatNum(daysLeft(x.triage_due), lang, 0)} ${t("hari lagi", "days left")}`}</div>
              </button>
            </li>
          ))}
        </ul>
        {a && (
          <section className="space-y-3">
            <div className="h-[380px] overflow-hidden rounded-[14px] border border-line"><GeoMap bbox={bbox} features={features} /></div>
            <div className="rounded-[14px] border border-line bg-panel p-4 text-[13px]">
              <dl className="tabular grid grid-cols-2 gap-2 sm:grid-cols-4">
                <div><dt className="text-ink-3">{t("Di luar izin, di hutan", "Outside permit, in forest")}</dt><dd className="font-semibold">{formatNum(a.area_outside_forest_ha, lang, 2)} ha</dd></div>
                <div><dt className="text-ink-3">{t("Eksposur PNBP/th", "PNBP exposure/yr")}</dt><dd className="flex items-center gap-1 font-semibold">{formatRp(a.pnbp_exposure_rp, lang)} <Provenance kind="estimasi" /></dd></div>
                <div><dt className="text-ink-3">{t("Sumber", "Source")}</dt><dd><Provenance kind={a.provenance} /></dd></div>
                <div><dt className="text-ink-3">Status</dt><dd>{t(...STATUS_WORD[a.status])}</dd></div>
              </dl>
              {isHsse && NEXT[a.status] && (
                <div className="mt-3 space-y-2">
                  <textarea value={note} onChange={(e) => setNote(e.target.value)} rows={2} placeholder={t("Catatan (wajib untuk positif palsu / selesai)", "Note (required for false positive / resolved)")} className="block w-full rounded-[10px] border border-line-2 p-2" />
                  <div className="flex flex-wrap gap-2">
                    {NEXT[a.status].map((n, i) => (
                      <button key={n.to} type="button" onClick={() => act(() => api(`/v1/alerts/${a.id}/transition`, { method: "POST", json: { to: n.to, note: note || null } }))}
                        className={i === 0 ? "h-10 rounded-[10px] bg-ink px-4 font-semibold text-white" : "h-10 px-3 font-medium text-ink-2 underline"}>{t(n.id, n.en)}</button>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </section>
        )}
      </div>
    </>
  );
}
