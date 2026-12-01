// Browser side of Smart Siting: run the worker, convert to the API's snake_case run shape.
import type { SitingRequest, SitingResponse } from "@/workers/siting.worker";
import { DEFAULT_PARAMS, type Prices, type SiteOption, type SitingParams, type SitingResult } from "./types";

export interface Param { key: string; value: number; low: number | null; high: number | null; unit: string; label_id: string; label_en: string; source_ref: string; provenance: "fakta" | "estimasi" | "asumsi" | "demo" }
export interface CarbonClass { id: string; code: number; name_id: string; name_en: string; tc_ha: number }
export interface ParamsPayload { parameters: Param[]; carbon_classes: CarbonClass[] }

export interface RunOption {
  rank: number;
  label: "K" | "A" | "B" | "C";
  pad: GeoJSON.Polygon;
  road: GeoJSON.LineString | null;
  area_total_ha: number;
  area_forest_ha: number;
  area_lsd_ha: number;
  area_by_class: Record<string, number>;
  co2_loss_t: number;
  well_debt_t: number;
  cost_rp: number;
  cost_components: Record<string, number>;
  road_length_m: number;
  dist_to_target_m: number;
  delta_vs_conventional?: { co2_t: number; debt_pct: number; cost_rp: number; area_forest_ha: number; area_lsd_ha: number };
}

export interface RunView {
  run_id?: string;
  target_id: string;
  status: "ok" | "no_feasible_site";
  already_optimal: boolean;
  rejected_counts: Record<string, number>;
  compute_ms: number;
  diesel_t: number;
  params: Record<string, unknown>;
  options: RunOption[];
}

export const param = (p: ParamsPayload, key: string) => p.parameters.find((x) => x.key === key)!.value;

export function pricesFrom(p: ParamsPayload, carbonRpT?: number): Prices {
  return {
    pnbpRpHaYr: param(p, "tarif_pnbp_rp_ha_th"), permitYears: param(p, "sisa_izin_th"), discount: param(p, "diskonto"),
    carbonRpT: carbonRpT ?? param(p, "harga_karbon_rp_t"), lsdRatio: param(p, "rasio_lahan_pengganti"),
    landRpHa: param(p, "harga_lahan_rp_ha"), vBioRpHa: param(p, "v_bio_rp_ha"), constrRpHa: param(p, "biaya_konstruksi_rp_ha"),
    maxSlopeDeg: param(p, "lereng_maks_deg"),
  };
}

export function classNames(p: ParamsPayload): string[] {
  const names = Array(10).fill("");
  for (const c of p.carbon_classes) names[c.code] = c.id;
  return names;
}

export const dieselT = (p: ParamsPayload) => param(p, "solar_l_hari") * param(p, "durasi_bor_hari") * param(p, "ef_solar_t_l");

export function snakeParams(sp: Omit<SitingParams, "targetXY">): Record<string, unknown> {
  return {
    reach_m: sp.reachM, pad_ha: sp.padHa, road_width_m: sp.roadWidthM, road_search_m: sp.roadSearchM,
    include_lsd: sp.includeLsd, include_forest: sp.includeForest, conventional_rule: sp.conventionalRule,
  };
}

function optionSnake(o: SiteOption) {
  return {
    rank: o.rank, label: o.label, pad_xy: o.padXY, road_xy: o.roadXY, area_total_ha: o.areaTotalHa, area_forest_ha: o.areaForestHa,
    area_lsd_ha: o.areaLsdHa, area_by_class: o.areaByClass, co2_loss_t: o.co2LossT, well_debt_t: o.wellDebtT, cost_rp: o.costRp,
    cost_components: o.costComponents, road_length_m: o.roadLengthM, dist_to_target_m: o.distToTargetM,
  };
}

/** Body for POST /v1/siting/runs. */
export function resultSnake(r: SitingResult) {
  return { status: r.status, already_optimal: r.alreadyOptimal, rejected_counts: r.rejectedCounts, compute_ms: r.computeMs,
    engine_version: r.engineVersion, options: r.options.map(optionSnake) };
}

/** Display shape straight from the worker (before the API has stored it). */
export function toView(targetId: string, r: SitingResult, diesel: number, params: Record<string, unknown>): RunView {
  const opts: RunOption[] = r.options.map((o) => ({
    ...optionSnake(o),
    pad: { type: "Polygon", coordinates: [o.padXY] },
    road: o.roadXY ? { type: "LineString", coordinates: o.roadXY } : null,
  }) as unknown as RunOption);
  const k = opts[0];
  for (const o of opts) {
    o.delta_vs_conventional = { co2_t: k.well_debt_t - o.well_debt_t, debt_pct: (k.well_debt_t - o.well_debt_t) / k.well_debt_t,
      cost_rp: k.cost_rp - o.cost_rp, area_forest_ha: k.area_forest_ha - o.area_forest_ha, area_lsd_ha: k.area_lsd_ha - o.area_lsd_ha };
  }
  return { target_id: targetId, status: r.status, already_optimal: r.alreadyOptimal, rejected_counts: r.rejectedCounts,
    compute_ms: r.computeMs, diesel_t: diesel, params, options: opts };
}

let worker: Worker | null = null;

export function runInWorker(req: SitingRequest): Promise<SitingResult> {
  worker ??= new Worker(new URL("../../workers/siting.worker.ts", import.meta.url), { type: "module" });
  const w = worker;
  return new Promise((resolve, reject) => {
    w.onmessage = (e: MessageEvent<SitingResponse>) => ("result" in e.data ? resolve(e.data.result) : reject(new Error(e.data.error)));
    w.onerror = (e) => reject(new Error(e.message));
    w.postMessage(req);
  });
}

export const DEFAULTS = DEFAULT_PARAMS;
