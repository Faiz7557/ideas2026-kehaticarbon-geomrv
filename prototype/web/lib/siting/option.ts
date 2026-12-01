import type { CellPricer } from "./cost";
import { traceback } from "./mcp";
import { CELL_HA, CELL_M, COMPONENTS, type CostComponent, type CostStack, type SiteOption } from "./types";

export interface Candidate {
  r0: number; // footprint top row
  c0: number; // footprint left col
  center: number; // cell index of pad centre
  cx: number; // centre x (m)
  cy: number; // centre y (m)
  dist: number; // to target (m)
  approxCost: number; // pad sum + road cum (ranking only)
}

export interface DetailCtx {
  stack: CostStack;
  pricer: CellPricer;
  prev: Int32Array;
  rows: number;
  cols: number;
  roadWidthM: number;
  dieselT: number;
  classNames: string[];
}

const zero = (): Record<CostComponent, number> => ({ pnbp: 0, karbon: 0, lsd: 0, bio: 0, konstruksi: 0 });

/** Exact areas, carbon and cost for one candidate: pad cells + new road cells outside the pad (TRD §6.2 step 4, 7). */
export function detail(ctx: DetailCtx, cand: Candidate, rank: number, label: SiteOption["label"]): SiteOption {
  const { stack, pricer, rows, cols } = ctx;
  const w = stack.width;
  const comp = zero();
  const byClass: Record<string, number> = {};
  let forest = 0, lsd = 0, co2 = 0, area = 0;

  const add = (i: number, ha: number) => {
    pricer.components(i, comp, ha);
    forest += stack.inForest[i] * ha;
    lsd += stack.inLsd[i] * ha;
    co2 += stack.co2LossTHa[i] * ha;
    area += ha;
    const name = ctx.classNames[stack.classId[i]] || "lainnya";
    byClass[name] = (byClass[name] ?? 0) + ha;
  };

  for (let r = cand.r0; r < cand.r0 + rows; r++) for (let c = cand.c0; c < cand.c0 + cols; c++) add(r * w + c, CELL_HA);

  const inPad = (i: number) => {
    const r = (i / w) | 0, c = i - r * w;
    return r >= cand.r0 && r < cand.r0 + rows && c >= cand.c0 && c < cand.c0 + cols;
  };
  const path = traceback(ctx.prev, cand.center);
  let roadLen = 0;
  const xy = (i: number): [number, number] => {
    const r = (i / w) | 0, c = i - r * w;
    return [stack.originX + (c + 0.5) * CELL_M, stack.originY - (r + 0.5) * CELL_M];
  };
  // Walk from the pad centre to the existing road; count only new cells outside the pad, once each.
  for (let k = 1; k < path.length; k++) {
    const i = path[k];
    if (stack.roadMask[i] > 0 || inPad(i)) continue;
    const a = path[k - 1];
    const diag = ((a / w) | 0) !== ((i / w) | 0) && a % w !== i % w;
    const len = diag ? CELL_M * Math.SQRT2 : CELL_M;
    roadLen += len;
    add(i, (len * ctx.roadWidthM) / 10_000);
  }

  const x0 = stack.originX + cand.c0 * CELL_M;
  const y0 = stack.originY - cand.r0 * CELL_M;
  const x1 = x0 + cols * CELL_M;
  const y1 = y0 - rows * CELL_M;
  for (const k of COMPONENTS) comp[k] = Math.round(comp[k]);
  const cost = COMPONENTS.reduce((s, k) => s + comp[k], 0);
  return {
    rank,
    label,
    padXY: [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]],
    roadXY: roadLen > 0 ? path.map(xy) : null,
    areaTotalHa: area,
    areaForestHa: forest,
    areaLsdHa: lsd,
    areaByClass: byClass,
    co2LossT: co2,
    wellDebtT: co2 + ctx.dieselT,
    costRp: cost,
    costComponents: comp,
    roadLengthM: roadLen,
    distToTargetM: cand.dist,
  };
}
