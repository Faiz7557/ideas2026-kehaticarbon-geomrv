# DECISIONS — Log Keputusan Orkestrator

Format: tanggal · keputusan · alasan · tugas terdampak.

| Tanggal | Keputusan | Alasan | Tugas terdampak |
|---|---|---|---|
| 2026-12-01 | Arsitektur B dipilih pengguna; hero Smart Siting; UI ID+EN | Keputusan pengguna (PRD, TRD) | Semua |
| 2026-12-01 | M0 dikerjakan langsung oleh sesi utama (Sonnet 5.5), tanpa dispatch subagen `kc-*` | Subagen proyek belum termuat di sesi ini; tugas M0 kecil dan berurutan. Kartu, TDD, dan batas file tetap diikuti | 0.1–0.5 |
| 2026-12-01 | Paket Python dikelola dengan `uv` (`pyproject.toml` + `[dependency-groups] dev`), Python 3.12 | `uv` sudah ada di mesin pengembang dan CI (`astral-sh/setup-uv`); tidak menambah dependensi runtime | 0.1, CI |
| 2026-12-01 | Cookie `Secure` dikendalikan env `COOKIE_SECURE` (default `true`; `false` hanya untuk dev lokal http) | Browser menolak cookie `Secure` di `http://localhost`; produksi tetap Secure | 0.4 |
| 2026-12-01 | Pipeline memakai `odc-stac` (pilihan **[bebas]** TRD §3) dan `pyyaml` untuk `config/aoi.yaml` | TRD §3 membebaskan odc-stac/stackstac; `aoi.yaml` butuh parser YAML | 0.1, 1.1 |
