import proj4 from "proj4";
import type { SitingResult } from "./types";

export const UTM49S = "+proj=utm +zone=49 +south +datum=WGS84 +units=m +no_defs";

export function toUtm(lonLat: [number, number]): [number, number] {
  return proj4("EPSG:4326", UTM49S, lonLat) as [number, number];
}

export function toLonLat(xy: [number, number]): [number, number] {
  const [lon, lat] = proj4(UTM49S, "EPSG:4326", xy) as [number, number];
  return [Math.round(lon * 1e7) / 1e7, Math.round(lat * 1e7) / 1e7];
}

/** Same result with pad/road geometry converted to EPSG:4326 lon/lat. */
export function resultToLonLat(r: SitingResult): SitingResult {
  return {
    ...r,
    options: r.options.map((o) => ({
      ...o,
      padXY: o.padXY.map(toLonLat),
      roadXY: o.roadXY ? o.roadXY.map(toLonLat) : null,
    })),
  };
}
