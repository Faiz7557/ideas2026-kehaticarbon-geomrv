-- 012_data_source.sql — TRD §5.2. Idempotent. acquired_on is set by the pipeline (kcpipe load).
INSERT INTO ref.data_source (id, name, provider, url, license, provenance, note) VALUES
  ('pc_s2_l2a', 'Sentinel-2 L2A median kemarau (Jun–Sep 2025) & hujan (Jan–Mar 2026)', 'Microsoft Planetary Computer / ESA Copernicus',
   'https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a', 'Copernicus Sentinel data (free and open)', 'fakta', '10 m → 20 m'),
  ('pc_s1_rtc', 'Sentinel-1 RTC VV/VH, dua periode', 'Microsoft Planetary Computer / ESA Copernicus',
   'https://planetarycomputer.microsoft.com/dataset/sentinel-1-rtc', 'Copernicus Sentinel data (free and open)', 'fakta', '20 m'),
  ('esa_worldcover_2021', 'ESA WorldCover 2021 v200', 'ESA',
   'https://planetarycomputer.microsoft.com/dataset/esa-worldcover', 'CC BY 4.0', 'fakta', '10 m → 20 m (modus)'),
  ('pc_cop_dem_glo30', 'Copernicus DEM GLO-30', 'ESA Copernicus',
   'https://planetarycomputer.microsoft.com/dataset/cop-dem-glo-30', 'Copernicus DEM licence (free)', 'fakta', '30 m → 20 m'),
  ('esa_cci_biomass_v6', 'ESA CCI Biomass v6.0, epoch 2022 (AGB + SD)', 'ESA Climate Change Initiative / CEDA',
   'https://catalogue.ceda.ac.uk/uuid/95913ffb6467447ca72c4e9d8cf30501/', 'ESA CCI data policy (free and open)', 'estimasi', '100 m; target model v0'),
  ('gedi_l4b_v21', 'GEDI L4B v2.1 (MU, SE)', 'NASA ORNL DAAC',
   'https://daac.ornl.gov/', 'NASA open data', 'estimasi', '1 km; cek independen, opsional (Earthdata Login)'),
  ('osm_roads', 'Jalan OpenStreetMap (osmnx)', 'OpenStreetMap contributors',
   'https://www.openstreetmap.org/', 'ODbL 1.0', 'fakta', 'vektor → raster 20 m'),
  ('klhk_kawasan_hutan', 'Kawasan hutan (SIGAP Interaktif)', 'KLHK',
   'https://geoportal.menlhk.go.id/server/rest/services/SIGAP_Interaktif/Kawasan_Hutan/MapServer', 'Data publik pemerintah (ketentuan geoportal KLHK)', 'fakta',
   'Fakta bila query berhasil; bila gagal diganti aturan TRD §5.4 (Demo)'),
  ('demo_generated', 'LSD, izin PPKH/KKPR, target sumur (dibangkitkan)', 'KehatiCarbon pipeline (seed=2026)',
   'https://github.com/Faiz7557/ideas2026-kehaticarbon-geomrv', 'Demo', 'demo', 'Dibangkitkan sesuai TRD §5.4; bukan data resmi'),
  ('kehati_kajian', 'Inventaris Taman Kehati Jombang/Blitar (reanalisis Tabel II)', 'Kajian Perolehan Karbon (n.d.); reanalisis penulis',
   'paper/script/kajian_reanalysis.py', 'Laporan tak terbit', 'fakta', 'Fakta (inventaris) + Estimasi (reanalisis)')
ON CONFLICT (id) DO UPDATE SET
  name = EXCLUDED.name, provider = EXCLUDED.provider, url = EXCLUDED.url, license = EXCLUDED.license,
  provenance = EXCLUDED.provenance, note = EXCLUDED.note;
