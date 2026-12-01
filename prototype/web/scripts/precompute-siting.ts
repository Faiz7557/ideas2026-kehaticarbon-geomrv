/**
 * Precompute siting fixtures for seed 030 and the retrospective (Plan Task 1.8 / G1).
 *
 *   npx tsx scripts/precompute-siting.ts --targets T-02,T-03,T-04,R-01 \
 *     --targets-file ../pipeline/out/targets.json --cog-base ../pipeline/out --out ../db/seed/siting_fixtures.json
 *   npx tsx scripts/precompute-siting.ts --synthetic --out /tmp/fixtures.json     # dry run, no data needed
 *
 * --cog-base is a local folder or a public URL; the stack is read from <base>/<aoi>/cost_stack.tif.
 * Prices default to the seed values (db/seed/011_parameter.sql); --params-file accepts GET /v1/params JSON.
 */
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { readCostWindow } from "../lib/siting/cog-window";
import { runSiting } from "../lib/siting/engine";
import { resultToLonLat, toLonLat, toUtm } from "../lib/siting/geo";
import { CLASS_NAMES, DEFAULT_PRICES, forestTegalanStack } from "../lib/siting/synthetic";
import { DEFAULT_PARAMS, ENGINE_VERSION, type Prices, type SitingParams } from "../lib/siting/types";

interface Target { id: string; aoi: string; lon: number; lat: number; is_retro?: boolean }

function arg(name: string): string | undefined {
  const i = process.argv.indexOf(`--${name}`);
  return i >= 0 ? process.argv[i + 1] : undefined;
}

function pricesFrom(file?: string): Prices {
  if (!file) return DEFAULT_PRICES;
  const p = JSON.parse(readFileSync(file, "utf8"));
  const v = (k: string) => Number(p.parameters.find((x: { key: string }) => x.key === k).value);
  return {
    pnbpRpHaYr: v("tarif_pnbp_rp_ha_th"), permitYears: v("sisa_izin_th"), discount: v("diskonto"),
    carbonRpT: v("harga_karbon_rp_t"), lsdRatio: v("rasio_lahan_pengganti"), landRpHa: v("harga_lahan_rp_ha"),
    vBioRpHa: v("v_bio_rp_ha"), constrRpHa: v("biaya_konstruksi_rp_ha"), maxSlopeDeg: v("lereng_maks_deg"),
  };
}

function paramsFor(t: Target, dieselT: number): Omit<SitingParams, "targetXY"> {
  // R-01 reconstructs an illustrative actual site: >= 80 % LSD, 3.5 ha pad (TRD §5.4, KB A-02).
  return t.is_retro ? { ...DEFAULT_PARAMS, conventionalRule: "nearest_lsd80", padHa: 3.5, dieselT } : { ...DEFAULT_PARAMS, dieselT };
}

async function main() {
  const out = arg("out");
  if (!out) throw new Error("--out is required");
  const prices = pricesFrom(arg("params-file"));
  const dieselT = 4000 * 20 * 0.00268; // seed defaults solar_l_hari x durasi_bor_hari x ef_solar_t_l
  const runs: unknown[] = [];

  if (process.argv.includes("--synthetic")) {
    const { stack, target } = forestTegalanStack();
    const params = { ...DEFAULT_PARAMS, targetXY: target, dieselT };
    const result = resultToLonLat(runSiting(stack, prices, params, CLASS_NAMES));
    runs.push({ target_id: "SYN-01", aoi: "synthetic", target_lonlat: toLonLat(target), params: { ...params, targetXY: undefined }, result });
  } else {
    const ids = (arg("targets") ?? "").split(",").filter(Boolean);
    const all: Target[] = JSON.parse(readFileSync(arg("targets-file") ?? "../pipeline/out/targets.json", "utf8"));
    const base = arg("cog-base") ?? "../pipeline/out";
    for (const id of ids) {
      const t = all.find((x) => x.id === id);
      if (!t) throw new Error(`unknown target ${id}`);
      const src = base.startsWith("http") ? `${base}/${t.aoi}/cost_stack.tif` : readFileSync(resolve(base, t.aoi, "cost_stack.tif")).buffer as ArrayBuffer;
      const p = paramsFor(t, dieselT);
      const targetXY = toUtm([t.lon, t.lat]);
      const stack = await readCostWindow(src, targetXY, p.reachM + p.roadSearchM, `${t.aoi}/cost_stack`);
      const raw = runSiting(stack, prices, { ...p, targetXY }, CLASS_NAMES);
      const result = resultToLonLat(raw);
      runs.push({ target_id: id, aoi: t.aoi, target_lonlat: [t.lon, t.lat], params: p, result });
      const [k, a] = result.options;
      console.log(`${id}: ${result.status} ${raw.computeMs} ms` + (k && a ? ` K ${k.wellDebtT.toFixed(0)} t, A ${a.wellDebtT.toFixed(0)} t, Rp ${((k.costRp - a.costRp) / 1e6).toFixed(0)} juta` : ""));
    }
  }
  writeFileSync(out, JSON.stringify({ engine_version: ENGINE_VERSION, generated_at: new Date().toISOString(), computed_by: "precompute", runs }, null, 2));
  console.log(`wrote ${runs.length} run(s) to ${out}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
