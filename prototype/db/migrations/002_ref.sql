-- 002_ref.sql
CREATE TABLE IF NOT EXISTS ref.aoi (
  id            text PRIMARY KEY,                 -- 'bjn' | 'blr'
  name          text NOT NULL,
  geom          geometry(Polygon,4326) NOT NULL,
  crs_work      int  NOT NULL DEFAULT 32749,
  scenario      text NOT NULL,                    -- 'lsd_jawa' | 'hutan_jati'
  note          text NOT NULL,                    -- "Batas AOI perkiraan ..."
  provenance    provenance NOT NULL DEFAULT 'demo'
);

CREATE TABLE IF NOT EXISTS ref.data_source (
  id            text PRIMARY KEY,                 -- 'pc_s2_l2a', 'esa_worldcover_2021', ...
  name          text NOT NULL,
  provider      text NOT NULL,
  url           text NOT NULL,
  license       text NOT NULL,
  acquired_on   date,
  provenance    provenance NOT NULL,
  note          text
);

CREATE TABLE IF NOT EXISTS ref.raster_layer (
  id            text PRIMARY KEY,                 -- '<aoi>:<kind>:<version>'
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  kind          raster_kind NOT NULL,
  version       text NOT NULL,                    -- 'v0-2026-12-02'
  format        text NOT NULL CHECK (format IN ('pmtiles','cog')),  -- pmtiles = tampilan; cog = analisis (cost_stack, inspect)
  url           text NOT NULL,                    -- URL publik bucket cogs
  res_m         numeric NOT NULL,
  units         text NOT NULL,                    -- 'tC/ha', 'Rp/ha', '-'
  bands         jsonb NOT NULL DEFAULT '[]',      -- cost_stack (kontrak TRD §6.1): ["in_forest","in_lsd","co2_loss_t_ha","bio_index","slope_deg","hard_constraint","road_mask","class_id"]
  legend        jsonb NOT NULL DEFAULT '{}',      -- {"stops":[[0,"#F5F1E3"],[110,"#1D5C3C"]],"labels_id":[...],"labels_en":[...]} (colormap sudah dibakar ke PMTiles)
  source_ids    text[] NOT NULL DEFAULT '{}',
  provenance    provenance NOT NULL,
  is_active     boolean NOT NULL DEFAULT true,
  created_at    timestamptz NOT NULL DEFAULT now(),
  UNIQUE (aoi_id, kind, version)
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_raster_active ON ref.raster_layer(aoi_id, kind) WHERE is_active;

CREATE TABLE IF NOT EXISTS ref.carbon_class (
  id            text PRIMARY KEY,                 -- 'hutan_tanaman','kebun_campur','semak_kering','rumput','sawah','tegalan','permukiman','tanah_terbuka','semak_basah'
  code          smallint UNIQUE NOT NULL CHECK (code BETWEEN 1 AND 9),  -- nilai band class_id (TRD §5.5); 0 = kendala
  name_id       text NOT NULL,
  name_en       text NOT NULL,
  tc_ha         numeric NOT NULL,                 -- total (AGB+BGB), tC/ha
  uncertainty_pct numeric,                        -- U% FRL
  worldcover_codes int[] NOT NULL,
  condition     text,                             -- 'in_forest' | 'out_forest' | 'in_lsd' | 'out_lsd' | null
  is_constraint boolean NOT NULL DEFAULT false,
  source_ref    text NOT NULL,                    -- 'KLHK 2022 Tabel 7; KB F-12'
  provenance    provenance NOT NULL DEFAULT 'fakta'
);

CREATE TABLE IF NOT EXISTS ref.parameter (
  key           text PRIMARY KEY,                 -- lihat TRD §6.1
  value         numeric NOT NULL,
  low           numeric,
  high          numeric,
  unit          text NOT NULL,
  label_id      text NOT NULL,
  label_en      text NOT NULL,
  source_ref    text NOT NULL,
  provenance    provenance NOT NULL,
  version       int NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS ref.zone (
  id            bigserial PRIMARY KEY,
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  kind          zone_kind NOT NULL,
  name          text,
  geom          geometry(MultiPolygon,4326) NOT NULL,
  attrs         jsonb NOT NULL DEFAULT '{}',
  source_id     text REFERENCES ref.data_source(id),
  provenance    provenance NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_zone_geom ON ref.zone USING gist(geom);
CREATE INDEX IF NOT EXISTS ix_zone_aoi_kind ON ref.zone(aoi_id, kind);

CREATE TABLE IF NOT EXISTS ref.road (
  id            bigserial PRIMARY KEY,
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  highway       text,                             -- tag OSM
  geom          geometry(MultiLineString,4326) NOT NULL,
  source_id     text REFERENCES ref.data_source(id),
  provenance    provenance NOT NULL DEFAULT 'fakta'
);
CREATE INDEX IF NOT EXISTS ix_road_geom ON ref.road USING gist(geom);

CREATE TABLE IF NOT EXISTS ref.validation_run (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  model_version text NOT NULL,
  method        text NOT NULL,                    -- 'spatial_block_cv_2km_5fold vs ESA CCI'
  n_samples     int NOT NULL,
  r2            numeric NOT NULL,
  rmse          numeric NOT NULL,                 -- t/ha
  bias          numeric NOT NULL,                 -- t/ha
  coverage90    numeric NOT NULL,                 -- 0..1
  gate_r2_min   numeric NOT NULL DEFAULT 0.6,
  gate_cov_min  numeric NOT NULL DEFAULT 0.9,
  passed        boolean GENERATED ALWAYS AS (r2 >= gate_r2_min AND coverage90 >= gate_cov_min) STORED,
  reference     text NOT NULL,                    -- 'ESA CCI v6 2022 (bukan plot lapangan)'
  gedi_check    jsonb,                            -- {"r2":..,"bias":..} bila tersedia
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS ref.change_candidate (
  id            bigserial PRIMARY KEY,
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  period_a      daterange NOT NULL,
  period_b      daterange NOT NULL,
  geom          geometry(MultiPolygon,4326) NOT NULL,
  area_ha       numeric NOT NULL,
  min_lr_db     numeric NOT NULL,
  created_at    timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_change_geom ON ref.change_candidate USING gist(geom);

CREATE TABLE IF NOT EXISTS ref.kehati_inventory (     -- Tabel II paper, untuk /trust
  site          text PRIMARY KEY,                 -- 'Jombang', 'Blitar'
  inventory     text NOT NULL,
  shannon_h     numeric NOT NULL,
  kgc_per_tree_kajian numeric NOT NULL,
  kgc_per_tree_reanalysis numeric NOT NULL,
  stock_tc_kajian numeric NOT NULL,
  stock_tc_reanalysis numeric NOT NULL,
  note          text NOT NULL
);
