import { cellCostRpHa, integral, makePricer, padShape, rectSum, roadCosts } from "./cost";
import { mcp } from "./mcp";
import { detail, type Candidate, type DetailCtx } from "./option";
import { CELL_HA, CELL_M, ENGINE_VERSION, HARD, type CostStack, type Prices, type SiteOption, type SitingParams, type SitingResult } from "./types";

const GRID_STEP = 5; // candidate centres every 5 cells (100 m)
const NMS_M = 300;
const OPTIMAL_M = 100;
const SHORTLIST = 8;
const LSD80 = 0.8;

const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());

/**
 * Smart Siting (TRD §6.2 steps 1-8) on an in-memory cost stack window.
 * `classNames[code]` maps class_id codes to ref.carbon_class ids (index 0 = constraint).
 */
export function runSiting(stack: CostStack, prices: Prices, params: SitingParams, classNames: string[]): SitingResult {
  const t0 = now();
  const { width: w, height: h } = stack;
  const n = w * h;
  const pricer = makePricer(stack, prices, params);
  const c = cellCostRpHa(stack, prices, params);

  // Forbidden-for-pad masks, kept per reason so rejections can be counted.
  const settle = new Uint8Array(n), water = new Uint8Array(n), other = new Uint8Array(n), steep = new Uint8Array(n);
  const padCost = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const hc = stack.hardConstraint[i];
    if (hc === HARD.settlement) settle[i] = 1;
    else if (hc === HARD.water) water[i] = 1;
    else if (hc === HARD.other) other[i] = 1;
    if (stack.slopeDeg[i] > prices.maxSlopeDeg) steep[i] = 1;
    padCost[i] = c[i] * CELL_HA;
  }
  const S = { cost: integral(padCost, w, h), settle: integral(settle, w, h), water: integral(water, w, h), other: integral(other, w, h), steep: integral(steep, w, h), lsd: integral(stack.inLsd, w, h) };

  const roadSrc = new Uint8Array(n);
  for (let i = 0; i < n; i++) roadSrc[i] = stack.roadMask[i] > 0 ? 1 : 0;
  const { cum, prev } = mcp(roadCosts(stack, c, params.roadWidthM), w, h, roadSrc);

  const [rows, cols] = padShape(params.padHa);
  const [tx, ty] = params.targetXY;
  const tc = Math.floor((tx - stack.originX) / CELL_M);
  const tr = Math.floor((stack.originY - ty) / CELL_M);
  const rejected: Record<string, number> = { permukiman: 0, air: 0, lainnya: 0, lereng: 0, luar_aoi: 0, tanpa_akses: 0 };
  const valid: Candidate[] = [];
  const lsdShare = new Map<Candidate, number>();
  const span = Math.floor(params.reachM / CELL_M / GRID_STEP) * GRID_STEP;

  for (let dr = -span; dr <= span; dr += GRID_STEP) {
    for (let dc = -span; dc <= span; dc += GRID_STEP) {
      const dist = Math.hypot(dr, dc) * CELL_M;
      if (dist > params.reachM) continue;
      const cr = tr + dr, cc = tc + dc;
      const r0 = cr - (rows >> 1), c0 = cc - (cols >> 1);
      if (r0 < 0 || c0 < 0 || r0 + rows > h || c0 + cols > w) { rejected.luar_aoi++; continue; }
      if (rectSum(S.settle, w, r0, c0, rows, cols) > 0) { rejected.permukiman++; continue; }
      if (rectSum(S.water, w, r0, c0, rows, cols) > 0) { rejected.air++; continue; }
      if (rectSum(S.other, w, r0, c0, rows, cols) > 0) { rejected.lainnya++; continue; }
      if (rectSum(S.steep, w, r0, c0, rows, cols) > 0) { rejected.lereng++; continue; }
      const center = cr * w + cc;
      if (!Number.isFinite(cum[center])) { rejected.tanpa_akses++; continue; }
      const cand: Candidate = {
        r0, c0, center, dist,
        cx: stack.originX + (cc + 0.5) * CELL_M,
        cy: stack.originY - (cr + 0.5) * CELL_M,
        approxCost: rectSum(S.cost, w, r0, c0, rows, cols) + cum[center],
      };
      valid.push(cand);
      lsdShare.set(cand, rectSum(S.lsd, w, r0, c0, rows, cols) / (rows * cols));
    }
  }

  const finish = (status: SitingResult["status"], options: SiteOption[], alreadyOptimal: boolean): SitingResult => ({
    status, options, rejectedCounts: rejected, alreadyOptimal, computeMs: Math.round(now() - t0), engineVersion: ENGINE_VERSION,
  });

  // Step 5: conventional site = nearest valid candidate (or nearest with >= 80 % LSD for the retrospective).
  const pool = params.conventionalRule === "nearest_lsd80" ? valid.filter((v) => (lsdShare.get(v) ?? 0) >= LSD80) : valid;
  if (pool.length === 0) return finish("no_feasible_site", [], false);
  const conv = pool.reduce((a, b) => (b.dist < a.dist || (b.dist === a.dist && b.approxCost < a.approxCost) ? b : a));

  const ctx: DetailCtx = { stack, pricer, prev, rows, cols, roadWidthM: params.roadWidthM, dieselT: params.dieselT, classNames };
  const k = detail(ctx, conv, 0, "K");

  // Step 6: cheapest first, non-max suppression at 300 m, exact cost decides the final order.
  const picked: Candidate[] = [];
  for (const cand of [...valid].sort((a, b) => a.approxCost - b.approxCost || a.dist - b.dist)) {
    if (cand === conv) continue;
    if (picked.some((p) => Math.hypot(p.cx - cand.cx, p.cy - cand.cy) < NMS_M)) continue;
    picked.push(cand);
    if (picked.length >= SHORTLIST) break;
  }
  const alts = picked
    .map((cand) => ({ cand, opt: detail(ctx, cand, 0, "A") }))
    .sort((a, b) => a.opt.costRp - b.opt.costRp || a.cand.dist - b.cand.dist)
    .slice(0, 3)
    .map(({ opt }, idx) => ({ ...opt, rank: idx + 1, label: (["A", "B", "C"] as const)[idx] }));

  // DECISIONS 2026-12-01: K is excluded from the alternatives, so "already optimal" also covers "no alternative is cheaper than K".
  const a = alts[0];
  const alreadyOptimal = !a || a.costRp >= k.costRp || Math.hypot(a.padXY[0][0] - k.padXY[0][0], a.padXY[0][1] - k.padXY[0][1]) < OPTIMAL_M;
  return finish("ok", [k, ...alts], alreadyOptimal);
}
