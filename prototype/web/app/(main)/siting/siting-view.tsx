"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { GeoMap, type MapFeature } from "@/components/map";
import { Legend } from "@/components/map/legend";
import { useLang, useMe, useT } from "@/components/ui/lang";
import { AiBrief } from "@/components/ui/ai-brief";
import { PageHeader } from "@/components/ui/page-header";
import { StatusChip } from "@/components/ui/status-chip";
import { api, ApiError } from "@/lib/api";
import { formatNum, formatRp } from "@/lib/format";
import { sitingHeadline } from "@/lib/headline";
import { classNames, dieselT, DEFAULTS, param, pricesFrom, resultSnake, runInWorker, snakeParams, toView, type ParamsPayload, type RunView } from "@/lib/siting/client";
import { MathPanel } from "./math-panel";
import { OPTION_COLOR, OptionCard } from "./option-card";

interface Aoi { id: string; name: string; bbox: [number, number, number, number] }
interface Target { id: string; aoi_id: string; name: string; lon: number; lat: number; is_retro: boolean }
interface Layer { kind: string; format: string; url: string }

export function SitingView({ initialRunId }: { initialRunId?: string }) {
  const t = useT();
  const lang = useLang();
  const me = useMe();
  const [aois, setAois] = useState<Aoi[]>([]);
  const [aoi, setAoi] = useState("bjn");
  const [targets, setTargets] = useState<Target[]>([]);
  const [targetId, setTargetId] = useState("T-01");
  const [params, setParams] = useState<ParamsPayload | null>(null);
  const [layers, setLayers] = useState<Layer[]>([]);
  const [zones, setZones] = useState<GeoJSON.FeatureCollection | null>(null);
  const [reachM, setReachM] = useState(DEFAULTS.reachM);
  const [carbon, setCarbon] = useState(80_000);
  const [includeLsd, setIncludeLsd] = useState(true);
  const [run, setRun] = useState<RunView | null>(null);
  const [selected, setSelected] = useState("A");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [unsaved, setUnsaved] = useState(false);
  const [propose, setPropose] = useState<Record<string, "idle" | "busy" | "done">>({});
  const [showLayer, setShowLayer] = useState("cost_preview_rp_ha");

  useEffect(() => {
    api<{ aoi: Aoi[] }>("/v1/aoi").then((r) => setAois(r.aoi)).catch(() => null);
    api<ParamsPayload>("/v1/params").then((p) => { setParams(p); setCarbon(param(p, "harga_karbon_rp_t")); }).catch(() => null);
    if (initialRunId) api<RunView & { aoi_id: string }>(`/v1/siting/runs/${initialRunId}`).then((r) => {
      setRun(r);
      setAoi(r.aoi_id);
      setTargetId(r.target_id);
      setReachM(Number(r.params.reach_m ?? DEFAULTS.reachM));
    }).catch(() => setError(t("Run tidak ditemukan.", "Run not found.")));
  }, [initialRunId]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    api<{ targets: Target[] }>(`/v1/targets?aoi=${aoi}`).then((r) => {
      setTargets(r.targets);
      if (!r.targets.some((x) => x.id === targetId)) setTargetId(r.targets.find((x) => !x.is_retro)?.id ?? "");
    }).catch(() => null);
    api<{ layers: Layer[] }>(`/v1/layers?aoi=${aoi}`).then((r) => setLayers(r.layers)).catch(() => null);
    api<GeoJSON.FeatureCollection>(`/v1/zones?aoi=${aoi}&kind=kawasan_hutan,lsd,permukiman,bank_kehati`).then(setZones).catch(() => null);
  }, [aoi]); // eslint-disable-line react-hooks/exhaustive-deps

  const target = targets.find((x) => x.id === targetId);
  const aoiBbox = aois.find((a) => a.id === aoi)?.bbox;
  // Zoom to the target and its options once there is a result; otherwise show the whole AOI.
  const bbox = useMemo<[number, number, number, number]>(() => {
    const pts = (run?.options ?? []).flatMap((o) => o.pad.coordinates[0]);
    if (target && pts.length) {
      pts.push([target.lon, target.lat]);
      const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
      return [Math.min(...xs) - 0.004, Math.min(...ys) - 0.004, Math.max(...xs) + 0.004, Math.max(...ys) + 0.004];
    }
    return aoiBbox ?? [111.78, -7.22, 111.98, -7.06];
  }, [run, target, aoiBbox]);

  async function save(view: RunView, body: unknown) {
    try {
      const saved = await api<RunView>("/v1/siting/runs", { method: "POST", json: body });
      setRun(saved);
      setUnsaved(false);
      window.history.replaceState(null, "", `/siting/runs/${saved.run_id}`);
    } catch {
      setRun(view);
      setUnsaved(true);
    }
  }

  async function runSiting() {
    if (!params || !target) return;
    const cost = layers.find((l) => l.kind === "cost_stack");
    if (!cost) return setError(t("Cost stack AOI ini belum tersedia.", "This AOI's cost stack is not available yet."));
    setBusy(true);
    setError(null);
    setPropose({});
    const sp = { ...DEFAULTS, reachM, includeLsd, dieselT: dieselT(params), conventionalRule: target.is_retro ? "nearest_lsd80" as const : "nearest" as const, padHa: target.is_retro ? 3.5 : DEFAULTS.padHa };
    try {
      const res = await runInWorker({ aoi, targetLonLat: [target.lon, target.lat], params: sp, prices: pricesFrom(params, carbon), classNames: classNames(params), costStackUrl: cost.url });
      const p = { ...snakeParams(sp), carbon_rp_t: carbon };
      const view = toView(target.id, res, dieselT(params), p);
      setRun(view);
      setSelected(view.options[1]?.label ?? "K");
      await save(view, { target_id: target.id, params: p, result: resultSnake(res) });
    } catch (e) {
      setError(e instanceof Error && e.message === "target_outside_aoi" ? t("Titik target berada di luar area uji.", "The target is outside the test area.") : t("Perhitungan gagal. Coba lagi.", "The calculation failed. Try again."));
    } finally {
      setBusy(false);
    }
  }

  async function proposeOption(rank: number, label: string) {
    if (!run?.run_id) return;
    setPropose((s) => ({ ...s, [label]: "busy" }));
    try {
      await api("/v1/proposals", { method: "POST", json: { run_id: run.run_id, option_rank: rank } });
      setPropose((s) => ({ ...s, [label]: "done" }));
    } catch (e) {
      setPropose((s) => ({ ...s, [label]: "idle" }));
      setError(e instanceof ApiError ? t(e.body.message_id, e.body.message_en) : t("Gagal mengajukan.", "Could not propose."));
    }
  }

  const features = useMemo<MapFeature[]>(() => {
    const out: MapFeature[] = [];
    if (target) out.push({ id: `target:${target.id}`, kind: "target", color: "#17191C", geojson: { type: "Point", coordinates: [target.lon, target.lat] }, label: target.id });
    for (const o of run?.options ?? []) {
      out.push({ id: o.label, kind: "pad", color: OPTION_COLOR[o.label], geojson: o.pad, label: o.label });
      if (o.road) out.push({ id: `road:${o.label}`, kind: "road", color: OPTION_COLOR[o.label], geojson: o.road, dashed: o.label === "K" });
    }
    return out;
  }, [run, target]);

  const raster = layers.find((l) => l.kind === showLayer && l.format === "pmtiles");
  // Run stays disabled until this AOI's cost stack is known (slow API cold starts made early clicks fail).
  const hasCostStack = layers.some((l) => l.kind === "cost_stack");
  const maxCost = Math.max(1, ...(run?.options ?? []).map((o) => o.cost_rp));
  const headline = run && params ? sitingHeadline({ ...run, reach_m: Number(run.params.reach_m ?? reachM) }, lang) : t("Pilih target sumur, atur parameter, lalu tekan Jalankan.", "Pick a well target, set the parameters, then press Run.");
  const canPropose = me && (me.role === "perencana" || me.role === "admin") && !!run?.run_id;

  return (
    <>
      <PageHeader question={t("Di mana sumur ini paling murah dibor, setelah karbon dan izin dihitung?", "Where is this well cheapest to drill once carbon and permits are priced?")} headline={headline} />
      {run?.already_optimal && <div className="mb-3"><StatusChip status="aman" label={t("Sudah optimal", "Already optimal")} /></div>}
      {error && <p role="alert" className="mb-3 rounded-[10px] bg-act-soft px-3 py-2 text-[13px] text-act-ink">{error}</p>}
      {unsaved && (
        <p role="status" className="mb-3 flex items-center gap-3 rounded-[10px] bg-plan-soft px-3 py-2 text-[13px] text-plan-ink">
          {t("Belum tersimpan.", "Not saved yet.")}
          <button type="button" className="font-semibold underline" onClick={runSiting}>{t("Coba lagi", "Retry")}</button>
        </p>
      )}
      <div className="grid gap-4 xl:grid-cols-[280px_minmax(0,1fr)_340px]">
        <section aria-label={t("Kontrol", "Controls")} className="space-y-4 rounded-[14px] border border-line bg-panel p-4 xl:self-start">
          <label className="block text-[12px] font-medium text-ink-3">AOI
            <select value={aoi} onChange={(e) => { setAoi(e.target.value); setRun(null); }} className="mt-1 block h-10 w-full rounded-[10px] border border-line-2 bg-panel px-2 text-[14px] text-ink">
              {aois.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
            </select>
          </label>
          <label className="block text-[12px] font-medium text-ink-3">{t("Target sumur (Demo)", "Well target (Demo)")}
            <select value={targetId} onChange={(e) => { setTargetId(e.target.value); setRun(null); }} className="mt-1 block h-10 w-full rounded-[10px] border border-line-2 bg-panel px-2 text-[14px] text-ink">
              {targets.map((x) => <option key={x.id} value={x.id}>{x.id}{x.is_retro ? t(" · retrospektif", " · retrospective") : ""}</option>)}
            </select>
          </label>
          <label className="block text-[12px] font-medium text-ink-3">{t("Radius jangkauan berarah", "Directional reach")}: <span className="tabular text-ink">{formatNum(reachM, lang, 0)} m</span>
            <input type="range" min={0} max={3000} step={100} value={reachM} onChange={(e) => setReachM(Number(e.target.value))} className="mt-2 w-full accent-[var(--accent)]" />
          </label>
          <label className="block text-[12px] font-medium text-ink-3">{t("Harga bayangan karbon", "Shadow carbon price")}: <span className="tabular text-ink">{formatRp(carbon, lang)}/t</span>
            <input type="range" min={40_000} max={208_600} step={1_000} value={carbon} onChange={(e) => setCarbon(Number(e.target.value))} className="mt-2 w-full accent-[var(--accent)]" />
          </label>
          <label className="flex items-center gap-2 text-[13px] text-ink-2">
            <input type="checkbox" checked={includeLsd} onChange={(e) => setIncludeLsd(e.target.checked)} className="size-4 accent-[var(--accent)]" />
            {t("Hitung biaya lahan pengganti LSD", "Price LSD replacement land")}
          </label>
          <button type="button" onClick={runSiting} disabled={busy || !params || !target || !hasCostStack} className="h-11 w-full rounded-[10px] bg-accent text-[14px] font-semibold text-white disabled:opacity-60">
            {busy ? t("Menghitung…", "Computing…") : !params || !target || !hasCostStack ? t("Memuat data…", "Loading data…") : t("Jalankan", "Run")}
          </button>
          {run?.run_id && <p className="text-[12px] text-ink-3">{t("Tersimpan", "Saved")} · <Link className="underline" href="/tasks">{t("Tugas", "Tasks")}</Link></p>}
        </section>

        <section aria-label={t("Peta", "Map")} className="relative h-[460px] overflow-hidden rounded-[14px] border border-line xl:h-[640px]">
          <GeoMap bbox={bbox} raster={raster ? { url: raster.url, opacity: 0.55 } : null} zones={zones} features={features} selectedId={selected} reachM={reachM} onSelect={(id) => !id.includes(":") && setSelected(id)} />
          <div data-qa-layer="map-tabs" className="absolute left-3 top-3 flex gap-1 rounded-[10px] bg-panel/95 p-1 text-[12px] shadow-[var(--shadow-float)]">
            {[["cost_preview_rp_ha", "Biaya", "Cost"], ["carbon_tc_ha", "Karbon", "Carbon"], ["s2_rgb", "Citra", "Imagery"]].map(([k, id, en]) => (
              <button key={k} type="button" onClick={() => setShowLayer(k)} aria-pressed={showLayer === k} className={`rounded-[8px] px-2.5 py-1.5 ${showLayer === k ? "bg-ink text-white" : "text-ink-2 hover:bg-rail"}`}>{t(id, en)}</button>
            ))}
          </div>
          <div className="absolute left-3 top-[4.75rem] hidden w-64 max-w-[calc(100%-4.5rem)] sm:block"><Legend /></div>
        </section>

        <section aria-label={t("Opsi lokasi", "Site options")} className="space-y-3">
          {!run && <p className="rounded-[14px] border border-dashed border-line-2 p-4 text-[13px] text-ink-3">{t("Hasil muncul di sini: lokasi konvensional (K) dan tiga alternatif termurah (A, B, C).", "Results appear here: the conventional site (K) and the three cheapest alternatives (A, B, C).")}</p>}
          {run?.options.map((o) => (
            <OptionCard key={o.label} o={o} maxCost={maxCost} selected={selected === o.label} onSelect={() => setSelected(o.label)}
              onPropose={canPropose ? () => proposeOption(o.rank, o.label) : undefined} proposeState={propose[o.label]} />
          ))}
        </section>
      </div>
      {run?.run_id && <div className="mt-4"><AiBrief endpoint="/v1/ai/siting-brief" body={{ run_id: run.run_id }} /></div>}
      {run && params && <div className="mt-4"><MathPanel run={run} params={params} carbonRpT={carbon} /></div>}
    </>
  );
}
