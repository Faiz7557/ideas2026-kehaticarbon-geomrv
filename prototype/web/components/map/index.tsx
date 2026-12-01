"use client";

import dynamic from "next/dynamic";

/** MapLibre needs the browser: load it client-side only (TRD §9). */
export const GeoMap = dynamic(() => import("./geo-map"), {
  ssr: false,
  loading: () => <div className="h-full w-full animate-pulse bg-rail" aria-busy="true" />,
});
export type { MapFeature, GeoMapProps } from "./geo-map";
