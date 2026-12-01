"use client";

import "maplibre-gl/dist/maplibre-gl.css";
import maplibregl, { type GeoJSONSource, type Map as MLMap } from "maplibre-gl";
import { Protocol } from "pmtiles";
import { useEffect, useRef } from "react";
import { hatchImage } from "./hatch";

export interface MapFeature {
  id: string;
  kind: "pad" | "road" | "target" | "alert" | "permit" | "site";
  color: string;
  geojson: GeoJSON.Geometry;
  dashed?: boolean;
  label?: string;
}

export interface GeoMapProps {
  bbox: [number, number, number, number];
  raster?: { url: string; opacity?: number } | null;
  zones?: GeoJSON.FeatureCollection | null;
  features?: MapFeature[];
  selectedId?: string | null;
  reachM?: number;
  onPick?: (lonLat: [number, number]) => void;
  onSelect?: (id: string) => void;
}

let protocolAdded = false;
const BASEMAP = "https://tiles.openfreemap.org/styles/positron";
const EMPTY: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] };
const ATTRIBUTION = "© OpenStreetMap · ESA WorldCover · Copernicus Sentinel · OpenFreeMap";

function featureCollection(features: MapFeature[], selectedId?: string | null): GeoJSON.FeatureCollection {
  return {
    type: "FeatureCollection",
    features: features.map((f) => ({
      type: "Feature",
      id: f.id,
      geometry: f.geojson,
      properties: { id: f.id, kind: f.kind, color: f.color, dashed: !!f.dashed, selected: f.id === selectedId, label: f.label ?? "" },
    })),
  };
}

function circle(center: [number, number], radiusM: number): GeoJSON.Polygon {
  const pts: [number, number][] = [];
  const lat = (center[1] * Math.PI) / 180;
  for (let i = 0; i <= 64; i++) {
    const a = (i / 64) * 2 * Math.PI;
    pts.push([center[0] + (radiusM * Math.cos(a)) / (111_320 * Math.cos(lat)), center[1] + (radiusM * Math.sin(a)) / 110_540]);
  }
  return { type: "Polygon", coordinates: [pts] };
}

export default function GeoMap({ bbox, raster, zones, features = [], selectedId, reachM, onPick, onSelect }: GeoMapProps) {
  const el = useRef<HTMLDivElement>(null);
  const map = useRef<MLMap | null>(null);
  const ready = useRef(false);
  const cb = useRef({ onPick, onSelect });
  useEffect(() => {
    cb.current = { onPick, onSelect };
  }, [onPick, onSelect]);

  useEffect(() => {
    if (!protocolAdded) {
      maplibregl.addProtocol("pmtiles", new Protocol().tile);
      protocolAdded = true;
    }
    const m = new maplibregl.Map({ container: el.current!, style: BASEMAP, bounds: bbox, fitBoundsOptions: { padding: 24 }, attributionControl: false });
    m.addControl(new maplibregl.AttributionControl({ compact: true, customAttribution: ATTRIBUTION }));
    m.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    map.current = m;
    m.on("load", () => {
      m.addImage("hatch-lsd", hatchImage("#B86E00"));
      m.addImage("hatch-demo", hatchImage("#6B6E76"));
      m.addSource("zones", { type: "geojson", data: EMPTY });
      m.addSource("features", { type: "geojson", data: EMPTY });
      m.addSource("reach", { type: "geojson", data: EMPTY });
      m.addLayer({ id: "z-settle", type: "fill", source: "zones", filter: ["==", ["get", "kind"], "permukiman"], paint: { "fill-color": "#6B6E76", "fill-opacity": 0.35 } });
      m.addLayer({ id: "z-lsd", type: "fill", source: "zones", filter: ["==", ["get", "kind"], "lsd"], paint: { "fill-pattern": "hatch-lsd", "fill-opacity": 0.6 } });
      m.addLayer({ id: "z-lsd-line", type: "line", source: "zones", filter: ["==", ["get", "kind"], "lsd"], paint: { "line-color": "#B86E00", "line-width": 1 } });
      m.addLayer({ id: "z-forest", type: "line", source: "zones", filter: ["==", ["get", "kind"], "kawasan_hutan"], paint: { "line-color": "#1D5C3C", "line-width": 1.5, "line-dasharray": [3, 2] } });
      m.addLayer({ id: "z-bank", type: "line", source: "zones", filter: ["==", ["get", "kind"], "bank_kehati"], paint: { "line-color": "#0B6F64", "line-width": 2, "line-dasharray": [1, 1] } });
      m.addLayer({ id: "reach", type: "line", source: "reach", paint: { "line-color": "#17191C", "line-width": 1, "line-dasharray": [2, 3] } });
      const poly = ["any", ["==", ["get", "kind"], "pad"], ["==", ["get", "kind"], "alert"], ["==", ["get", "kind"], "permit"], ["==", ["get", "kind"], "site"]];
      m.addLayer({ id: "f-fill", type: "fill", source: "features", filter: poly as never, paint: { "fill-color": ["get", "color"], "fill-opacity": 0.3 } });
      m.addLayer({ id: "f-halo", type: "line", source: "features", filter: ["all", poly, ["get", "selected"]] as never, paint: { "line-color": "#FFFFFF", "line-width": 6 } });
      m.addLayer({ id: "f-outline", type: "line", source: "features", filter: poly as never, paint: { "line-color": ["get", "color"], "line-width": ["case", ["get", "selected"], 3, 2] } });
      m.addLayer({ id: "f-road-casing", type: "line", source: "features", filter: ["==", ["get", "kind"], "road"], paint: { "line-color": "#FFFFFF", "line-width": 5 } });
      m.addLayer({ id: "f-road", type: "line", source: "features", filter: ["all", ["==", ["get", "kind"], "road"], ["!", ["get", "dashed"]]], paint: { "line-color": ["get", "color"], "line-width": 3 } });
      m.addLayer({ id: "f-road-dash", type: "line", source: "features", filter: ["all", ["==", ["get", "kind"], "road"], ["get", "dashed"]], paint: { "line-color": ["get", "color"], "line-width": 3, "line-dasharray": [2, 1.5] } });
      m.addLayer({ id: "f-target", type: "circle", source: "features", filter: ["==", ["get", "kind"], "target"], paint: { "circle-radius": 6, "circle-color": "#17191C", "circle-stroke-color": "#FFFFFF", "circle-stroke-width": 2 } });
      m.addLayer({ id: "f-label", type: "symbol", source: "features", filter: ["!=", ["get", "label"], ""], layout: { "text-field": ["get", "label"], "text-size": 13, "text-font": ["Noto Sans Bold"], "text-offset": [0, -1.2] }, paint: { "text-color": "#17191C", "text-halo-color": "#FFFFFF", "text-halo-width": 2 } });
      ready.current = true;
      m.fire("kc:ready");
    });
    m.on("click", (e) => {
      const hit = m.queryRenderedFeatures(e.point, { layers: ["f-fill", "f-target"] })[0];
      if (hit?.properties?.id && cb.current.onSelect) cb.current.onSelect(String(hit.properties.id));
      else cb.current.onPick?.([e.lngLat.lng, e.lngLat.lat]);
    });
    return () => {
      ready.current = false;
      m.remove();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const bboxKey = bbox.map((v) => v.toFixed(5)).join(",");
  useEffect(() => {
    map.current?.fitBounds(bbox, { padding: 24, duration: 400 });
  }, [bboxKey]); // eslint-disable-line react-hooks/exhaustive-deps

  // Raster overlay below vector layers.
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const apply = () => {
      if (m.getLayer("raster")) m.removeLayer("raster");
      if (m.getSource("raster")) m.removeSource("raster");
      if (!raster) return;
      m.addSource("raster", { type: "raster", url: raster.url, tileSize: 256 });
      m.addLayer({ id: "raster", type: "raster", source: "raster", paint: { "raster-opacity": raster.opacity ?? 0.75, "raster-resampling": "nearest" } }, "z-settle");
    };
    if (ready.current) apply();
    else m.once("kc:ready", apply);
  }, [raster?.url, raster?.opacity]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const apply = () => (m.getSource("zones") as GeoJSONSource | undefined)?.setData(zones ?? EMPTY);
    if (ready.current) apply();
    else m.once("kc:ready", apply);
  }, [zones]);

  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const apply = () => {
      (m.getSource("features") as GeoJSONSource | undefined)?.setData(featureCollection(features, selectedId));
      const target = features.find((f) => f.kind === "target");
      const reach = target && reachM ? circle((target.geojson as GeoJSON.Point).coordinates as [number, number], reachM) : null;
      (m.getSource("reach") as GeoJSONSource | undefined)?.setData(reach ? { type: "Feature", geometry: reach, properties: {} } : EMPTY);
    };
    if (ready.current) apply();
    else m.once("kc:ready", apply);
  }, [features, selectedId, reachM]);

  return <div ref={el} className="h-full w-full" role="application" aria-label="Peta" />;
}
