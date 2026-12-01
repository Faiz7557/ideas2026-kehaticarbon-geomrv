# KehatiCarbon GeoMRV — Prototype Dashboard

Dashboard GeoAI pengeboran rendah karbon untuk final **IDEAS 2026** (Tim ESGENZ, Universitas Airlangga). Prototype ini adalah turunan langsung dari full paper "KehatiCarbon GeoMRV: GeoAI Pengeboran Rendah Karbon dari Pemilihan Lokasi hingga Restorasi Lahan" (`../paper/`).

**Hero:** *Smart Siting*. Pengguna memilih target sumur, lalu sistem menampilkan tiga alternatif lokasi *well pad* beserta jalan akses termurahnya. Setiap alternatif dibandingkan dengan lokasi konvensional dalam hektare hutan/LSD, ton CO₂, dan Rupiah. Keputusan lalu mengalir ke Buku Karbon Sumur, Footprint Watch, dan Restoration MRV.

**Status:** dokumen perencanaan selesai (1 Des 2026). Implementasi mengikuti `docs/06_IMPLEMENTATION_PLAN.md`.

## Dokumen

| # | Dokumen | Isi |
|---|---|---|
| 00 | [Blueprint Caliber](docs/00_BLUEPRINT_CALIBER.md) | Analisis dashboard caliber-final dan pelajaran yang dipakai |
| 01 | [PRD](docs/01_PRD.md) | Masalah, tujuan/non-tujuan, pengguna, fitur P0–P2, metrik, rilis, klaim |
| 02 | [TRD](docs/02_TRD.md) | Arsitektur B, stack, data & pipeline, rumus engine, API, AI, NFR |
| 03 | [App Flow](docs/03_APP_FLOW.md) | Peta situs, alur per peran, mesin status, perilaku layar, jalur demo 5 menit |
| 04 | [Design Brief](docs/04_DESIGN_BRIEF.md) | Karakter, bahasa status, tag asal, token, kartografi, wireframe, copy |
| 05 | [Backend Schema](docs/05_BACKEND_SCHEMA.md) | DDL PostGIS (`ref`, `app`), seed, kueri kontrak, migrasi R2 |
| 06 | [Implementation Plan](docs/06_IMPLEMENTATION_PLAN.md) | Tugas TDD per milestone M0–M5, agen per tugas, gerbang, cut list |

## Model kerja agen

Lihat [AGENTS.md](AGENTS.md).

| Peran | Model · effort | Wujud |
|---|---|---|
| Orkestrator | Opus 5.5 · high | Sesi utama Claude Code |
| Eksekutor | Sonnet 5.5 · medium | Subagen `kc-executor`, reviewer `kc-reviewer` (`.claude/agents/`) |
| Tugas ringan | Haiku 5.5 · high | Subagen `kc-light` |

Mulai implementasi dengan membuka Claude Code di folder `prototype/`, memilih Opus 5.5 dengan effort high, lalu meminta: *"Jalankan docs/06_IMPLEMENTATION_PLAN.md mulai M0 sesuai AGENTS.md."*

## Arsitektur singkat

```
Pipeline Python (STAC Planetary Computer, OSM, KLHK) ─► COG + PMTiles (Supabase Storage) + PostGIS `ref`
Next.js 16 (Vercel) ── Web Worker siting (TS, baca COG via geotiff.js) ── MapLibre ◄─ PMTiles statis
        └─/api rewrite─► FastAPI (Render Free: auth, alur kerja, ledger/ekonomi/watch/restorasi, AI writer) ─► PostGIS `app`
```

Semua hosting gratis tanpa kartu kredit dan **tanpa Railway**: Vercel Hobby, Render Free, dan Supabase Free (login GitHub). Batasan paket gratis dan cadangan hari H (Cloudflare quick tunnel) dijelaskan di TRD §1.
