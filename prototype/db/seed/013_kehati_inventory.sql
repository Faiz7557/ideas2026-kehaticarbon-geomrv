-- 013_kehati_inventory.sql — Schema §5 / paper Tabel II. Idempotent.
INSERT INTO ref.kehati_inventory (site, inventory, shannon_h, kgc_per_tree_kajian, kgc_per_tree_reanalysis, stock_tc_kajian, stock_tc_reanalysis, note) VALUES
  ('Jombang', '938 pohon/82 jenis + 1.954 pancang/126 jenis', 3.66, 2.0, 59, 1.9, 55.4,
   'Reanalisis penulis (paper Tabel II); nilai reanalisis Jombang adalah batas bawah (≥59 kg C/pohon; ≥55,4 t)'),
  ('Blitar',  '220 pohon/56 jenis',                           3.36, 2.3, 93, 0.5, 20.4,
   'Reanalisis penulis (paper Tabel II)')
ON CONFLICT (site) DO UPDATE SET
  inventory = EXCLUDED.inventory, shannon_h = EXCLUDED.shannon_h,
  kgc_per_tree_kajian = EXCLUDED.kgc_per_tree_kajian, kgc_per_tree_reanalysis = EXCLUDED.kgc_per_tree_reanalysis,
  stock_tc_kajian = EXCLUDED.stock_tc_kajian, stock_tc_reanalysis = EXCLUDED.stock_tc_reanalysis, note = EXCLUDED.note;
