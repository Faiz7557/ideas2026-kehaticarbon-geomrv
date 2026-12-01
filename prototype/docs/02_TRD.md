# 02 — Technical Requirement Document (TRD)

**Produk:** KehatiCarbon GeoMRV · **Versi:** 1.0 (1 Des 2026) · **Turunan dari:** `01_PRD.md`
**Arsitektur terpilih:** B — FastAPI + PostGIS + TiTiler + Next.js (keputusan pengguna, 1 Des 2026).
**Pembaca utama:** agen eksekutor (Sonnet 5.5 Medium). Setiap keputusan teknis yang tidak boleh ditebak ada di sini. Hal yang sengaja diserahkan ke eksekutor ditandai **[bebas]**.

---

## 1. Arsitektur

```
                       ┌───────────────────────── Vercel ─────────────────────────┐
 Browser ── HTTPS ───► │ Next.js 16 (web)                                          │
   │                   │  · halaman App Router, MapLibre GL, Recharts              │
   │                   │  · rewrite /api/* ──► API_URL/* (same-origin, cookie)      │
   │                   └──────────────────────────────┬───────────────────────────┘
   │                                                  │ server-to-server
   │  tile raster (publik)                            ▼
   │            ┌──────── Railway ────────┐   ┌──────── Railway ────────┐
   └──────────► │ TiTiler (image resmi)   │   │ FastAPI (api)            │
                │ /cog/tiles/{z}/{x}/{y}  │   │ · auth JWT cookie        │
                └───────────┬─────────────┘   │ · engines: siting,       │
                            │ HTTPS range     │   ledger, economics,     │
                            ▼                 │   restoration, watch     │
                ┌──── Supabase Storage ────┐  │ · AI writer (OpenAI)     │
                │ bucket `cogs` (publik)   │◄─┤ · cache COG lokal /tmp   │
                │ bucket `evidence` (priv.)│  └───────────┬──────────────┘
                └──────────────────────────┘              │ psycopg 3
                                                          ▼
                                   ┌──── Supabase Postgres 16 + PostGIS 3 ────┐
                                   │ skema `ref` (ditulis pipeline)            │
                                   │ skema `app` (ditulis API)                 │
                                   └───────────────────────────────────────────┘
                 ▲
  Pipeline Python (laptop / GitHub Actions): STAC → fitur → model → COG → upload → load `ref`
```

**Prinsip:**
1. **Engine = fungsi murni Python** di `api/app/engines/`. Fungsi ini tanpa I/O, sepenuhnya diuji unit, dan menjadi satu-satunya tempat rumus paper hidup.
2. **Browser tidak pernah bicara ke Postgres.** Semua akses data lewat FastAPI. Supabase hanya dipakai sebagai Postgres terkelola + Storage, tidak memakai Supabase Auth atau supabase-js. Dengan begitu stack mudah dipindah ke lingkungan TI PHE (fase R2).
3. **Raster disajikan TiTiler langsung dari COG publik.** Vektor kecil (zona, opsi siting, alert) dikirim sebagai GeoJSON oleh API.
4. **AI hanya menulis.** Angka selalu dari engine (pola caliber).
5. **Same-origin.** Next.js me-*rewrite* `/api/:path*` ke FastAPI, sehingga cookie sesi `kc_session` tetap first-party.

## 2. Struktur repositori

```
prototype/
  AGENTS.md                 # model operasi agen (wajib dibaca agen)
  .claude/agents/           # definisi subagen eksekutor/ringan/reviewer
  docs/                     # 00–06 (dokumen ini)
  infra/
    docker-compose.yml      # postgis, titiler, api untuk lokal
    railway/                # konfigurasi deploy api & titiler [bebas formatnya]
  db/
    migrations/NNN_*.sql    # DDL berurutan, idempoten
    seed/*.csv|*.sql        # carbon_class, parameter, data_source, demo users
  pipeline/                 # paket Python `kcpipe`
    kcpipe/{aoi,fetch,features,model,carbon,cost,zones,watch,export,load}.py
    config/aoi.yaml
    tests/
  api/                      # paket Python `app` (FastAPI)
    app/{main,config,db,auth,deps}.py
    app/engines/{siting,ledger,economics,restoration,watch,units}.py
    app/routers/{auth,aoi,layers,siting,proposals,wells,economics,watch,restoration,tasks,trust,ai,export}.py
    app/ai/{writer,facts,rules}.py
    tests/
    Dockerfile
  web/                      # Next.js 16
    app/(main)/{siting,baseline,ledger,economics,watch,restoration,trust,retro,tasks}/page.tsx
    app/login/page.tsx
    components/{map,ui,charts,...}
    lib/{api,format,i18n,status}.ts
    tests/e2e/*.spec.ts     # Playwright
```

Batas ukuran file ±300 baris. Lebih dari itu, pecah per tanggung jawab (pelajaran caliber).

## 3. Stack dan versi

| Lapisan | Pilihan | Catatan |
|---|---|---|
| Web | Next.js 16 (App Router), React 19, TypeScript 5 strict, Tailwind CSS v4 | Next 16 punya perubahan besar. Eksekutor **wajib** membaca `node_modules/next/dist/docs/` sebelum menulis kode (pelajaran caliber `AGENTS.md`) |
| Peta | `maplibre-gl` v5, basemap OpenFreeMap (`https://tiles.openfreemap.org/styles/positron`, tanpa key) + RGB Sentinel-2 dari COG sendiri | Atribusi OSM, ESA, Copernicus wajib tampil |
| Grafik | `recharts` 3 | Tornado, kurva payback, histogram |
| UI primitif | `@radix-ui/react-{popover,tooltip,dialog,slider,tabs}`, `lucide-react` | Pakai ulang pola caliber |
| Font | Plus Jakarta Sans (UI) + JetBrains Mono (angka/kode) via `next/font/google` | Angka tabular |
| API | Python 3.12, FastAPI ≥0.115, Pydantic v2, `psycopg[binary,pool]` 3, `PyJWT`, `httpx` | Sinkron. Tanpa ORM; SQL eksplisit di `routers/*`, cukup untuk ±30 query |
| Geo (API) | `numpy`, `rasterio`, `scikit-image` (`graph.MCP_Geometric`), `shapely` 2, `pyproj`, `scipy.ndimage` | |
| Raster server | `ghcr.io/developmentseed/titiler:latest` (tag dipin saat deploy) | Endpoint `/cog/tiles/WebMercatorQuad/{z}/{x}/{y}.png?url=...` |
| DB | Supabase Postgres 16 + PostGIS 3 | Ekstensi `postgis`, `pgcrypto` |
| Pipeline | `pystac-client`, `planetary-computer`, `odc-stac` atau `stackstac` **[bebas]**, `rioxarray`, `rasterio`, `geopandas`, `quantile-forest`, `scikit-learn`, `osmnx` | |
| AI | OpenAI Chat Completions (pola `lib/ai.ts` caliber), model dari env `OPENAI_MODEL` | Tanpa key → template |
| Tes | `pytest` (api, pipeline), Vitest (util web), Playwright (E2E jalur demo) | |
| CI | GitHub Actions: lint + test api/pipeline/web; job terjadwal `watch` (P2) | |

## 4. Konfigurasi dan rahasia

Semua rahasia masuk environment variables dan **tidak pernah di-commit**. Contoh berkas `.env.example` di tiap paket hanya berisi nama variabel.

| Variabel | Dipakai | Isi |
|---|---|---|
| `DATABASE_URL` | api, pipeline | String koneksi Supabase (pooler, `sslmode=require`) |
| `JWT_SECRET` | api | ≥32 byte acak |
| `DEMO_PASSWORD` | api (seed) | Satu kata sandi untuk 5 akun demo |
| `COG_BASE_URL` | api, web, pipeline | `https://<proj>.supabase.co/storage/v1/object/public/cogs` |
| `SUPABASE_SERVICE_KEY` | pipeline (upload), api (bucket evidence) | Hanya di server |
| `TITILER_URL` | web | URL publik TiTiler |
| `API_URL` | web (rewrite) | URL publik FastAPI |
| `OPENAI_API_KEY`, `OPENAI_MODEL` (default sama dengan caliber: `gpt-6-luna`), `OPENAI_HOURLY_CAP` (default 300) | api | Diisi pengguna di dashboard Railway. **Jangan ditempel ke chat atau repo** |
| `EARTHDATA_TOKEN` | pipeline (opsional, GEDI) | |
| `CORS_ORIGINS` | api | Domain Vercel (untuk akses langsung saat debug) |

## 5. Data dan pipeline (`pipeline/kcpipe`)

### 5.1 AOI

`pipeline/config/aoi.yaml` (koordinat **perkiraan**, diverifikasi di Task P1 lewat proporsi tutupan WorldCover):

| id | Nama | bbox (lon_min, lat_min, lon_max, lat_max) | Peran | CRS kerja |
|---|---|---|---|---|
| `bjn` | Sukowati–Bojonegoro | 111.78, −7.22, 111.98, −7.06 | Skenario lahan sawah/LSD (Jawa) | EPSG:32749 |
| `blr` | Cepu–Blora | 111.45, −7.20, 111.65, −7.02 | Skenario kawasan hutan jati (PNBP) | EPSG:32749 |

Label: *"Batas AOI perkiraan di sekitar wilayah operasi publik; bukan wilayah kerja resmi."*

### 5.2 Sumber data

| Data | Sumber | Akses | Resolusi kerja | Label |
|---|---|---|---|---|
| Sentinel-2 L2A median musim kemarau (Jun–Sep 2025) dan musim hujan (Jan–Mar 2026) | Planetary Computer STAC `sentinel-2-l2a` | Tanpa akun (URL ditandatangani `planetary_computer.sign`) | 10 m → 20 m | Fakta |
| Sentinel-1 RTC VV/VH, dua periode | PC STAC `sentinel-1-rtc` | Tanpa akun | 20 m | Fakta |
| ESA WorldCover 2021 v200 | PC STAC `esa-worldcover` | Tanpa akun | 10 m → 20 m (modus) | Fakta |
| Copernicus DEM GLO-30 | PC STAC `cop-dem-glo-30` | Tanpa akun | 30 m → 20 m | Fakta |
| ESA CCI Biomass **v6.0, epoch 2022** (AGB + SD) | CEDA (`https://catalogue.ceda.ac.uk/uuid/95913ffb6467447ca72c4e9d8cf30501/`, portal `https://climate.esa.int/en/projects/biomass/data/`) | Unduh 1 tile 10°×10° yang mencakup Jawa Timur (tanpa akun) | 100 m | Estimasi (target model v0) |
| GEDI L4B v2.1 (MU, SE) | ORNL DAAC | Earthdata Login (`EARTHDATA_TOKEN`), opsional | 1 km | Estimasi (cek independen) |
| Jalan | OpenStreetMap via `osmnx` | Tanpa akun | vektor → raster 20 m | Fakta |
| Kawasan hutan | KLHK `geoportal.menlhk.go.id/server/rest/services/SIGAP_Interaktif/Kawasan_Hutan/MapServer` query bbox `f=geojson` | Publik, atribut bisa tertutup | vektor | Fakta bila berhasil; bila gagal → aturan §5.4 → Demo |
| LSD, izin PPKH/KKPR, target sumur | Dibangkitkan (§5.4) | — | vektor | **Demo** |
| Inventaris Kehati Jombang/Blitar | `paper/script/kajian_reanalysis.py` (Tabel II) | Lokal | tabel | Fakta (inventaris) + Estimasi (reanalisis) |

Semua sumber ditulis ke `ref.data_source` (lisensi, URL, tanggal akuisisi).

### 5.3 Langkah pipeline

CLI: `python -m kcpipe <step> --aoi bjn|blr|all`. Setiap step idempoten dan menulis ke `pipeline/out/<aoi>/`.

| Step | Masukan → Keluaran |
|---|---|
| `fetch` | STAC + unduhan → raster mentah ter-clip AOI (GeoTIFF) |
| `features` | Stack fitur 20 m: B2–B12 median kemarau, NDVI, EVI, NDMI, MNDWI kemarau & hujan, VV, VH, VH/VV, elevasi, lereng (°) |
| `model` | Model v0 QRF (`quantile_forest.RandomForestQuantileRegressor`): fitur diagregasi ke 100 m → target AGB CCI. Prediksi 20 m untuk kuantil 0,05/0,5/0,95. Validasi silang blok spasial 2 km × 2 km, 5 fold. Hasil → `ref.validation_run` |
| `zones` | Kawasan hutan (§5.2), LSD-Demo, permukiman (WorldCover 50 + buffer 100 m), air (WorldCover 80), jalan (OSM) → `ref.zone`, `ref.road` |
| `carbon` | Peta kelas karbon FRL (aturan §5.5) → `carbon_tc_ha` dan `co2_loss_t_ha` = (C_k − C_pad) × 44/12 |
| `cost` | Cost stack multiband (§6.1), 20 m, float32 |
| `watch` | Deteksi perubahan S1 (§6.5) → `ref.change_candidate` |
| `export` | Semua raster → COG (`rio cogeo`, deflate, overview) → upload ke bucket `cogs/<aoi>/<kind>.tif` |
| `load` | Upsert `ref.raster_layer`, `ref.zone`, `ref.road`, `ref.validation_run`, `ref.data_source` |

### 5.4 Aturan data Demo (harus deterministik, `seed=2026`)

- **LSD-Demo (`bjn`):** sel WorldCover 40 (cropland) yang MNDWI musim hujan maksimumnya > 0 (tanda sawah tergenang). Sel digabung menjadi poligon ≥ 5 ha. Label "Perkiraan sawah, diperlakukan sebagai LSD (Demo)".
- **Kawasan hutan cadangan (bila query KLHK gagal):** kluster WorldCover 10 (tree cover) ≥ 100 ha. Label Demo.
- **Target sumur demo:** 3 titik per AOI. Titik dipilih pipeline di sel non-kendala yang dalam radius 1,5 km punya campuran kelas (minimal dua kelas karbon berbeda), supaya siting punya pilihan nyata. Pipeline menulisnya ke `app.well_target` dengan `provenance='demo'`. Ini **satu-satunya pengecualian** aturan "skema `app` hanya ditulis API" (Schema §1).
- **Bank Kehati demo (`ref.zone` kind `bank_kehati`):** per AOI, satu poligon 5–10 ha dari sel grassland/cropland non-kendala yang bersebelahan dengan tree cover, ≤ 2 km dari target demo pertama. Label Demo. Situs restorasi seed 030 diletakkan di dalamnya.
- **Izin PPKH/KKPR demo:** ditulis **API** ke `app.permit` (bukan `ref.zone`) saat sumur masuk `drilling`. Poligon = footprint *pad* ∪ koridor jalan + buffer 10 m. Reset demo menghapusnya.
- **Sumur `drilling` seed (030) di `blr`:** dibangun dari opsi rank 1 target `T-04`. Pipeline (Task 1.5) memilih `T-04` sedemikian rupa sehingga tepi izinnya berjarak ≤ 50 m dari poligon `kawasan_hutan`. Tujuannya agar simulasi pelanggaran menghasilkan severity `pelanggaran` dengan eksposur PNBP > 0.
- **Retrospektif:** target `R-01` di `bjn`. Pipeline memilih `R-01` hanya bila ada kandidat sah ≥ 80% di LSD-Demo dalam radius 1.500 m (diuji di Task 1.5). "Lokasi aktual-ilustratif" = kandidat seperti itu yang terdekat ke target (`SitingParams.conventional_rule='nearest_lsd80'`), dengan `pad_ha = 3,5` (KB A-02). Label "Rekonstruksi ilustratif".

### 5.5 Aturan kelas karbon (FRL KLHK 2022 Tabel 7; tabel `ref.carbon_class`)

| WorldCover | Kondisi | Kelas | tC/ha total | U% | Fakta KB |
|---|---|---|---|---|---|
| 10 Tree cover | di kawasan hutan | Hutan tanaman | 100,4 | 15,4 | F-12 |
| 10 Tree cover | di luar kawasan hutan | Pertanian lahan kering campur (kebun campur) | 77,6 | 5,9 | F-15 |
| 20 Shrubland | — | Semak belukar kering | 74,6 | 19,5 | F-13 (tidak pasti, F-28) |
| 30 Grassland | — | Savana dan rumput | 5,0 | 77,9 | F-19 |
| 40 Cropland | di LSD-Demo | Sawah | 12,4 | 63,3 | F-17 |
| 40 Cropland | di luar LSD | Pertanian lahan kering murni (tegalan) | 16,9 | 91,1 | F-16 |
| 50 Built-up | — | Permukiman (kendala keras) | 2,8 | 85,2 | F-20 |
| 60 Bare | — | Tanah terbuka | 3,0 | 92,2 | F-21 |
| 80 Water | — | Kendala keras | — | — | — |
| 90 Herbaceous wetland | — | Semak belukar basah | 23,9 | 33,4 | F-14 |
| lainnya | — | Kendala keras (di luar cakupan demo) | — | — | — |

`C_pad` = 3,0 tC/ha (tanah terbuka, F-21). Karbon tanah tidak dihitung → estimasi bawah.

**Sumber karbon untuk engine:** di R1 **selalu `frl_class`**. Model v0 hanya ditampilkan sebagai lapisan pembanding beserta selangnya. Alasannya: gerbang v0 hanya mengukur kemiripan model dengan CCI (bukan kebenaran lapangan), dan kartu validasi menyatakannya dengan jujur. Pemakaian model di engine (toggle "Pakai model", konversi AGB → tCO₂ dengan rasio akar-tajuk dan fraksi 0,47) dijadwalkan di R2, setelah gerbang diuji terhadap plot lapangan. Kolom `siting_run.carbon_source` disiapkan untuk itu.

**Kode kelas (`ref.carbon_class.code`, dipakai band `class_id`):** 0 = kendala/lainnya, 1 hutan_tanaman, 2 kebun_campur, 3 semak_kering, 4 rumput, 5 sawah, 6 tegalan, 7 permukiman, 8 tanah_terbuka, 9 semak_basah. Pipeline dan API sama-sama membaca kode ini dari seed `010_carbon_class.sql`.

## 6. Engine (spesifikasi rumus)

Semua engine ada di `api/app/engines/`, berupa fungsi murni dengan masukan dan keluaran dataclass/Pydantic. Satuan dinyatakan di nama field (`_ha`, `_t`, `_rp`, `_m`).

### 6.1 Permukaan biaya (Persamaan 3)

Untuk setiap sel *i* (20 m, luas `a = 0,04 ha`):

```
c_i [Rp/ha] = PNBP_i + p_c · ΔCO2_i + R_LSD,i + V_bio · I_b,i + K_i
PNBP_i   = in_forest_i · tarif_pnbp_rp_ha_th · annuity(sisa_izin_th, r)     # nilai kini
ΔCO2_i   = (C_k(i) − C_pad) · 44/12                                          # tCO2/ha
R_LSD,i  = in_lsd_i · rasio_lahan_pengganti · harga_lahan_rp_ha
I_b,i    = indeks biodiversitas 0–1 (§6.1.1)
K_i      = biaya_konstruksi_rp_ha · (1 + 0,05 · lereng_deg_i)
annuity(n, r) = (1 − (1+r)^−n) / r
```

Cost stack COG menyimpan **komponen fisik** dalam **8 band dengan urutan kontrak ini** (sama dengan `ref.raster_layer.bands`, Task 1.3, dan `CostStack` Task 1.8):

1. `in_forest`
2. `in_lsd`
3. `co2_loss_t_ha`
4. `bio_index`
5. `slope_deg`
6. `hard_constraint` (permukiman + buffer, air, kelas kode 0)
7. `road_mask` (sel jalan OSM)
8. `class_id` (kode §5.5)

Harga diterapkan di API saat run, sehingga slider harga tidak memerlukan pipeline ulang. `include_forest=false` membuat suku PNBP = 0, dan `include_lsd=false` membuat suku R_LSD = 0. Luas hutan/LSD tetap dilaporkan. `buffer_permukiman_m` dan `lereng_maks_deg` adalah parameter **pipeline**, bukan slider runtime. Keduanya sudah terkandung di `hard_constraint`, dan API hanya menampilkannya di register asumsi.

**Parameter (tabel `ref.parameter`, label sesuai sumber):**

| key | default | rentang | satuan | label | sumber |
|---|---|---|---|---|---|
| `tarif_pnbp_rp_ha_th` | 6.600.000 | 2.200.000–26.400.000 | Rp/ha/th | Fakta (contoh regulasi) | PP 2024 via paper Tabel IV |
| `sisa_izin_th` | 10 | 5–20 | th | Asumsi | paper Tabel IV |
| `diskonto` | 0,10 | — | — | Asumsi | paper |
| `harga_karbon_rp_t` | 80.000 | 40.000–208.600 | Rp/tCO₂ | Fakta | IDXCarbon Okt 2026 |
| `rasio_lahan_pengganti` | 3 | 1–3 | — | Asumsi (usulan SKK Migas) | KB A-04 |
| `harga_lahan_rp_ha` | 300.000.000 | 150.000.000–600.000.000 | Rp/ha | **Asumsi, belum bersumber** | kalibrasi Fase 0 |
| `v_bio_rp_ha` | 8.874.300 | — | Rp/ha | Fakta (contoh PP 36/2024) | paper Pers. 3 |
| `biaya_konstruksi_rp_ha` | 150.000.000 | 75.000.000–300.000.000 | Rp/ha | **Asumsi, belum bersumber** | kalibrasi Fase 0 |
| `lereng_maks_deg` | 15 | 10–25 | ° | Asumsi | kendala keras |
| `buffer_permukiman_m` | 100 | 50–300 | m | Asumsi | kendala keras |
| `rehab_rp_ha` | 25.000.000 | 10.000.000–50.000.000 | Rp/ha | Asumsi | paper Tabel IV |
| `solar_l_hari` | 4.000 | — | L/hari | Asumsi | paper §4.1 |
| `durasi_bor_hari` | 20 | — | hari | Asumsi | paper §4.1 |
| `ef_solar_t_l` | 0,00268 | — | tCO₂/L | Fakta (diturunkan dari 72,93 tCO₂/TJ KESDM) | paper Pers. 4 |
| `laju_alami_t_ha_th` | 5,5 | — | tCO₂/ha/th | Fakta | IPCC 2019 |
| `laju_tanam_t_ha_th` | 18,4 | — | tCO₂/ha/th | Fakta | IPCC 2019 |
| `restorasi_kerapatan_min`, `_max` | 625, 1.100 | — | batang/ha | Fakta | KLHK 2021 |
| `restorasi_tumbuh_min_pct` | 75 | — | % | Fakta | KLHK 2021 |
| `pnbp_pelanggaran_kali` | 10 | — | × tarif | Fakta | Permenhut 14/2025 Psl. 23 |

**§6.1.1 Indeks biodiversitas (Estimasi):** `I_b = 0,6 · nat(kelas) + 0,4 · frac_tree_500m`. Nilai `nat`: tree 0,8; shrub 0,6; wetland 0,7; grass 0,3; crop 0,2; bare 0,05; built 0. `frac_tree_500m` adalah proporsi sel tree cover dalam jendela 500 m. Label Estimasi, dengan catatan "proksi; H' plot Kehati dipakai untuk kalibrasi Fase 1".

### 6.2 Smart Siting (`engines/siting.py`)

Masukan `SitingParams`:
- `target_lonlat`
- `reach_m` (0–3.000, default 1.500)
- `pad_ha` (0,5–4,4, default 2,5)
- `road_width_m` (default 10)
- `road_search_m` (default 3.000)
- harga dari `ref.parameter` yang bisa ditimpa
- `include_lsd`, `include_forest` (bool, default true)
- `conventional_rule`: `'nearest'` (default) | `'nearest_lsd80'` (khusus retrospektif)
- `diesel_t` (float, dari `solar_l_hari · durasi_bor_hari · ef_solar_t_l`; sama untuk semua opsi)

Algoritma:
1. Baca jendela cost stack dengan radius `reach_m + road_search_m` di sekitar target (rasterio window dari cache lokal). Jendela di tepi raster di-*clip*. Target di luar AOI ditolak router dengan 422.
2. Hitung `c_i` (Rp/ha) untuk setiap sel. Sel `hard_constraint` atau dengan lereng > `lereng_maks_deg` ditandai terlarang.
3. **Kandidat *pad*:** persegi panjang `n × m` sel dengan `n = round(sqrt(pad_ha/0,04))` dan `m = round(pad_ha/0,04/n)` (2,5 ha → 8×8 = 2,56 ha; 3,5 ha → 9×10 = 3,60 ha). Luas yang dilaporkan adalah luas sel sebenarnya, dan tes memakai toleransi ±0,15 ha terhadap `pad_ha`. Pusatnya di grid langkah 5 sel (100 m) dalam lingkaran `reach_m` dari target. Biaya *pad* = jumlah `c_i · a` dalam footprint (integral image / `uniform_filter`). Kandidat gugur bila ada sel terlarang di footprint. Alasan gugur dihitung per jenis.
4. **Jalan (aturan biaya):**
   - `MCP_Geometric` dengan sumber = sel `road_mask`.
   - Biaya melintasi sel jalan yang sudah ada = **0**, termasuk sel jalan di permukiman/air (jembatan).
   - Biaya melintasi sel lain = `c_i · (road_width_m · 20 m)/10⁴` (seluruh suku Persamaan 3, termasuk konstruksi).
   - Sel `hard_constraint` yang bukan jalan bernilai **tak hingga** (tidak boleh dilintasi). Buffer permukiman 100 m hanya berlaku untuk *pad*; untuk jalan baru, yang terlarang hanya sel WorldCover 50 (built-up) dan 80 (air).
   - Hutan dan LSD boleh dilintasi dengan biayanya.
   - Biaya jalan kandidat = biaya kumulatif di sel pusat *pad*. Jalur ditelusuri (`traceback`) hanya untuk opsi yang ditampilkan.
   - **Sel jalan baru** (bukan jalan lama, bukan di dalam *pad*) dihitung ke `area_*_ha`, `area_by_class`, dan `co2_loss_t` dengan luas `panjang_sel · road_width_m`.
   `# ponytail: biaya jalan diukur sampai pusat pad sehingga beberapa sel pad terhitung dua kali (≤ ~4 sel); ganti ke tepi pad terdekat bila selisih terlihat di uji.`
   Karena itu, untuk perhitungan luas (bukan biaya), sel jalur yang berada di dalam footprint *pad* tidak dihitung ulang.
5. **Lokasi konvensional (rank 0, label "K"):** dengan `nearest`, kandidat sah yang jaraknya terkecil ke target. Dengan `nearest_lsd80`, kandidat sah terdekat yang ≥ 80% selnya `in_lsd`. Bila tidak ada, status `no_feasible_site`.
6. **Alternatif (rank 1–3, label "A", "B", "C"):** urut total biaya naik (A = termurah), lalu *non-max suppression* dengan jarak pusat minimal 300 m. Lokasi konvensional tidak dihitung sebagai alternatif. Bila A berjarak < 100 m dari K, keluaran `already_optimal = true`.
7. Untuk tiap opsi hitung:
   - `area_total_ha`, `area_forest_ha`, `area_lsd_ha` (pad + jalan baru)
   - `co2_loss_t` (karbon lahan) dan `well_debt_t = co2_loss_t + diesel_t`
   - `cost_rp` beserta komponennya {pnbp, karbon, lsd, bio, konstruksi}
   - `road_length_m`, `dist_to_target_m`
   - GeoJSON *pad* & jalan (EPSG:4326)
   - **Persentase di headline** = `(K.well_debt_t − X.well_debt_t) / K.well_debt_t`, yaitu terhadap **total utang karbon sumur** termasuk solar, sama dengan paper (−48%).
8. Bila tidak ada kandidat sah: `status='no_feasible_site'` beserta hitungan alasan gugur.

Keluaran `SitingResult`: `options[0..3]`, `rejected_counts`, `already_optimal`, `compute_ms`, `engine_version`.
**Kinerja:** p95 ≤ 3 detik untuk default (jendela ±900 × 900 sel) di 1 vCPU. Cache COG disalin ke `/tmp/kc-cache` saat startup API.

### 6.3 Well Carbon Ledger (Persamaan 4) (`engines/ledger.py`)

```
D_w = Σ_k A_k · (C_k − C_pad) · 44/12  +  V · t · EF
T   = D_w / (A_r · s)            # A_r = rasio_restorasi · luas_dibuka; s = laju (alami/tanam)
```

Uji penerimaan (`api/tests/test_ledger.py`), toleransi ±1 pada pembulatan paper:

| Kasus | Input | Harus menghasilkan |
|---|---|---|
| Tanpa siting | 2 ha hutan tanaman (100,4) + 2 ha kebun campur (77,6); V=4.000; t=20 | lahan 1.261; solar 214; total 1.476 tCO₂; T(1:1, 5,5)=67 th; T(1:1, 18,4)=20 th; T(3:1, 18,4)=6,7 th |
| Dengan siting | 0,5 ha hutan tanaman + 1,0 kebun campur + 2,0 tegalan (16,9) | lahan 554; total 768 (−48%); T = 40 / 12 / 4,0 th |

Kurva serapan berbasis umur (P1): `s(age)` linear sampai 20 tahun, lalu turun 50% **[bebas bentuk persis]**. Wajib diberi label Asumsi.

### 6.4 Ekonomi (`engines/economics.py`)

```
kas_per_sumur      = A · tarif · annuity(L, r) + A · rehab                 # Rp
karbon_per_sumur   = E · p
manfaat_tahunan    = N · per_sumur
NPV                = −CAPEX + (manfaat_tahunan − OPEX) · annuity(H, r)
payback            = CAPEX / (manfaat_tahunan − OPEX)   (None bila ≤ 0)
titik_impas_N      = (CAPEX / annuity(H, r) + OPEX) / kas_per_sumur
tornado            = NPV kas pada batas bawah/atas tiap parameter, parameter lain di kasus dasar
```

Preset dan uji penerimaan (`api/tests/test_economics.py`), M = miliar:

| Preset | A | tarif (juta) | L | rehab (juta) | E | p | N | CAPEX | OPEX | kas/sumur | NPV kas | NPV kas+karbon | payback |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pilot_hutan | 1,5 | 6,6 | 10 | 25 | 707 | 80.000 | 10 | 1,25 | 0,70 | 98,3 jt | −0,18 M | +1,97 M | 4,4 th |
| phe_rendah | 0,5 | 2,2 | 5 | 10 | 200 | 40.000 | 40 | 3,0 | 2,5 | 9,2 jt | −11,1 M | −9,9 M | None |
| phe_dasar | 1,5 | 6,6 | 10 | 25 | 707 | 80.000 | 80 | 3,0 | 2,5 | 98,3 jt | 17,3 M | 34,5 M | 0,6 th |
| phe_tinggi | 3,0 | **6,6** | 20 | 50 | 1.200 | 208.600 | 160 | 3,0 | 2,5 | 318,6 jt | 180,7 M | 332,6 M | <1 th |

Titik impas: phe_dasar ≈ 33,5 sumur; pilot_hutan ≈ 10,5 sumur.

**Rentang parameter ekonomi** (slider + validasi 400; di-seed ke `ref.parameter` dengan prefiks `econ_`, provenance sesuai Tabel IV: luas/umur/rehab/CAPEX/OPEX = asumsi, tarif/harga = fakta, E = estimasi):

| key | default (phe_dasar) | slider | tornado |
|---|---|---|---|
| `econ_forest_ha_per_well` | 1,5 | 0–5 | 0,5–3,0 |
| `econ_pnbp_rp_ha_yr` | 6,6 jt | 1–30 jt | 2,2–26,4 jt |
| `econ_permit_years` | 10 | 1–30 | 5–20 |
| `econ_rehab_rp_ha` | 25 jt | 0–100 jt | 10–50 jt |
| `econ_avoided_co2_t` | 707 | 0–2.000 | — |
| `econ_carbon_price_rp_t` | 80.000 | 0–250.000 | — |
| `econ_wells_per_year` | 80 | 0–300 | 40–160 |
| `econ_capex_rp` | 3,0 M | 0,5–10 M | — |
| `econ_opex_rp_yr` | 2,5 M | 0,3–6 M | 4,0 → 1,5 M |
| `econ_discount` | 0,10 | 0,05–0,15 | — |
| `econ_horizon_yr` | 5 | 3–10 | — |
Tornado phe_dasar (NPV kas, M): PNBP 5,0 / 72,7; luas hutan −2,5 / 47,2; sumur 2,4 / 47,2; rehab 10,5 / 28,7; umur izin 10,3 / 24,5; OPEX (4,0 → 1,5 M) 11,7 / 21,1.

> **Catatan diverifikasi orkestrator (1 Des):** baris "PHE, tinggi" di Tabel V paper hanya cocok bila tarif PNBP tetap Rp6,6 juta. Dengan Rp26,4 juta, NPV kas = Rp487 M. Preset mengikuti angka paper apa adanya. UI menampilkan catatan "tarif dasar dipertahankan" di preset ini.

### 6.5 Footprint Watch (`engines/watch.py` + pipeline `watch`)

- **Pipeline:** median VV periode A (60 hari sebelum) dan periode B (60 hari terakhir). Hitung `lr = 10·log10(B/A)`. Kandidat = sel dengan `lr ≤ −3 dB` **dan** tree/shrub di WorldCover. Sel digabung jadi poligon ≥ 0,1 ha → `ref.change_candidate`.
  `# ponytail: ambang tetap −3 dB, tanpa filter speckle adaptif; naikkan ke pendekatan RADD/GFW di R2.`
- **Engine:** `classify_alert(polygon, permits) → {inside_permit, area_outside_ha, severity, pnbp_exposure_rp}`.
  - `severity`: `pelanggaran` bila area di luar izin ≥ 0,1 ha dan berada di kawasan hutan; `perlu_cek` bila di luar izin tetapi bukan kawasan hutan; `pantau` bila di dalam izin.
  - `pnbp_exposure_rp = area_outside_ha_in_forest · tarif · pnbp_pelanggaran_kali` (Estimasi, per tahun).
- **Tenggat triase:** 7 hari sejak `detected_at` untuk `pelanggaran`, 14 hari untuk `perlu_cek`.
- **Simulasi pelanggaran** (Demo): `POST /alerts/simulate {well_id}` hanya untuk sumur yang punya `app.permit`, yaitu berstatus `drilling`/`completed`. Bila `well_id` tidak dikirim, API memakai sumur `drilling` seed di `blr`. API membuat poligon 0,3 ha yang menempel di tepi izin, ke arah poligon `kawasan_hutan` terdekat dalam 500 m, sehingga ≥ 0,1 ha berada di luar izin **dan** di hutan. Bila tidak ada hutan dalam 500 m, poligon mengarah ke tree cover terdekat dan severity mengikuti aturan di atas. Label `demo`.

### 6.6 Restoration MRV (`engines/restoration.py`)

- `assess(event) → lolos` bila `625 ≤ kerapatan ≤ 1.100` **dan** `tumbuh ≥ 75%`.
- Serapan situs per tahun = `area_ha · s · f_tumbuh`.
  - P50 memakai `s` dasar.
  - P5/P95 = P50 × (0,6 / 1,4). Ini **Asumsi**: rentang ±40%, dan diganti selang hasil plot di R2.
- **Dua rekening, tanpa hitung ganda:**
  - **Rekening wajib** (`status ∈ {passed}`, tertaut ke sumur) **mengurangi utang D_w** sumur itu di Ledger, memakai **P50** kumulatif sejak `planted_on`. Rekening ini tidak pernah dihitung sebagai offset (uji unit eksplisit).
  - **Rekening sukarela** **tidak** mengurangi D_w. Serapannya masuk **Siap offset** = Σ **P5** kumulatif untuk situs `status = 'verified'`.
  - Dengan begitu satu ton serapan hanya muncul di satu tempat.

## 7. API (FastAPI)

Prefix `/v1`. Web memanggilnya sebagai `/api/v1/...` lewat rewrite. JSON memakai snake_case. Geometri dikirim sebagai GeoJSON EPSG:4326. Semua respons angka disertai `provenance` (`fakta|estimasi|asumsi|demo`) di level objek atau field.

| Metode & path | Peran | Fungsi |
|---|---|---|
| `POST /auth/login` {login, password} | publik | Set cookie `kc_session` (JWT HS256, 8 jam, httpOnly, SameSite=Lax, Secure) |
| `POST /auth/logout`, `GET /auth/me` | semua | |
| `POST /auth/switch` {role} | semua (hanya demo) | Ganti ke akun demo peran lain |
| `GET /aoi`, `GET /aoi/{id}` | semua | Batas, bbox, statistik ringkas |
| `GET /layers?aoi=` | semua | Daftar `ref.raster_layer` + URL tile TiTiler siap pakai (rescale, colormap) |
| `GET /zones?aoi=&kind=` | semua | GeoJSON FeatureCollection |
| `GET /point?aoi=&lon=&lat=` | semua | Nilai piksel: kelas, tC/ha, AGB P5/P50/P95, zona |
| `GET /targets?aoi=` | semua | Target sumur (demo + buatan pengguna) |
| `POST /targets` | perencana | Buat target dari klik peta |
| `POST /siting/runs` {target_id, params} | perencana, lahan, manajer | Jalankan engine, simpan run + opsi, kembalikan `SitingResult` |
| `GET /siting/runs/{id}` | semua | |
| `POST /proposals` {run_id, option_rank, note} | perencana | Buat proposal state `land_review` + tugas |
| `POST /proposals/{id}/transition` {to, note} | sesuai matriks App Flow §4.1 | 409 bila transisi tidak sah |
| `GET /wells`, `GET /wells/{id}` | semua | Ledger: D_w, komponen, T, kurva |
| `PATCH /wells/{id}` {status, solar_l_hari, durasi_bor_hari, spud_date} | perencana, manajer | |
| `POST /economics/compute` {params} | semua | Hasil + tornado (≤ 100 ms) |
| `GET /economics/presets` | semua | |
| `GET /alerts?aoi=&status=` · `POST /alerts/{id}/transition` | HSSE (tulis), semua (baca) | |
| `POST /alerts/simulate` {well_id} | HSSE, admin | Demo |
| `GET /restoration/sites` · `POST /restoration/sites/{id}/events` (multipart: CSV/foto) | HSSE (tulis) | |
| `GET /tasks?mine=` · `GET /activity?entity=&id=` | semua | |
| `GET /trust` | semua | validation_run, parameter, data_source, carbon_class, kehati_inventory |
| `GET /retro` | semua | Hasil retrospektif |
| `POST /ai/siting-brief` {run_id, lang} · `POST /ai/memo` {params, lang} | semua | `{text, source: "openai"|"template"}` |
| `GET /export/siting/{run_id}.geojson` · `.csv` · `GET /export/ledger.csv` | semua | |
| `GET /healthz` | publik | Cek DB + cache COG |

**Error:** format `{"error": {"code": "...", "message_id": "...", "message_en": "..."}}`. Kode: 400 validasi, 401, 403 peran, 404, 409 transisi, 422 Pydantic, 503 engine timeout (> 10 detik).

## 8. AI writer (`api/app/ai/`)

Port pola caliber `lib/ai.ts`:
- `facts.py` merakit fakta dari DB/engine. Request hanya boleh menyebut `run_id` atau parameter, tidak boleh mengirim angka sendiri.
- `rules.py` memuat `RULES_ID` (bahasa baku KBBI/EYD, angka gaya Indonesia "1.234,5", "Rp1,2 miliar", tanpa markdown) dan `RULES_EN`. Kosakata wajib: "jalan akses" (bukan LCP), "batas bawah" (bukan P5), "utang karbon", "lokasi konvensional". Larangan: mengarang angka, menyebut lokasi demo sebagai lokasi PHE asli, dan mengklaim kredit dari restorasi wajib.
- `writer.py`:
  - `complete()` memakai `httpx`, timeout 25 detik, dan JSON schema strict.
  - Batas `OPENAI_HOURLY_CAP` per jam, plus cache in-memory dengan kunci `(endpoint, run_id/params-hash, lang)`.
  - Saat key tidak ada atau panggilan gagal, sistem memakai template dari `facts` dengan `source="template"`.
- Uji: tanpa `OPENAI_API_KEY`, kedua endpoint mengembalikan teks template yang memuat angka dari fakta.

## 9. Web (Next.js)

- **Data:** server components memanggil API lewat `lib/api.ts` (fetch ke `API_URL` dengan meneruskan cookie). Interaksi (slider, run siting) memakai client components dengan fetch ke `/api/v1/...`. Tidak memakai pustaka state global. `useState` + URL search params cukup **[bebas]**.
- **Peta:** satu komponen `components/map/geo-map.tsx` (client, `dynamic(..., {ssr:false})`).
  - Prop: `layers`, `zones`, `features`, `onPick`.
  - Lapisan raster = source `raster` dengan tile TiTiler. Lapisan Demo memakai pola arsiran (fill-pattern).
- **Format angka:** `lib/format.ts` adalah satu-satunya tempat format. ID: `Rp1,2 miliar`, `Rp350 juta`, `1.234,5`. EN: `Rp 1.2 B`, `Rp 350 M`, `1,234.5`.
- **i18n:** `t(id, en)` seperti caliber, dengan bahasa dari cookie `kc_lang` (default `id`).
- **Status:** `lib/status.ts` memetakan status domain ke warna + ikon + kata (Design Brief §3).

## 10. Kebutuhan non-fungsional

| Area | Syarat |
|---|---|
| Kinerja | Siting p95 ≤ 3 detik; `/economics/compute` ≤ 100 ms; peta first paint ≤ 2,5 detik di broadband; JS halaman Siting ≤ 350 KB gz di luar MapLibre |
| Keamanan | Sesi httpOnly. Hash kata sandi `hashlib.scrypt` (n=2¹⁴, r=8, p=1) + salt. Otorisasi per peran di setiap router (`deps.require_role`). SQL hanya parameterized. Upload dibatasi CSV/JPG/PNG ≤ 10 MB dan disimpan di bucket privat dengan URL bertanda tangan 1 jam. Rate limit login 10/menit/IP. `SUPABASE_SERVICE_KEY` tidak pernah ke browser |
| Data rahasia (R2) | Koordinat sumur asli hanya di lingkungan TI PHE; COG bucket privat + TiTiler bertanda tangan |
| Aksesibilitas | WCAG 2.2 AA: kontras ≥ 4,5:1, fokus terlihat, status tidak hanya warna, peta punya alternatif tabel, target sentuh ≥ 44 px |
| Keandalan demo | `/healthz` dipantau. Snapshot DB demo bisa di-reset lewat `POST /admin/reset-demo` (admin). Video cadangan jalur demo direkam 8 Des |
| Observabilitas | Log JSON terstruktur (request id, durasi, peran). `compute_ms` disimpan per run siting |
| Portabilitas | Docker untuk api dan titiler. SQL migrasi murni tanpa fitur khusus Supabase, supaya bisa dipindah ke Postgres/PostGIS di TI PHE |

## 11. Pengujian

| Lapisan | Wajib |
|---|---|
| Engine | Uji reproduksi Tabel III/V dan tornado (§6.3–6.4). Siting di raster sintetis dengan optimum yang diketahui. Klasifikasi alert. Aturan offset wajib/sukarela |
| Pipeline | Aturan kelas karbon §5.5 (tabel kebenaran). Determinisme data Demo (seed). Ekspor COG valid (`rio cogeo validate`) |
| API | Matriks otorisasi peran × endpoint tulis. Transisi proposal sah/tidak sah. Fallback AI tanpa key |
| E2E (Playwright, terhadap produksi) | Jalur demo App Flow §6 dari login sampai Retrospektif. Dijalankan 3× pada 8 Des |
