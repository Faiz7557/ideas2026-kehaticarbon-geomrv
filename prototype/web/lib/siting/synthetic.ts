// Synthetic cost stacks for tests and the precompute dry run (Plan Task 1.8 step 1).
import { CO2_PER_C, HARD, type CostStack, type Prices } from "./types";

export const CLASS_NAMES = ["", "hutan_tanaman", "kebun_campur", "semak_kering", "rumput", "sawah", "tegalan", "permukiman", "tanah_terbuka", "semak_basah"];
const TC: Record<string, number> = { hutan_tanaman: 100.4, kebun_campur: 77.6, sawah: 12.4, tegalan: 16.9, permukiman: 2.8 };
const C_PAD = 3.0;

export const DEFAULT_PRICES: Prices = {
  pnbpRpHaYr: 6_600_000,
  permitYears: 10,
  discount: 0.1,
  carbonRpT: 80_000,
  lsdRatio: 3,
  landRpHa: 300_000_000,
  vBioRpHa: 8_874_300,
  constrRpHa: 150_000_000,
  maxSlopeDeg: 15,
};

export function emptyStack(width: number, height: number, originX = 600_000, originY = 9_220_000): CostStack {
  const f = () => new Float32Array(width * height);
  return {
    inForest: f(), inLsd: f(), co2LossTHa: f(), bioIndex: f(), slopeDeg: f(), hardConstraint: f(), roadMask: f(), classId: f(),
    width, height, originX, originY, cellM: 20, epsg: 32749,
  };
}

export function setClass(s: CostStack, i: number, name: keyof typeof TC, opts: { forest?: boolean; lsd?: boolean } = {}): void {
  s.classId[i] = CLASS_NAMES.indexOf(name);
  s.co2LossTHa[i] = Math.max(0, (TC[name] - C_PAD) * CO2_PER_C);
  s.inForest[i] = opts.forest ? 1 : 0;
  s.inLsd[i] = opts.lsd ? 1 : 0;
  s.bioIndex[i] = name === "hutan_tanaman" || name === "kebun_campur" ? 0.8 : 0.2;
  if (name === "permukiman") s.hardConstraint[i] = HARD.settlement;
}

/** Centre of cell (row, col) in metres. */
export function cellXY(s: CostStack, row: number, col: number): [number, number] {
  return [s.originX + (col + 0.5) * 20, s.originY - (row + 0.5) * 20];
}

/**
 * 200 x 200 test landscape: west half forest (in kawasan hutan), east half tegalan, road on the
 * southern row, a 20 x 20 settlement block in the middle, target at the centre.
 */
export function forestTegalanStack(size = 200): { stack: CostStack; target: [number, number] } {
  const s = emptyStack(size, size);
  const mid = size >> 1;
  for (let r = 0; r < size; r++) {
    for (let c = 0; c < size; c++) {
      const i = r * size + c;
      if (c < mid) setClass(s, i, "hutan_tanaman", { forest: true });
      else setClass(s, i, "tegalan");
      if (Math.abs(r - mid) < 10 && Math.abs(c - mid) < 10) setClass(s, i, "permukiman");
      if (r === size - 1) s.roadMask[i] = 1;
    }
  }
  return { stack: s, target: cellXY(s, mid, mid) };
}
