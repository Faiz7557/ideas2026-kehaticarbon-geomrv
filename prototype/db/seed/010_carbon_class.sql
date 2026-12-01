-- 010_carbon_class.sql — TRD §5.5 (FRL KLHK 2022 Tabel 7). Idempotent.
-- code = band class_id (0 = kendala/lainnya, not a row). Water (80) and "lainnya" are hard constraints without a class row.
INSERT INTO ref.carbon_class (id, code, name_id, name_en, tc_ha, uncertainty_pct, worldcover_codes, condition, is_constraint, source_ref, provenance) VALUES
  ('hutan_tanaman', 1, 'Hutan tanaman',                                   'Plantation forest',            100.4, 15.4, '{10}', 'in_forest',  false, 'KLHK 2022 Tabel 7; KB F-12', 'fakta'),
  ('kebun_campur',  2, 'Pertanian lahan kering campur (kebun campur)',     'Mixed dryland agriculture',     77.6,  5.9, '{10}', 'out_forest', false, 'KLHK 2022 Tabel 7; KB F-15', 'fakta'),
  ('semak_kering',  3, 'Semak belukar kering',                            'Dry shrubland',                 74.6, 19.5, '{20}', NULL,         false, 'KLHK 2022 Tabel 7; KB F-13 (tidak pasti, F-28)', 'fakta'),
  ('rumput',        4, 'Savana dan rumput',                               'Savanna and grassland',          5.0, 77.9, '{30}', NULL,         false, 'KLHK 2022 Tabel 7; KB F-19', 'fakta'),
  ('sawah',         5, 'Sawah',                                           'Rice field',                    12.4, 63.3, '{40}', 'in_lsd',     false, 'KLHK 2022 Tabel 7; KB F-17', 'fakta'),
  ('tegalan',       6, 'Pertanian lahan kering murni (tegalan)',          'Pure dryland agriculture',      16.9, 91.1, '{40}', 'out_lsd',    false, 'KLHK 2022 Tabel 7; KB F-16', 'fakta'),
  ('permukiman',    7, 'Permukiman (kendala keras)',                      'Settlement (hard constraint)',   2.8, 85.2, '{50}', NULL,         true,  'KLHK 2022 Tabel 7; KB F-20', 'fakta'),
  ('tanah_terbuka', 8, 'Tanah terbuka',                                   'Bare land',                      3.0, 92.2, '{60}', NULL,         false, 'KLHK 2022 Tabel 7; KB F-21', 'fakta'),
  ('semak_basah',   9, 'Semak belukar basah',                             'Wet shrubland',                 23.9, 33.4, '{90}', NULL,         false, 'KLHK 2022 Tabel 7; KB F-14', 'fakta')
ON CONFLICT (id) DO UPDATE SET
  code = EXCLUDED.code, name_id = EXCLUDED.name_id, name_en = EXCLUDED.name_en, tc_ha = EXCLUDED.tc_ha,
  uncertainty_pct = EXCLUDED.uncertainty_pct, worldcover_codes = EXCLUDED.worldcover_codes,
  condition = EXCLUDED.condition, is_constraint = EXCLUDED.is_constraint,
  source_ref = EXCLUDED.source_ref, provenance = EXCLUDED.provenance;
