import { annuity, BUILT_CLASS, CELL_HA, CELL_M, HARD, type CostComponent, type CostStack, type Prices, type SitingParams } from "./types";

/** Per-hectare price of each Persamaan 3 term for one cell (Rp/ha). */
export interface CellPricer {
  pnbpRpHa: number; // in_forest x tariff x annuity(permit years)
  lsdRpHa: number; // in_lsd x ratio x land price
  components(i: number, out: Record<CostComponent, number>, areaHa: number): void;
}

export function makePricer(stack: CostStack, prices: Prices, params: SitingParams): CellPricer {
  const pnbpRpHa = params.includeForest ? prices.pnbpRpHaYr * annuity(prices.permitYears, prices.discount) : 0;
  const lsdRpHa = params.includeLsd ? prices.lsdRatio * prices.landRpHa : 0;
  return {
    pnbpRpHa,
    lsdRpHa,
    components(i, out, areaHa) {
      out.pnbp += stack.inForest[i] * pnbpRpHa * areaHa;
      out.karbon += prices.carbonRpT * stack.co2LossTHa[i] * areaHa;
      out.lsd += stack.inLsd[i] * lsdRpHa * areaHa;
      out.bio += prices.vBioRpHa * stack.bioIndex[i] * areaHa;
      out.konstruksi += prices.constrRpHa * (1 + 0.05 * stack.slopeDeg[i]) * areaHa;
    },
  };
}

/** c_i in Rp/ha for every cell (TRD §6.1). */
export function cellCostRpHa(stack: CostStack, prices: Prices, params: SitingParams): Float64Array {
  const p = makePricer(stack, prices, params);
  const n = stack.width * stack.height;
  const out = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    out[i] =
      stack.inForest[i] * p.pnbpRpHa +
      prices.carbonRpT * stack.co2LossTHa[i] +
      stack.inLsd[i] * p.lsdRpHa +
      prices.vBioRpHa * stack.bioIndex[i] +
      prices.constrRpHa * (1 + 0.05 * stack.slopeDeg[i]);
  }
  return out;
}

/**
 * Cost per cell-length of new road (Rp). Existing road cells cost 0 (bridges included).
 * Only built-up (class 7) and water cells are walls for new roads; the settlement buffer applies to pads only.
 */
export function roadCosts(stack: CostStack, cRpHa: Float64Array, roadWidthM: number): Float64Array {
  const n = stack.width * stack.height;
  const perCell = (roadWidthM * CELL_M) / 10_000;
  const out = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    if (stack.roadMask[i] > 0) out[i] = 0;
    else if (stack.classId[i] === BUILT_CLASS || stack.hardConstraint[i] === HARD.water) out[i] = Infinity;
    else out[i] = cRpHa[i] * perCell;
  }
  return out;
}

/** Inclusive-exclusive 2D prefix sum with (w+1) x (h+1) layout. */
export function integral(values: ArrayLike<number>, w: number, h: number): Float64Array {
  const W = w + 1;
  const s = new Float64Array(W * (h + 1));
  for (let r = 0; r < h; r++) {
    let row = 0;
    for (let c = 0; c < w; c++) {
      row += values[r * w + c];
      s[(r + 1) * W + c + 1] = s[r * W + c + 1] + row;
    }
  }
  return s;
}

export function rectSum(s: Float64Array, w: number, r0: number, c0: number, rows: number, cols: number): number {
  const W = w + 1;
  const r1 = r0 + rows;
  const c1 = c0 + cols;
  return s[r1 * W + c1] - s[r0 * W + c1] - s[r1 * W + c0] + s[r0 * W + c0];
}

/** Pad footprint size in cells: n rows x m cols (TRD §6.2 step 3). */
export function padShape(padHa: number): [number, number] {
  const n = Math.max(1, Math.round(Math.sqrt(padHa / CELL_HA)));
  const m = Math.max(1, Math.round(padHa / CELL_HA / n));
  return [n, m];
}
