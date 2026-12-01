/// <reference lib="webworker" />
import { readCostWindow, SitingError } from "@/lib/siting/cog-window";
import { runSiting } from "@/lib/siting/engine";
import { resultToLonLat, toUtm } from "@/lib/siting/geo";
import type { Prices, SitingParams, SitingResult } from "@/lib/siting/types";

export interface SitingRequest {
  aoi: string;
  targetLonLat: [number, number];
  params: Omit<SitingParams, "targetXY">;
  prices: Prices;
  classNames: string[];
  costStackUrl: string;
}

export type SitingResponse = { result: SitingResult } | { error: "target_outside_aoi" | "cog_unreadable" | "engine_error"; detail?: string };

self.onmessage = async (e: MessageEvent<SitingRequest>) => {
  const t0 = performance.now();
  const { targetLonLat, params, prices, classNames, costStackUrl } = e.data;
  try {
    const targetXY = toUtm(targetLonLat);
    const stack = await readCostWindow(costStackUrl, targetXY, params.reachM + params.roadSearchM);
    const result = runSiting(stack, prices, { ...params, targetXY }, classNames);
    // compute_ms includes the COG window download (TRD §6.2 performance note).
    const msg: SitingResponse = { result: { ...resultToLonLat(result), computeMs: Math.round(performance.now() - t0) } };
    self.postMessage(msg);
  } catch (err) {
    const msg: SitingResponse =
      err instanceof SitingError ? { error: err.code } : { error: "engine_error", detail: err instanceof Error ? err.message : String(err) };
    self.postMessage(msg);
  }
};
