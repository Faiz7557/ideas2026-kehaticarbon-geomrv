"use client";

import { fromUrl } from "geotiff";
import { useState } from "react";
import { GeoMap } from "@/components/map";
import { Legend } from "@/components/map/legend";
import { useLang, useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance } from "@/components/ui/provenance";
import { StatusChip } from "@/components/ui/status-chip";
import { formatNum } from "@/lib/format";
import { toUtm } from "@/lib/siting/geo";
import { useApi } from "@/lib/use-api";

interface Layer { kind: string; format: string; url: string; provenance: "fakta" | "estimasi" | "asumsi" | "demo" }
interface Pixel { lonLat: [number, number]; values: number[] | null; zones: { kind: string; provenance: string }[] }

const KINDS: [string, string, string][] = [
  ["carbon_tc_ha", "Stok karbon (tC/ha)", "Carbon stock (tC/ha)"], ["agb_p50", "AGB model v0 (P50)", "AGB model v0 (P50)"],
  ["agb_width", "Ketidakpastian AGB (P5–P95)", "AGB uncertainty (P5–P95)"], ["landcover", "Tutupan lahan", "Land cover"],
  ["bio_index", "Indeks biodiversitas", "Biodiversity index"], ["s2_rgb", "Citra Sentinel-2", "Sentinel-2 imagery"],
];

export function BaselinePage() {
  const t = useT();
  const lang = useLang();
  const [aoi, setAoi] = useState("blr");
  const [kind, setKind] = useState("carbon_tc_ha");
  const [pixel, setPixel] = useState<Pixel | null>(null);
  const { data: aois } = useApi<{ aoi: { id: string; name: string; bbox: [number, number, number, number] }[] }>("/v1/aoi");
  const { data: layers } = useApi<{ layers: Layer[] }>(`/v1/layers?aoi=${aoi}`);
  const { data: zones } = useApi<GeoJSON.FeatureCollection>(`/v1/zones?aoi=${aoi}&kind=kawasan_hutan,lsd,permukiman,bank_kehati`);
  const { data: trust } = useApi<{ validation_runs: { aoi_id: string; passed: boolean; r2: number; coverage90: number }[] }>("/v1/trust");
  const raster = layers?.layers.find((l) => l.kind === kind && l.format === "pmtiles");
  const inspect = layers?.layers.find((l) => l.kind === "inspect");
  const gate = trust?.validation_runs.find((v) => v.aoi_id === aoi);
  const bbox = aois?.aoi.find((a) => a.id === aoi)?.bbox ?? [111.45, -7.2, 111.65, -7.02];

  async function pick(lonLat: [number, number]) {
    const [x, y] = toUtm(lonLat);
    let values: number[] | null = null;
    if (inspect) {
      const img = await (await fromUrl(inspect.url)).getImage();
      const [x0, , , y1] = img.getBoundingBox();
      const res = Math.abs(img.getResolution()[0]);
      const c = Math.floor((x - x0) / res), r = Math.floor((y1 - y) / res);
      if (c >= 0 && r >= 0 && c < img.getWidth() && r < img.getHeight()) values = Array.from((await img.readRasters({ window: [c, r, c + 1, r + 1], interleave: true })) as unknown as number[]);
    }
    const z = await fetch(`/api/v1/zones/at?aoi=${aoi}&lon=${lonLat[0]}&lat=${lonLat[1]}`).then((res) => res.json()).catch(() => ({ zones: [] }));
    setPixel({ lonLat, values, zones: z.zones ?? [] });
  }

  return (
    <>
      <PageHeader question={t("Berapa karbon di lanskap ini, dan seberapa yakin kita?", "How much carbon is in this landscape, and how sure are we?")}
        headline={gate ? t(`Model v0 ${gate.passed ? "lolos" : "belum lolos"} gerbang di ${aoi} (R² ${formatNum(gate.r2, lang, 2)}, cakupan ${formatNum(gate.coverage90, lang, 2)}); engine memakai kelas FRL.`,
          `The v0 model ${gate.passed ? "passes" : "does not yet pass"} the gate in ${aoi} (R² ${formatNum(gate.r2, lang, 2)}, coverage ${formatNum(gate.coverage90, lang, 2)}); the engine uses FRL classes.`) : "…"} />
      <div className="mb-3 flex flex-wrap items-center gap-2">
        <select value={aoi} onChange={(e) => { setAoi(e.target.value); setPixel(null); }} className="h-10 rounded-[10px] border border-line-2 bg-panel px-2 text-[14px]">
          {aois?.aoi.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
        </select>
        {gate && <StatusChip status={gate.passed ? "lolos" : "gagal"} label={t(`Gerbang model ${gate.passed ? "lolos" : "gagal"}`, `Model gate ${gate.passed ? "passed" : "failed"}`)} />}
        <div className="flex flex-wrap gap-1 rounded-[10px] border border-line bg-panel p-1 text-[12px]">
          {KINDS.map(([k, id, en]) => <button key={k} type="button" aria-pressed={kind === k} onClick={() => setKind(k)} className={`rounded-[8px] px-2.5 py-1.5 ${kind === k ? "bg-ink text-white" : "text-ink-2"}`}>{t(id, en)}</button>)}
        </div>
      </div>
      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_300px]">
        <div className="relative h-[560px] overflow-hidden rounded-[14px] border border-line">
          <GeoMap bbox={bbox} raster={raster ? { url: raster.url, opacity: 0.8 } : null} zones={zones} onPick={pick} />
          <div className="absolute left-3 top-3 hidden w-64 max-w-[calc(100%-4.5rem)] sm:block"><Legend /></div>
        </div>
        <aside className="rounded-[14px] border border-line bg-panel p-4 text-[13px]">
          <h2 className="font-semibold text-ink">{t("Inspektor piksel", "Pixel inspector")}</h2>
          {!pixel && <p className="mt-2 text-ink-3">{t("Klik peta untuk membaca nilai piksel 20 m.", "Click the map to read a 20 m pixel.")}</p>}
          {pixel && (
            <dl className="tabular mt-2 space-y-1">
              <div className="flex"><dt className="flex-1 text-ink-3">{t("Koordinat", "Coordinates")}</dt><dd className="font-mono text-[12px]">{pixel.lonLat.map((v) => v.toFixed(5)).join(", ")}</dd></div>
              {pixel.values && [[t("tC/ha (FRL)", "tC/ha (FRL)"), pixel.values[1], "fakta"], ["AGB P5", pixel.values[2], "estimasi"], ["AGB P50", pixel.values[3], "estimasi"], ["AGB P95", pixel.values[4], "estimasi"]].map(([k, v, p]) => (
                <div key={k as string} className="flex items-center gap-2"><dt className="flex-1 text-ink-3">{k}</dt><dd>{Number.isFinite(v as number) ? formatNum(v as number, lang, 1) : "—"}</dd><Provenance kind={p as "fakta"} /></div>
              ))}
              <div className="flex"><dt className="flex-1 text-ink-3">{t("Zona", "Zones")}</dt><dd>{pixel.zones.map((z) => z.kind).join(", ") || "—"}</dd></div>
            </dl>
          )}
        </aside>
      </div>
    </>
  );
}
