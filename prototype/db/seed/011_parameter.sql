-- 011_parameter.sql — TRD §6.1 parameter table + TRD §6.4 economics ranges (econ_*). Idempotent.
-- econ_*: value = phe_dasar default, low/high = slider range (TRD §6.4).
INSERT INTO ref.parameter (key, value, low, high, unit, label_id, label_en, source_ref, provenance) VALUES
  -- TRD §6.1
  ('tarif_pnbp_rp_ha_th',      6600000,   2200000,   26400000, 'Rp/ha/th',    'Tarif PNBP kawasan hutan',              'Forest-area PNBP rate',                 'PP 2024 via paper Tabel IV', 'fakta'),
  ('sisa_izin_th',             10,        5,         20,       'th',          'Sisa umur izin',                        'Remaining permit years',                'paper Tabel IV', 'asumsi'),
  ('diskonto',                 0.10,      NULL,      NULL,     '-',           'Tingkat diskonto',                      'Discount rate',                         'paper', 'asumsi'),
  ('harga_karbon_rp_t',        80000,     40000,     208600,   'Rp/tCO2',     'Harga bayangan karbon',                 'Shadow carbon price',                   'IDXCarbon Okt 2026', 'fakta'),
  ('rasio_lahan_pengganti',    3,         1,         3,        '-',           'Rasio lahan pengganti LSD',             'LSD replacement land ratio',            'KB A-04 (usulan SKK Migas)', 'asumsi'),
  ('harga_lahan_rp_ha',        300000000, 150000000, 600000000,'Rp/ha',       'Harga lahan pengganti (belum bersumber)','Replacement land price (unsourced)',   'kalibrasi Fase 0', 'asumsi'),
  ('v_bio_rp_ha',              8874300,   NULL,      NULL,     'Rp/ha',       'Nilai biodiversitas',                   'Biodiversity value',                    'paper Pers. 3 (contoh PP 36/2024)', 'fakta'),
  ('biaya_konstruksi_rp_ha',   150000000, 75000000,  300000000,'Rp/ha',       'Biaya konstruksi (belum bersumber)',    'Construction cost (unsourced)',         'kalibrasi Fase 0', 'asumsi'),
  ('lereng_maks_deg',          15,        10,        25,       'deg',         'Lereng maksimum (kendala keras)',       'Maximum slope (hard constraint)',       'kendala keras', 'asumsi'),
  ('buffer_permukiman_m',      100,       50,        300,      'm',           'Buffer permukiman (kendala keras)',     'Settlement buffer (hard constraint)',   'kendala keras', 'asumsi'),
  ('rehab_rp_ha',              25000000,  10000000,  50000000, 'Rp/ha',       'Biaya rehabilitasi/kompensasi',         'Rehabilitation/compensation cost',      'paper Tabel IV', 'asumsi'),
  ('solar_l_hari',             4000,      NULL,      NULL,     'L/hari',      'Konsumsi solar rig',                    'Rig diesel use',                        'paper §4.1', 'asumsi'),
  ('durasi_bor_hari',          20,        NULL,      NULL,     'hari',        'Durasi pengeboran',                     'Drilling duration',                     'paper §4.1', 'asumsi'),
  ('ef_solar_t_l',             0.00268,   NULL,      NULL,     'tCO2/L',      'Faktor emisi solar',                    'Diesel emission factor',                'paper Pers. 4 (72,93 tCO2/TJ KESDM)', 'fakta'),
  ('laju_alami_t_ha_th',       5.5,       NULL,      NULL,     'tCO2/ha/th',  'Laju serapan regenerasi alami',         'Natural regeneration removal rate',     'IPCC 2019', 'fakta'),
  ('laju_tanam_t_ha_th',       18.4,      NULL,      NULL,     'tCO2/ha/th',  'Laju serapan penanaman',                'Planting removal rate',                 'IPCC 2019', 'fakta'),
  ('restorasi_kerapatan_min',  625,       NULL,      NULL,     'batang/ha',   'Kerapatan tanam minimum',               'Minimum planting density',              'KLHK 2021', 'fakta'),
  ('restorasi_kerapatan_max',  1100,      NULL,      NULL,     'batang/ha',   'Kerapatan tanam maksimum',              'Maximum planting density',              'KLHK 2021', 'fakta'),
  ('restorasi_tumbuh_min_pct', 75,        NULL,      NULL,     '%',           'Persentase tumbuh minimum',             'Minimum survival rate',                 'KLHK 2021', 'fakta'),
  ('pnbp_pelanggaran_kali',    10,        NULL,      NULL,     'x tarif',     'Kelipatan PNBP pelanggaran',            'Violation PNBP multiplier',             'Permenhut 14/2025 Psl. 23', 'fakta'),
  -- TRD §6.4 (economics)
  ('econ_forest_ha_per_well',  1.5,       0,         5,        'ha/sumur',    'Luas hutan yang dihindari',             'Forest area avoided',                   'paper Tabel IV', 'asumsi'),
  ('econ_pnbp_rp_ha_yr',       6600000,   1000000,   30000000, 'Rp/ha/th',    'Tarif PNBP kawasan hutan',              'Forest-area PNBP rate',                 'paper Tabel IV', 'fakta'),
  ('econ_permit_years',        10,        1,         30,       'th',          'Sisa umur izin yang dihemat',           'Permit years saved',                    'paper Tabel IV', 'asumsi'),
  ('econ_rehab_rp_ha',         25000000,  0,         100000000,'Rp/ha',       'Rehabilitasi/kompensasi',               'Rehabilitation/compensation',           'paper Tabel IV', 'asumsi'),
  ('econ_avoided_co2_t',       707,       0,         2000,     'tCO2/sumur',  'Emisi yang dihindari',                  'Avoided emissions',                     'paper Tabel III', 'estimasi'),
  ('econ_carbon_price_rp_t',   80000,     0,         250000,   'Rp/tCO2',     'Harga bayangan karbon',                 'Shadow carbon price',                   'paper Tabel IV (IDXCarbon Okt 2026)', 'fakta'),
  ('econ_wells_per_year',      80,        0,         300,      'sumur/th',    'Sumur ter-siting per tahun',            'Sited wells per year',                  'paper Tabel IV', 'asumsi'),
  ('econ_capex_rp',            3000000000,500000000, 10000000000,'Rp',        'CAPEX',                                 'CAPEX',                                 'paper Tabel IV', 'asumsi'),
  ('econ_opex_rp_yr',          2500000000,300000000, 6000000000,'Rp/th',      'OPEX',                                  'OPEX',                                  'paper Tabel IV', 'asumsi'),
  ('econ_discount',            0.10,      0.05,      0.15,     '-',           'Tingkat diskonto',                      'Discount rate',                         'paper Tabel IV', 'asumsi'),
  ('econ_horizon_yr',          5,         3,         10,       'th',          'Horizon analisis',                      'Analysis horizon',                      'paper Tabel IV', 'asumsi')
ON CONFLICT (key) DO UPDATE SET
  value = EXCLUDED.value, low = EXCLUDED.low, high = EXCLUDED.high, unit = EXCLUDED.unit,
  label_id = EXCLUDED.label_id, label_en = EXCLUDED.label_en, source_ref = EXCLUDED.source_ref,
  provenance = EXCLUDED.provenance;
