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
