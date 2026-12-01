import { describe, expect, it } from "vitest";
import { mcp, traceback } from "./mcp";

function bellmanFord(costs: Float64Array, w: number, h: number, sources: Uint8Array): Float64Array {
  const n = w * h;
  const d = new Float64Array(n).fill(Infinity);
  for (let i = 0; i < n; i++) if (sources[i] && Number.isFinite(costs[i])) d[i] = 0;
  for (let iter = 0; iter < n; iter++) {
    let changed = false;
    for (let i = 0; i < n; i++) {
      if (!Number.isFinite(d[i])) continue;
      const r = Math.floor(i / w), c = i % w;
      for (let dr = -1; dr <= 1; dr++)
        for (let dc = -1; dc <= 1; dc++) {
          if (!dr && !dc) continue;
          const rr = r + dr, cc = c + dc;
          if (rr < 0 || rr >= h || cc < 0 || cc >= w) continue;
          const j = rr * w + cc;
          if (!Number.isFinite(costs[j])) continue;
          const len = dr && dc ? Math.SQRT2 : 1;
          const v = d[i] + (len * (costs[i] + costs[j])) / 2;
          if (v < d[j] - 1e-12) { d[j] = v; changed = true; }
        }
    }
    if (!changed) break;
  }
  return d;
}

function lcg(seed: number) {
  let s = seed;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32);
}

describe("mcp", () => {
  it("mcp_matches_bruteforce_on_10x10", () => {
    const rand = lcg(2026);
    const w = 10, h = 10;
    const costs = new Float64Array(w * h).map(() => (rand() < 0.1 ? Infinity : 1 + rand() * 9));
    const sources = new Uint8Array(w * h);
    sources[0] = 1;
    costs[0] = 1;
    sources[57] = 1;
    costs[57] = 2;
    const { cum } = mcp(costs, w, h, sources);
    const ref = bellmanFord(costs, w, h, sources);
    for (let i = 0; i < w * h; i++) {
      if (Number.isFinite(ref[i])) expect(cum[i]).toBeCloseTo(ref[i], 9);
      else expect(cum[i]).toBe(Infinity);
    }
  });

  it("diagonal_step_costs_sqrt2", () => {
    const costs = new Float64Array(9).fill(Infinity);
    costs[0] = 1;
    costs[4] = 1;
    const sources = new Uint8Array(9);
    sources[0] = 1;
    const { cum, prev } = mcp(costs, 3, 3, sources);
    expect(cum[4]).toBeCloseTo(Math.SQRT2, 12);
    expect(traceback(prev, 4)).toEqual([4, 0]);
  });

  it("infinite_cells_unreachable", () => {
    // A wall column splits the grid.
    const w = 5, h = 3;
    const costs = new Float64Array(w * h).fill(1);
    for (let r = 0; r < h; r++) costs[r * w + 2] = Infinity;
    const sources = new Uint8Array(w * h);
    sources[0] = 1;
    const { cum } = mcp(costs, w, h, sources);
    expect(cum[4]).toBe(Infinity);
    expect(Number.isFinite(cum[1])).toBe(true);
  });
});
