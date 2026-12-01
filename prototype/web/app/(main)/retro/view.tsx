"use client";

import { useMemo } from "react";
import { GeoMap, type MapFeature } from "@/components/map";
import { useLang, useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance } from "@/components/ui/provenance";
import { StatTile } from "@/components/ui/stat-tile";
import { formatNum, formatRp } from "@/lib/format";
import type { RunOption } from "@/lib/siting/client";
import { useApi } from "@/lib/use-api";

interface Retro { run_id: string; target_id: string; aoi_id: string; actual: RunOption; optimized: RunOption; delta: { co2_t: number; debt_pct: number; cost_rp: number; area_lsd_ha: number }; label: string }

export function RetroPage() {
  const t = useT();
  const lang = useLang();
  const { data: r, error } = useApi<Retro>("/v1/retro");
  const features = useMemo<MapFeature[]>(() => !r ? [] : [
    { id: "actual", kind: "pad", color: "#5A5D63", geojson: r.actual.pad, label: t("Aktual", "Actual") },
    { id: "opt", kind: "pad", color: "#4B3FC1", geojson: r.optimized.pad, label: t("Teroptimasi", "Optimised") },
    ...(r.optimized.road ? [{ id: "road", kind: "road" as const, color: "#4B3FC1", geojson: r.optimized.road }] : []),
  ], [r]); // eslint-disable-line react-hooks/exhaustive-deps
  if (error) return <p className="text-[13px] text-ink-3">{t("Run retrospektif belum tersedia.", "The retrospective run is not available yet.")}</p>;
  if (!r) return <div className="h-96 animate-pulse rounded-[14px] bg-rail" aria-busy="true" />;
  const pts = [...r.actual.pad.coordinates[0], ...r.optimized.pad.coordinates[0]];
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  const bbox: [number, number, number, number] = [Math.min(...xs) - 0.006, Math.min(...ys) - 0.006, Math.max(...xs) + 0.006, Math.max(...ys) + 0.006];
  return (
    <>
      <PageHeader question={t("Seandainya platform ini dipakai di Fase 0, apa bedanya?", "Had the platform been used in Phase 0, what would have changed?")}
        headline={t(`Lokasi teroptimasi menghindari ${formatNum(r.delta.area_lsd_ha, lang, 1)} ha LSD, menghemat ${formatRp(r.delta.cost_rp, lang)}, ${r.delta.co2_t >= 0 ? `dan memangkas ${formatNum(r.delta.co2_t, lang, 0)} tCO₂` : `walau utang karbon naik ${formatNum(-r.delta.co2_t, lang, 0)} tCO₂`}.`,
          `The optimised site avoids ${formatNum(r.delta.area_lsd_ha, lang, 1)} ha of LSD, saves ${formatRp(r.delta.cost_rp, lang)}, ${r.delta.co2_t >= 0 ? `and cuts ${formatNum(r.delta.co2_t, lang, 0)} tCO₂` : `although carbon debt rises by ${formatNum(-r.delta.co2_t, lang, 0)} tCO₂`}.`)} />
      <p className="mb-4 flex items-center gap-2 text-[13px] text-ink-2"><Provenance kind="demo" /> {r.label}</p>
      <div className="mb-5 grid gap-3 sm:grid-cols-3">
        <StatTile label={t("LSD dihindari", "LSD avoided")} value={`${formatNum(r.delta.area_lsd_ha, lang, 1)} ha`} tag="demo" />
        <StatTile label={t("Biaya lokasi dihemat", "Site cost saved")} value={formatRp(r.delta.cost_rp, lang)} tag="asumsi" />
        <StatTile label={t("Selisih utang karbon", "Carbon debt difference")} value={`${formatNum(r.delta.co2_t, lang, 0)} t`} tag="estimasi" />
      </div>
      <div className="h-[460px] overflow-hidden rounded-[14px] border border-line">
        <GeoMap bbox={bbox} features={features} />
      </div>
    </>
  );
}
