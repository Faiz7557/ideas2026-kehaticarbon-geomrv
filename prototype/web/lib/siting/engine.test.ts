import { describe, expect, it } from "vitest";
import { runSiting } from "./engine";
import { CLASS_NAMES, DEFAULT_PRICES, cellXY, emptyStack, forestTegalanStack, setClass } from "./synthetic";
import { COMPONENTS, DEFAULT_PARAMS, HARD, type CostStack, type SitingParams } from "./types";

const params = (targetXY: [number, number], over: Partial<SitingParams> = {}): SitingParams => ({ ...DEFAULT_PARAMS, targetXY, ...over });

function cellsOf(stack: CostStack, padXY: [number, number][]): number[] {
  const [x0, y0] = padXY[0], [x1, y1] = padXY[2];
  const out: number[] = [];
  for (let x = x0 + 10; x < x1; x += 20)
    for (let y = y1 + 10; y < y0; y += 20) {
      const c = Math.floor((x - stack.originX) / 20), r = Math.floor((stack.originY - y) / 20);
      out.push(r * stack.width + c);
    }
  return out;
}

function uniform(size: number, name: "tegalan" | "sawah" = "tegalan", lsd = false): CostStack {
  const s = emptyStack(size, size);
  for (let i = 0; i < size * size; i++) setClass(s, i, name, { lsd });
  return s;
}

describe("runSiting on forest/tegalan landscape", () => {
  const { stack, target } = forestTegalanStack();
  const res = runSiting(stack, DEFAULT_PRICES, params(target), CLASS_NAMES);

  it("test_best_option_avoids_forest", () => {
    expect(res.status).toBe("ok");
    expect(res.options[1].areaForestHa).toBe(0);
  });

  it("test_conventional_is_nearest_valid", () => {
    const k = res.options[0];
    expect(k.label).toBe("K");
    for (const o of res.options.slice(1)) expect(k.distToTargetM).toBeLessThanOrEqual(o.distToTargetM);
  });

  it("test_constraint_cells_never_in_pad", () => {
    for (const o of res.options) for (const i of cellsOf(stack, o.padXY)) expect(stack.hardConstraint[i]).toBe(0);
  });

  it("test_rejected_counts_by_reason", () => {
    expect(res.rejectedCounts.permukiman).toBeGreaterThan(0);
  });

  it("test_cost_components_sum_to_total", () => {
    for (const o of res.options) {
      const sum = COMPONENTS.reduce((s, k) => s + o.costComponents[k], 0);
      expect(sum).toBeCloseTo(o.costRp, 0);
    }
  });

  it("test_labels_K_A_B_C_and_well_debt_includes_diesel", () => {
    const r = runSiting(stack, DEFAULT_PRICES, params(target, { dieselT: 214.4 }), CLASS_NAMES);
    expect(r.options.map((o) => o.label)).toEqual(["K", "A", "B", "C"]);
    for (const o of r.options) expect(o.wellDebtT - o.co2LossT).toBeCloseTo(214.4, 6);
    const costs = r.options.slice(1).map((o) => o.costRp);
    expect(costs).toEqual([...costs].sort((a, b) => a - b));
  });
});

describe("runSiting edge cases", () => {
  it("test_no_feasible_site", () => {
    const s = uniform(60);
    s.hardConstraint.fill(HARD.water);
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 30, 30)), CLASS_NAMES);
    expect(r.status).toBe("no_feasible_site");
    expect(r.rejectedCounts.air).toBeGreaterThan(0);
  });

  it("test_already_optimal_on_uniform_cost", () => {
    const s = uniform(120);
    s.roadMask.fill(1);
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 60, 60)), CLASS_NAMES);
    expect(r.alreadyOptimal).toBe(true);
  });

  it("test_reach_zero_only_target_cell", () => {
    const s = uniform(60);
    s.roadMask.fill(1);
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 30, 30), { reachM: 0 }), CLASS_NAMES);
    expect(r.options).toHaveLength(1);
    expect(r.options[0].distToTargetM).toBe(0);
  });

  it("test_pad_area_within_0_15ha", () => {
    const s = uniform(80);
    s.roadMask.fill(1);
    for (const ha of [2.5, 3.5]) {
      const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 40, 40), { padHa: ha, reachM: 200 }), CLASS_NAMES);
      expect(Math.abs(r.options[0].areaTotalHa - ha)).toBeLessThanOrEqual(0.15);
    }
  });

  it("test_existing_road_cells_cost_zero", () => {
    const s = uniform(60);
    for (let c = 0; c < 60; c++) s.roadMask[30 * 60 + c] = 1;
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 30, 30), { reachM: 0 }), CLASS_NAMES);
    expect(r.options[0].roadLengthM).toBe(0);
    expect(r.options[0].roadXY).toBeNull();
  });

  it("test_new_road_never_crosses_water_or_builtup", () => {
    // River at row 30 with a single bridge (road cell) at column 5; road network is on the southern row.
    const size = 60;
    const s = uniform(size);
    for (let c = 0; c < size; c++) {
      s.hardConstraint[30 * size + c] = HARD.water;
      s.classId[30 * size + c] = 0;
      s.roadMask[(size - 1) * size + c] = 1;
    }
    s.roadMask[30 * size + 5] = 1;
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 10, 45), { reachM: 0 }), CLASS_NAMES);
    const road = r.options[0].roadXY!;
    expect(road).not.toBeNull();
    for (const [x, y] of road) {
      const c = Math.floor((x - s.originX) / 20), row = Math.floor((s.originY - y) / 20);
      const i = row * size + c;
      if (s.roadMask[i] === 0) expect(s.hardConstraint[i]).not.toBe(HARD.water);
    }
    expect(r.options[0].roadLengthM).toBeGreaterThan(20 * 30);
  });

  it("test_new_road_area_counted_once", () => {
    const s = uniform(60);
    for (let c = 0; c < 60; c++) s.roadMask[59 * 60 + c] = 1;
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 20, 30), { reachM: 0 }), CLASS_NAMES);
    const o = r.options[0];
    const padHa = 64 * 0.04;
    expect(o.areaTotalHa).toBeCloseTo(padHa + (o.roadLengthM * 10) / 10_000, 6);
    // The road starts at the pad centre (row 20) but only cells below the pad (rows 24..58) are new road.
    expect(o.roadLengthM).toBeCloseTo(35 * 20, 6);
  });

  it("test_nearest_lsd80_rule", () => {
    const s = uniform(100);
    s.roadMask.fill(1);
    for (let r = 0; r < 100; r++) for (let c = 70; c < 100; c++) setClass(s, r * 100 + c, "sawah", { lsd: true });
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 50, 50), { conventionalRule: "nearest_lsd80", padHa: 3.5 }), CLASS_NAMES);
    expect(r.options[0].areaLsdHa / r.options[0].areaTotalHa).toBeGreaterThanOrEqual(0.8);
    const none = runSiting(uniform(100), DEFAULT_PRICES, params(cellXY(s, 50, 50), { conventionalRule: "nearest_lsd80" }), CLASS_NAMES);
    expect(none.status).toBe("no_feasible_site");
  });

  it("test_carbon_price_changes_ranking", () => {
    // Kebun campur (high carbon, not forest) beside the road vs tegalan behind a ~15-cell access road
    // through the kebun belt. Water east of the belt keeps tegalan away from the road.
    const size = 120;
    const s = uniform(size);
    for (let c = 0; c < 40; c++) s.roadMask[(size - 1) * size + c] = 1;
    for (let r = 104; r < size; r++) for (let c = 0; c < 40; c++) setClass(s, r * size + c, "kebun_campur");
    for (let r = 100; r < size; r++)
      for (let c = 40; c < size; c++) {
        s.hardConstraint[r * size + c] = HARD.water;
        s.classId[r * size + c] = 0;
      }
    const target = cellXY(s, 95, 30);
    const run = (carbonRpT: number) =>
      runSiting(s, { ...DEFAULT_PRICES, carbonRpT }, params(target, { reachM: 600 }), CLASS_NAMES).options[1];
    const low = run(40_000);
    const high = run(208_600);
    const kebun = CLASS_NAMES.indexOf("kebun_campur");
    const padKebun = (o: typeof low) => cellsOf(s, o.padXY).filter((i) => s.classId[i] === kebun).length;
    expect(padKebun(low)).toBeGreaterThan(0);
    expect(padKebun(high)).toBe(0);
    expect(high.roadLengthM).toBeGreaterThan(0);
  });

  it("test_runtime_under_3s_on_900x900", () => {
    const size = 900;
    const s = uniform(size);
    for (let c = 0; c < size; c++) s.roadMask[(size - 1) * size + c] = 1;
    for (let r = 0; r < size; r += 3) for (let c = 0; c < size / 2; c++) setClass(s, r * size + c, "kebun_campur");
    const r = runSiting(s, DEFAULT_PRICES, params(cellXY(s, 450, 450)), CLASS_NAMES);
    expect(r.status).toBe("ok");
    expect(r.computeMs).toBeLessThan(3000);
  }, 20_000);
});
