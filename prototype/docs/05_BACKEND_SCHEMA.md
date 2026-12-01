# 05 — Backend Schema Document

**Produk:** KehatiCarbon GeoMRV · **Versi:** 1.0 (1 Des 2026) · **Turunan dari:** `02_TRD.md` §5–§7
**Status:** **dikunci sebelum M1** (pelajaran caliber: kontrak skema mencegah kerja paralel saling menunggu). Perubahan setelah kunci hanya lewat migrasi baru dan dicatat di `## Changelog`. Persetujuan: orkestrator.

---

## 1. Prinsip

- Postgres 16 + PostGIS 3. Dua skema:
  - `ref`: hasil pipeline. Hanya ditulis pipeline (`kcpipe load`) dan seed.
  - `app`: aktivitas pengguna. Hanya ditulis API, dengan satu pengecualian: pipeline (`kcpipe load`) menulis target demo ke `app.well_target` (`provenance='demo'`).
- Geometri disimpan di **EPSG:4326** (`geometry(<Type>, 4326)`). Perhitungan luas di API/pipeline memakai UTM 49S (EPSG:32749), atau `ST_Area(geom::geography)` di SQL.
- Raster **tidak** disimpan di Postgres. Postgres hanya menyimpan registri URL COG (`ref.raster_layer`).
- Setiap baris yang tampil di UI membawa `provenance` (`fakta|estimasi|asumsi|demo`).
- ID memakai `text` yang mudah dibaca untuk data referensi (`bjn`, `T-01`) dan `uuid` (`gen_random_uuid()`) untuk data pengguna.
- Waktu memakai `timestamptz` (UTC). Tanggal domain (tanam, spud) memakai `date`.
- Migrasi: `prototype/db/migrations/NNN_name.sql`, idempoten (`IF NOT EXISTS`), dan dijalankan berurutan oleh `api/scripts/migrate.py` (tabel `public.schema_migrations`).

## 2. Tipe enum

```sql
-- 001_extensions_types.sql
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE SCHEMA IF NOT EXISTS ref;
CREATE SCHEMA IF NOT EXISTS app;

DO $$ BEGIN
  CREATE TYPE provenance AS ENUM ('fakta','estimasi','asumsi','demo');
  CREATE TYPE app_role AS ENUM ('perencana','lahan','hsse','manajer','verifikator','admin');
  CREATE TYPE zone_kind AS ENUM ('kawasan_hutan','lsd','permukiman','air','bank_kehati');
  CREATE TYPE permit_kind AS ENUM ('ppkh','kkpr');
  CREATE TYPE raster_kind AS ENUM ('s2_rgb','landcover','carbon_tc_ha','co2_loss_t_ha','agb_p05','agb_p50','agb_p95',
                                   'agb_width','bio_index','slope_deg','cost_stack','cost_preview_rp_ha','inspect');
  CREATE TYPE proposal_state AS ENUM ('draft','land_review','hsse_review','mgmt_review','approved','rejected');
  CREATE TYPE well_status AS ENUM ('planned','drilling','completed','restored');
  CREATE TYPE alert_source AS ENUM ('s1_change','gfw_integrated','demo');
  CREATE TYPE alert_severity AS ENUM ('pelanggaran','perlu_cek','pantau');
  CREATE TYPE alert_status AS ENUM ('new','triaged','confirmed','resolved','false_positive');
  CREATE TYPE restoration_account AS ENUM ('wajib','sukarela');
  CREATE TYPE restoration_status AS ENUM ('planned','planted','monitoring','passed','failed','verified');
  CREATE TYPE monitoring_method AS ENUM ('drone','plot');
  CREATE TYPE task_kind AS ENUM ('review_proposal','triage_alert','verify_restoration');
  CREATE TYPE task_state AS ENUM ('open','done','cancelled');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
```

## 3. Skema `ref` (ditulis pipeline/seed)

```sql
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
```

## 4. Skema `app` (ditulis API)

```sql
-- 003_app.sql
CREATE TABLE IF NOT EXISTS app.app_user (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  login         text UNIQUE NOT NULL,             -- 'raka@kehaticarbon.demo'
  display_name  text NOT NULL,
  role          app_role NOT NULL,
  title_id      text NOT NULL,
  title_en      text NOT NULL,
  salt          text NOT NULL,
  password_hash text NOT NULL,                    -- scrypt hex
  is_demo       boolean NOT NULL DEFAULT true,
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS app.well_target (
  id            text PRIMARY KEY,                 -- 'T-01' demo | 'U-<uuid8>' pengguna
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  name          text NOT NULL,
  geom          geometry(Point,4326) NOT NULL,
  is_retro      boolean NOT NULL DEFAULT false,   -- target retrospektif
  provenance    provenance NOT NULL DEFAULT 'demo',
  created_by    uuid REFERENCES app.app_user(id),
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS app.siting_run (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  target_id     text NOT NULL REFERENCES app.well_target(id),
  params        jsonb NOT NULL,                   -- SitingParams + harga efektif (snapshot)
  status        text NOT NULL CHECK (status IN ('ok','no_feasible_site')),
  already_optimal boolean NOT NULL DEFAULT false,
  rejected_counts jsonb NOT NULL DEFAULT '{}',    -- {"permukiman":280,"air":32,"lereng":0,"luar_aoi":0}
  carbon_source text NOT NULL CHECK (carbon_source IN ('frl_class','model_v0')),
  computed_by   text NOT NULL DEFAULT 'client' CHECK (computed_by IN ('client','server','precompute')),
  engine_version text NOT NULL,
  compute_ms    int NOT NULL,
  created_by    uuid NOT NULL REFERENCES app.app_user(id),
  created_at    timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_run_target ON app.siting_run(target_id, created_at DESC);

CREATE TABLE IF NOT EXISTS app.siting_option (
  run_id        uuid NOT NULL REFERENCES app.siting_run(id) ON DELETE CASCADE,
  rank          smallint NOT NULL CHECK (rank BETWEEN 0 AND 3),   -- 0 = konvensional
  pad_geom      geometry(Polygon,4326) NOT NULL,
  road_geom     geometry(LineString,4326),        -- null bila pad menempel jalan
  area_total_ha numeric NOT NULL,
  area_forest_ha numeric NOT NULL,
  area_lsd_ha   numeric NOT NULL,
  label         char(1) NOT NULL,                 -- 'K' (rank 0), 'A','B','C' (rank 1..3)
  area_by_class jsonb NOT NULL,                   -- {"hutan_tanaman":0.5,"kebun_campur":1.0,...}
  co2_loss_t    numeric NOT NULL,                 -- karbon lahan
  well_debt_t   numeric NOT NULL,                 -- co2_loss_t + solar (TRD §6.2)
  cost_rp       numeric NOT NULL,
  cost_components jsonb NOT NULL,                 -- {"pnbp":..,"karbon":..,"lsd":..,"bio":..,"konstruksi":..}
  road_length_m numeric NOT NULL,
  dist_to_target_m numeric NOT NULL,
  PRIMARY KEY (run_id, rank)
);

CREATE TABLE IF NOT EXISTS app.proposal (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  run_id        uuid NOT NULL REFERENCES app.siting_run(id),
  option_rank   smallint NOT NULL,
  state         proposal_state NOT NULL DEFAULT 'land_review',
  note          text,
  created_by    uuid NOT NULL REFERENCES app.app_user(id),
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now(),
  FOREIGN KEY (run_id, option_rank) REFERENCES app.siting_option(run_id, rank)
);
-- satu proposal aktif per target: dicek di API (lintas tabel), bukan constraint DB

CREATE TABLE IF NOT EXISTS app.well (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  name          text NOT NULL,                    -- 'T-01-B'
  proposal_id   uuid UNIQUE REFERENCES app.proposal(id),
  pad_geom      geometry(Polygon,4326) NOT NULL,
  road_geom     geometry(LineString,4326),
  area_by_class jsonb NOT NULL,                   -- disalin dari opsi terpilih (dasar ledger)
  status        well_status NOT NULL DEFAULT 'planned',
  solar_l_hari  numeric NOT NULL DEFAULT 4000,
  durasi_bor_hari numeric NOT NULL DEFAULT 20,
  ef_solar_t_l  numeric NOT NULL DEFAULT 0.00268,
  restorasi_rasio numeric NOT NULL DEFAULT 1 CHECK (restorasi_rasio > 0),
  restorasi_laju text NOT NULL DEFAULT 'alami' CHECK (restorasi_laju IN ('alami','tanam')),
  spud_date     date,
  provenance    provenance NOT NULL DEFAULT 'demo',
  created_at    timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_well_pad ON app.well USING gist(pad_geom);

CREATE TABLE IF NOT EXISTS app.permit (           -- izin demo; dibuat API saat sumur masuk 'drilling'
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  well_id       uuid NOT NULL REFERENCES app.well(id) ON DELETE CASCADE,
  kind          permit_kind NOT NULL,
  number        text,                             -- nomor fiktif 'DEMO-PPKH-001'
  geom          geometry(MultiPolygon,4326) NOT NULL,
  valid_from    date,
  valid_to      date,
  provenance    provenance NOT NULL DEFAULT 'demo'
);
CREATE INDEX IF NOT EXISTS ix_permit_geom ON app.permit USING gist(geom);

CREATE TABLE IF NOT EXISTS app.alert (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  well_id       uuid REFERENCES app.well(id),
  source        alert_source NOT NULL,
  change_candidate_id bigint REFERENCES ref.change_candidate(id),
  geom          geometry(MultiPolygon,4326) NOT NULL,
  area_ha       numeric NOT NULL,
  area_outside_ha numeric NOT NULL,
  area_outside_forest_ha numeric NOT NULL,
  severity      alert_severity NOT NULL,
  pnbp_exposure_rp numeric NOT NULL DEFAULT 0,   -- estimasi per tahun
  status        alert_status NOT NULL DEFAULT 'new',
  detected_at   timestamptz NOT NULL DEFAULT now(),
  triage_due    date,                             -- 7/14 hari; null untuk 'pantau'
  resolution_note text,
  provenance    provenance NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_alert_geom ON app.alert USING gist(geom);
CREATE INDEX IF NOT EXISTS ix_alert_status ON app.alert(aoi_id, status, severity);

CREATE TABLE IF NOT EXISTS app.restoration_site (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  aoi_id        text NOT NULL REFERENCES ref.aoi(id),
  well_id       uuid REFERENCES app.well(id),     -- null = bank Kehati umum
  name          text NOT NULL,
  account       restoration_account NOT NULL,
  geom          geometry(MultiPolygon,4326) NOT NULL,
  area_ha       numeric NOT NULL,
  planted_on    date,
  laju          text NOT NULL DEFAULT 'tanam' CHECK (laju IN ('alami','tanam')),
  status        restoration_status NOT NULL DEFAULT 'planned',
  verified_by   uuid REFERENCES app.app_user(id),
  verified_at   timestamptz,
  provenance    provenance NOT NULL DEFAULT 'demo',
  CHECK (status <> 'verified' OR account = 'sukarela')   -- rekening wajib tak pernah 'verified' untuk offset
);

CREATE TABLE IF NOT EXISTS app.monitoring_event (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  site_id       uuid NOT NULL REFERENCES app.restoration_site(id) ON DELETE CASCADE,
  observed_on   date NOT NULL,
  method        monitoring_method NOT NULL,
  density_per_ha numeric NOT NULL CHECK (density_per_ha >= 0),
  survival_pct  numeric NOT NULL CHECK (survival_pct BETWEEN 0 AND 100),
  passed        boolean NOT NULL,                 -- dihitung engine saat simpan
  evidence_path text,                             -- path di bucket privat 'evidence'
  note          text,
  created_by    uuid NOT NULL REFERENCES app.app_user(id),
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS app.task (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  kind          task_kind NOT NULL,
  ref_id        uuid NOT NULL,                    -- proposal.id | alert.id | restoration_site.id
  assignee_role app_role NOT NULL,
  title_id      text NOT NULL,
  title_en      text NOT NULL,
  state         task_state NOT NULL DEFAULT 'open',
  due_on        date,
  created_at    timestamptz NOT NULL DEFAULT now(),
  closed_at     timestamptz
);
CREATE INDEX IF NOT EXISTS ix_task_open ON app.task(assignee_role, state, due_on);

CREATE TABLE IF NOT EXISTS app.activity (
  seq           bigserial PRIMARY KEY,
  at            timestamptz NOT NULL DEFAULT now(),
  actor_id      uuid REFERENCES app.app_user(id),
  entity        text NOT NULL,                    -- 'proposal' | 'alert' | 'restoration_site' | 'well' | 'siting_run'
  entity_id     text NOT NULL,
  verb          text NOT NULL,                    -- 'created' | 'transition' | 'simulated' | 'uploaded' | ...
  detail        jsonb NOT NULL DEFAULT '{}'       -- {"from":"land_review","to":"hsse_review","note":"..."}
);
CREATE INDEX IF NOT EXISTS ix_activity_entity ON app.activity(entity, entity_id, seq);
```

`app.activity` bersifat **append-only**. API tidak pernah menjalankan UPDATE/DELETE pada tabel ini. Di R2 hal ini ditegakkan dengan `REVOKE UPDATE, DELETE` dari role aplikasi.

## 5. Seed

| File | Isi | Agen |
|---|---|---|
| `db/seed/010_carbon_class.sql` | 9 kelas TRD §5.5 (nilai, U%, kode WorldCover, sumber KB) | Haiku |
| `db/seed/011_parameter.sql` | Semua parameter TRD §6.1 (default, rentang, sumber, provenance) | Haiku |
| `db/seed/012_data_source.sql` | Sumber TRD §5.2 | Haiku |
| `db/seed/013_kehati_inventory.sql` | Tabel II paper: Jombang (938 pohon/82 jenis + 1.954 pancang/126 jenis; H' 3,66; 2,0 → ≥59 kg C/pohon; 1,9 → ≥55,4 t), Blitar (220 pohon/56 jenis; H' 3,36; 2,3 → 93; 0,5 → 20,4 t) | Haiku |
| `db/seed/020_demo_users.py` | 5 akun demo + admin; hash dari `DEMO_PASSWORD` | Sonnet |
| `db/seed/030_demo_state.py` | Setelah pipeline, memakai hasil siting dari `db/seed/siting_fixtures.json` (dibuat `web/scripts/precompute-siting.ts`, `computed_by=precompute`): (a) 1 sumur `drilling` di `blr` dari opsi A target `T-04` + `app.permit` PPKH demo (tepi ≤ 50 m dari kawasan hutan, TRD §5.4); (b) 1 sumur `drilling` di `bjn` dari opsi A `T-03` + izin KKPR demo; (c) 2 situs restorasi di poligon `bank_kehati` `blr`: 1 wajib tertaut sumur (a), status `passed`, dan 1 sukarela `passed` (belum `verified`), masing-masing dengan 1 event lolos; (d) 1 alert `pantau` di dalam izin (a); (e) **1 proposal `mgmt_review`** untuk opsi A target `T-02` (`bjn`) beserta tugas manajer, untuk langkah setujui di demo. Dipakai juga oleh `POST /admin/reset-demo` | Sonnet |

**Reset demo** = `TRUNCATE app.proposal, app.siting_run, app.well, app.permit, app.alert, app.restoration_site, app.monitoring_event, app.task, app.activity CASCADE` (pengguna dan target dipertahankan), lalu jalankan `030_demo_state.py`.

## 6. Kueri penting (kontrak untuk router)

| Kebutuhan | Kueri inti |
|---|---|
| Zona sebagai GeoJSON | `SELECT json_build_object('type','FeatureCollection','features',json_agg(ST_AsGeoJSON(z.*)::json)) FROM ref.zone z WHERE aoi_id=%s AND kind = ANY(%s)` |
| Zona di titik | `ST_Intersects(geom, ST_SetSRID(ST_Point(%s,%s),4326))`. Nilai raster dibaca klien dari COG `inspect` |
| Klasifikasi alert | Ambil geometri `app.permit` (sumur terkait) dan `ref.zone` `kawasan_hutan`, lalu `classify_alert` di engine (shapely, EPSG:32749) |
| Ledger daftar | `app.well` + serapan situs tertaut (engine menghitung; SQL hanya mengambil baris) |
| Tugas saya | `WHERE assignee_role = :role AND state='open' ORDER BY due_on NULLS LAST, created_at` |

## 7. Jalur migrasi ke R2 (produk)

- Pindah ke Postgres/PostGIS di lingkungan TI PHE: migrasi SQL sama, tanpa ketergantungan Supabase.
- Ganti `app.app_user` + JWT lokal dengan OIDC/SSO. Kolom `role` tetap, dengan pemetaan dari klaim grup.
- Tambah `ref.raster_layer.access` (`public|signed`) untuk COG rahasia.
- Tambah endpoint vektor MVT (`ST_AsMVT`) bila jumlah fitur > 5.000 per AOI.
- `REVOKE UPDATE, DELETE ON app.activity`.

## Changelog

- 1.0 (1 Des 2026): versi awal.
- 1.2 (1 Des 2026, hosting gratis tanpa Railway): `raster_layer.format`, `url`, dan `legend` menggantikan `cog_url` dan `render` (TiTiler dihapus, diganti PMTiles); `siting_run.computed_by` (siting dihitung di klien atau precompute). Seed 030 membaca fixture `db/seed/siting_fixtures.json` hasil `web/scripts/precompute-siting.ts`.
- 1.1 (1 Des 2026, setelah builder check): `app.permit` menggantikan zona izin di `ref.zone`; `carbon_class.code`; `siting_option.label` dan `well_debt_t`; seed 030 mendapat proposal `mgmt_review` dan sumur `blr` di tepi hutan. Dikunci untuk M1.
