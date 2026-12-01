import { fromArrayBuffer, fromUrl, type GeoTIFF } from "geotiff";
import type { Band, CostStack } from "./types";

// Band order contract (TRD §6.1, ref.raster_layer.bands).
export const BANDS = ["in_forest", "in_lsd", "co2_loss_t_ha", "bio_index", "slope_deg", "hard_constraint", "road_mask", "class_id"] as const;

const cache = new Map<string, Promise<GeoTIFF>>();

/** Opens a COG by URL (HTTP range requests) or from bytes; cached per source for the worker's lifetime. */
export function openCog(source: string | ArrayBuffer, key?: string): Promise<GeoTIFF> {
  const k = key ?? (typeof source === "string" ? source : "buffer");
  let p = cache.get(k);
  if (!p) {
    p = typeof source === "string" ? fromUrl(source) : fromArrayBuffer(source);
    cache.set(k, p);
  }
  return p;
}

export class SitingError extends Error {
  constructor(public code: "target_outside_aoi" | "cog_unreadable") {
    super(code);
  }
}

/** Reads the 8-band window of radius `radiusM` around `centerXY` (EPSG:32749), clipped to the raster. */
export async function readCostWindow(source: string | ArrayBuffer, centerXY: [number, number], radiusM: number, key?: string): Promise<CostStack> {
  let tiff: GeoTIFF;
  try {
    tiff = await openCog(source, key);
  } catch {
    throw new SitingError("cog_unreadable");
  }
  const img = await tiff.getImage();
  const [minX, minY, maxX, maxY] = img.getBoundingBox();
  const [resX] = img.getResolution();
  const cell = Math.abs(resX);
  const [cx, cy] = centerXY;
  if (cx < minX || cx > maxX || cy < minY || cy > maxY) throw new SitingError("target_outside_aoi");

  const W = img.getWidth(), H = img.getHeight();
  const x0 = Math.max(0, Math.floor((cx - radiusM - minX) / cell));
  const x1 = Math.min(W, Math.ceil((cx + radiusM - minX) / cell));
  const y0 = Math.max(0, Math.floor((maxY - (cy + radiusM)) / cell));
  const y1 = Math.min(H, Math.ceil((maxY - (cy - radiusM)) / cell));
  const rasters = (await img.readRasters({ window: [x0, y0, x1, y1], interleave: false })) as unknown as Band[];
  if (rasters.length < BANDS.length) throw new SitingError("cog_unreadable");
  const [inForest, inLsd, co2LossTHa, bioIndex, slopeDeg, hardConstraint, roadMask, classId] = rasters;
  return {
    inForest, inLsd, co2LossTHa, bioIndex, slopeDeg, hardConstraint, roadMask, classId,
    width: x1 - x0,
    height: y1 - y0,
    originX: minX + x0 * cell,
    originY: maxY - y0 * cell,
    cellM: 20,
    epsg: 32749,
  };
}
