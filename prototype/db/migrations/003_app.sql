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
