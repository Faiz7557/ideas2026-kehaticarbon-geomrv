import { MinHeap } from "./heap";

const SQRT2 = Math.SQRT2;
const DR = [-1, -1, -1, 0, 0, 1, 1, 1];
const DC = [-1, 0, 1, -1, 1, -1, 0, 1];
const LEN = [SQRT2, 1, SQRT2, 1, 1, SQRT2, 1, SQRT2];

/**
 * Minimum cumulative cost over an 8-connected grid (Dijkstra), equivalent to skimage MCP_Geometric:
 * a step from a to b costs len * (cost[a] + cost[b]) / 2, len = 1 or sqrt(2). Infinite cells are walls.
 * `prev[i]` is the predecessor index (-1 at sources/unreached).
 */
export function mcp(costs: Float64Array, w: number, h: number, sources: Uint8Array): { cum: Float64Array; prev: Int32Array } {
  const n = w * h;
  const cum = new Float64Array(n).fill(Infinity);
  const prev = new Int32Array(n).fill(-1);
  const done = new Uint8Array(n);
  const heap = new MinHeap(Math.max(1024, n >> 2));
  for (let i = 0; i < n; i++) {
    if (sources[i] && Number.isFinite(costs[i])) {
      cum[i] = 0;
      heap.push(0, i);
    }
  }
  while (heap.pop()) {
    const i = heap.lastVal;
    if (done[i]) continue;
    done[i] = 1;
    const r = (i / w) | 0;
    const c = i - r * w;
    const ci = costs[i];
    const base = cum[i];
    for (let k = 0; k < 8; k++) {
      const rr = r + DR[k];
      const cc = c + DC[k];
      if (rr < 0 || rr >= h || cc < 0 || cc >= w) continue;
      const j = rr * w + cc;
      if (done[j]) continue;
      const cj = costs[j];
      if (!Number.isFinite(cj)) continue;
      const v = base + (LEN[k] * (ci + cj)) / 2;
      if (v < cum[j]) {
        cum[j] = v;
        prev[j] = i;
        heap.push(v, j);
      }
    }
  }
  return { cum, prev };
}

/** Path from `idx` back to its source (inclusive), following `prev`. */
export function traceback(prev: Int32Array, idx: number): number[] {
  const path = [idx];
  let i = idx;
  while (prev[i] !== -1) {
    i = prev[i];
    path.push(i);
  }
  return path;
}
