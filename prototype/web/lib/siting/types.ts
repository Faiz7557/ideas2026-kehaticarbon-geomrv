// Smart Siting contracts (TRD §6.2, Plan Task 1.8). Coordinates are EPSG:32749 metres unless noted.

export const CELL_M = 20;
export const CELL_HA = 0.04;
export const CO2_PER_C = 44 / 12;
export const ENGINE_VERSION = "siting-ts-1.0.0";

/** hard_constraint band encoding (DECISIONS 2026-12-01): 0 none, 1 settlement + buffer, 2 water, 3 other/no class. */
export const HARD = { none: 0, settlement: 1, water: 2, other: 3 } as const;
/** class_id code for built-up (TRD §5.5): new roads may not cross it. */
export const BUILT_CLASS = 7;

export type Band = Float32Array | Uint8Array;

export interface CostStack {
  inForest: Band;
  inLsd: Band;
  co2LossTHa: Band;
  bioIndex: Band;
  slopeDeg: Band;
  hardConstraint: Band;
  roadMask: Band;
  classId: Band;
  width: number;
  height: number;
  originX: number; // top-left corner x
  originY: number; // top-left corner y
  cellM: 20;
  epsg: 32749;
}

export interface Prices {
  pnbpRpHaYr: number;
  permitYears: number;
  discount: number;
  carbonRpT: number;
  lsdRatio: number;
  landRpHa: number;
  vBioRpHa: number;
  constrRpHa: number;
  maxSlopeDeg: number;
}

export interface SitingParams {
  targetXY: [number, number];
  reachM: number;
  padHa: number;
  roadWidthM: number;
  roadSearchM: number;
  includeLsd: boolean;
  includeForest: boolean;
  conventionalRule: "nearest" | "nearest_lsd80";
  dieselT: number;
}

export const DEFAULT_PARAMS: Omit<SitingParams, "targetXY"> = {
  reachM: 1500,
  padHa: 2.5,
  roadWidthM: 10,
  roadSearchM: 3000,
  includeLsd: true,
  includeForest: true,
  conventionalRule: "nearest",
  dieselT: 0,
};

export type CostComponent = "pnbp" | "karbon" | "lsd" | "bio" | "konstruksi";
export const COMPONENTS: CostComponent[] = ["pnbp", "karbon", "lsd", "bio", "konstruksi"];

export interface SiteOption {
  rank: number;
  label: "K" | "A" | "B" | "C";
  padXY: [number, number][];
  roadXY: [number, number][] | null;
  areaTotalHa: number;
  areaForestHa: number;
  areaLsdHa: number;
  areaByClass: Record<string, number>;
  co2LossT: number;
  wellDebtT: number;
  costRp: number;
  costComponents: Record<CostComponent, number>;
  roadLengthM: number;
  distToTargetM: number;
}

export interface SitingResult {
  status: "ok" | "no_feasible_site";
  options: SiteOption[];
  rejectedCounts: Record<string, number>;
  alreadyOptimal: boolean;
  computeMs: number;
  engineVersion: string;
}

/** Present value of 1/yr for n years at rate r (parity with api/app/engines/units.py). */
export function annuity(n: number, r: number): number {
  return r === 0 ? n : (1 - Math.pow(1 + r, -n)) / r;
}
