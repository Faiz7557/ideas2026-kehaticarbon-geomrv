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
| 2026-12-01 | Pipeline memakai `odc-stac` (pilihan **[bebas]** TRD §3) dan `pyyaml` untuk `config/aoi.yaml` | TRD §3 membebaskan odc-stac/stackstac; `aoi.yaml` butuh parser YAML | 0.1, 1.1 |
