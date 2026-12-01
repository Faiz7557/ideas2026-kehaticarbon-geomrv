# DECISIONS — Log Keputusan Orkestrator

Format: tanggal · keputusan · alasan · tugas terdampak.

| Tanggal | Keputusan | Alasan | Tugas terdampak |
|---|---|---|---|
| 2026-12-01 | Arsitektur B dipilih pengguna; hero Smart Siting; UI ID+EN | Keputusan pengguna (PRD, TRD) | Semua |
| 2026-12-01 | M0 dikerjakan langsung oleh sesi utama (Sonnet 5.5), tanpa dispatch subagen `kc-*` | Subagen proyek belum termuat di sesi ini; tugas M0 kecil dan berurutan. Kartu, TDD, dan batas file tetap diikuti | 0.1–0.5 |
| 2026-12-01 | Paket Python dikelola dengan `uv` (`pyproject.toml` + `[dependency-groups] dev`), Python 3.12 | `uv` sudah ada di mesin pengembang dan CI (`astral-sh/setup-uv`); tidak menambah dependensi runtime | 0.1, CI |
| 2026-12-01 | Cookie `Secure` dikendalikan env `COOKIE_SECURE` (default `true`; `false` hanya untuk dev lokal http) | Browser menolak cookie `Secure` di `http://localhost`; produksi tetap Secure | 0.4 |
| 2026-12-01 | i18n: `lib/i18n.ts` mengekspor `makeT(lang)` yang mengembalikan `t(id, en)`; klien memakai `useT()` dari `components/ui/lang.tsx` (file tambahan di luar kartu 0.5) | `t()` butuh bahasa dari cookie `kc_lang`; server membaca cookie, klien lewat context, tanpa state global | 0.5, semua halaman |
| 2026-12-01 | Next 16 `cacheComponents` dibiarkan aktif (bawaan `create-next-app`); sesi + bahasa dibaca di dalam `<Suspense>` pada `(main)/layout.tsx`; `proxy.ts` hanya gerbang optimistis cookie | Aturan prerender Next 16; otorisasi sebenarnya tetap di API | 0.5, M2–M4 |
| 2026-12-01 | Docker Desktop lokal: folder `%LOCALAPPDATA%\Docker\run` dipindah ke `run.stale-20261201` karena socket `dockerInference` basi membuat Docker crash saat start | Lingkungan dev pengguna; bukan bagian repo | — |
| 2026-12-01 | Band `hard_constraint` dikodekan: 0 tidak ada, 1 permukiman + buffer, 2 air, 3 lainnya/tanpa kelas | Engine perlu membedakan alasan gugur (`rejected_counts`) dan aturan jalan baru (air terlarang, buffer boleh dilintasi) tanpa band tambahan | 1.3, 1.8 |
| 2026-12-01 | `rejected_counts` memakai kunci `permukiman, air, lainnya, lereng, luar_aoi, tanpa_akses` | `tanpa_akses` = tidak ada jalan yang bisa dicapai dari pusat pad; `lainnya` = kode 3 | 1.8, 2.3 |
| 2026-12-01 | Opsi A–C: 8 kandidat termurah (perkiraan integral + biaya kumulatif jalan) setelah NMS 300 m dihitung tepat, lalu diurutkan ulang dengan biaya tepat | Biaya perkiraan menghitung ganda sel pad di jalur jalan (ponytail TRD §6.2); urutan akhir harus konsisten dengan `cost_rp` yang dilaporkan (invarian §6.2.1 no. 6) | 1.8 |
| 2026-12-01 | `already_optimal` = tidak ada alternatif, **atau** biaya A ≥ biaya K, **atau** A < 100 m dari K | K dikecualikan dari alternatif sehingga syarat jarak saja hampir tidak pernah terpenuhi pada grid 100 m | 1.8, 2.3 |
| 2026-12-01 | Dev dependency `@types/proj4` | Tipe untuk `proj4` (sudah di TRD §3) | 1.8 |
| 2026-12-01 | **Gerbang G1 (lokal)**: Tabel III/V/tornado/titik impas hijau (pytest), siting TS 96–162 ms per target di AOI nyata, 9 lapisan aktif per AOI, COG lolos `cog_validate`. Opsi A T-04 berjarak 9 m dari kawasan hutan (≤ 50 m) → T-04 tetap sumur seed `blr` | Hasil `precompute-siting.ts` + PostGIS | 1.x, 030 |
| 2026-12-01 | Query KLHK SIGAP gagal untuk kedua AOI → kawasan hutan memakai aturan cadangan TRD §5.4 (kluster tree cover ≥ 100 ha), berlabel **Demo** | Endpoint publik tidak mengembalikan FeatureCollection | 1.1–1.3, UI |
| 2026-12-01 | Model AGB v0: `blr` lolos gerbang (R² 0,788; cakupan 0,909), `bjn` gagal tipis (R² 0,586; cakupan 0,939). Engine tetap `frl_class` | TRD §5.5; hasil ditampilkan jujur di Peta Karbon dan Cek Data | 1.4, 3.3 |
| 2026-12-01 | ESA CCI Biomass v6 dibaca per jendela via `/vsicurl/` (HTTP range ke CEDA), tanpa mengunduh tile penuh | Menghemat ±200 MB; tidak perlu akun | 1.4 |
| 2026-12-01 | `fetch` S1: band `vv`/`vh` dideklarasikan lewat `stac_cfg` | odc-stac tidak mengenali alias `vh` dari metadata koleksi | 1.1 |
| 2026-12-01 | Pipeline memakai `odc-stac` (pilihan **[bebas]** TRD §3) dan `pyyaml` untuk `config/aoi.yaml` | TRD §3 membebaskan odc-stac/stackstac; `aoi.yaml` butuh parser YAML | 0.1, 1.1 |
| 2026-12-01 | Router `aoi/layers/params/zones/targets` digabung di `api/app/routers/data.py`; `tasks` + `activity` di `routers/proposals.py` | Endpoint kecil dan berbagi helper; jumlah file tetap ≤ 300 baris | 2.1, 2.4 |
| 2026-12-01 | **Gerbang G2 (lokal)**: run T-01 di browser (worker + simpan API), proposal A disetujui berantai Lahan → HSSE → Manajer → sumur `T-01-A` `planned`. Uji Playwright (`map.spec.ts`, `demo-path.spec.ts`) dipindah ke M5 bersama E2E produksi | Belum ada produksi; uji manual lokal mencakup jalur yang sama | 2.2, 5.x |
| 2026-12-01 | Halaman klien memakai pola `page.tsx` (server, tipis) + `view.tsx` (`"use client"`) | Konsisten dengan `/siting`; `page.tsx` tetap hanya mengekspor default | 3.x, 4.x |
| 2026-12-01 | **Gerbang G3 (lokal)**: Ledger (2 sumur demo, kurva utang vs serapan), Ekonomi (Tabel V: Rp98,3 juta; NPV Rp17,3 M / Rp34,5 M; payback 0,6 th; impas ±33), Cek Data (gerbang, jebakan Kehati 29×/41×, register), Peta Karbon (inspektor piksel COG), Retro R-01 (LSD dihindari 3,1 ha; hemat Rp2,8 M) tampil dengan angka API dan tag asal | Uji manual di browser lokal | 3.1–3.4 |
| 2026-12-01 | Simulasi pelanggaran: koridor 40 m dari tepi izin menuju titik di tengah massa hutan dalam 200 m (`ST_PointOnSurface`), +30 m ke dalam hutan, dikurangi izin | Titik hutan terdekat sering berupa tonjolan tipis sehingga < 0,1 ha di hutan; pada seed T-04-A hasilnya 0,298 ha → `pelanggaran`, eksposur ±Rp19,7 juta/th | 4.1 |
| 2026-12-01 | `storage.py`: Supabase bucket `evidence` bila `SUPABASE_URL`/`SUPABASE_SERVICE_KEY` ada; tanpa itu penyimpanan in-process + URL bertanda tangan HMAC 1 jam (dev/tes saja) | Render tanpa disk persisten; dev lokal tanpa akun Supabase | 4.2 |
| 2026-12-01 | **Gerbang G4 (lokal)**: Watch + simulasi (pelanggaran), Restorasi + aturan offset (wajib 409 saat verifikasi), AI writer dengan fallback template, toggle EN. 92 tes API lolos | Produksi menunggu akun hosting | 4.x |
