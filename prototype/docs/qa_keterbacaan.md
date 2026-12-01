# QA Keterbacaan (Task 5.2, diperluas)

> Spec: `docs/superpowers/specs/2026-12-01-nuansa-kontur-design.md` §6. Tanggal: 1 Des 2026.
> Harness: `web/tests/e2e/qa-shots.spec.ts` + `web/tests/e2e/qa/qa-check.ts`.
> Jalankan: `E2E_BASE_URL=<url> QA_TAG=<folder> [QA_STRICT=1] npx playwright test qa-shots` (Edge terpasang).

**Cakupan:** `/login` (375, 1024, 1366, 1920), lalu `/siting`, `/siting/runs/[id]` (setelah Jalankan T-01), `/baseline`, `/ledger`, `/ledger/[sumur pertama]`, `/economics`, `/watch?aoi=blr`, `/restoration`, `/trust`, `/retro`, `/tasks` (375, 1366, 1920). `/siting` dan `/economics` juga diuji dalam EN di 375 dan 1366.

**Pemeriksaan otomatis per halaman:**
- `hscroll`: scroll horizontal.
- `clipped`: teks terpotong, elemen keluar viewport (kecuali di dalam kontainer yang memang bisa digeser), lapisan peta terpotong, atau gambar rusak.
- `overlap`: legenda/atribusi/kontrol peta saling menimpa, tekstur header di belakang teks, atau panel login salah tampil.
- `tap`: target sentuh < 44 px di 375 px.
- `space`: kartu meregang > 160 px melewati isinya.
- `legend`: grafik dengan ≥ 2 seri tanpa legenda.

## Temuan dan perbaikan

| # | Halaman | Lebar | Kriteria §6 | Temuan (sebelum) | Perbaikan | Status |
|---|---|---|---|---|---|---|
| 1 | `/siting`, `/siting/runs`, `/baseline` | 1366, 1920 | 1 | Legenda peta (kiri bawah) tertimpa atribusi MapLibre; "Bank restorasi Kehati" tertutup | Legenda dipindah ke kiri atas (di bawah tab lapisan pada `/siting`); atribusi tetap utuh di bawah | Lulus |
| 2 | Semua halaman | 375 | 7 | 59 target sentuh < 44 px: tombol segmen 34 px, select 40 px, zoom peta 29 px, tautan sumur di tabel 16 px, "Masuk dengan kata sandi" 22 px | Satu aturan CSS di `globals.css` (≤ 640 px): `min-height: 44px` untuk tombol/select/input, zoom peta 44×44, tautan sel tabel 44 px | Lulus |
| 3 | `/siting`, `/siting/runs` | 1366, 1920 | 4 | Kartu kontrol kiri meregang setinggi peta/daftar opsi (223–815 px kosong) | `xl:self-start` | Lulus |
| 4 | `/economics` | semua | 5 | Grafik sensitivitas tanpa legenda batang oranye/biru; garis referensi tanpa keterangan | Legenda Recharts "Batas atas / Batas bawah" + keterangan garis di subjudul | Lulus |
| 5 | `/economics` | 1366, 1920 | 4 | Kartu grafik meregang 166 px di bawah grafik | `xl:self-start` | Lulus |
| 6 | `/trust` | semua | 6 | Register parameter menampilkan faktor emisi solar sebagai "0,00 tCO2/L" (nilai 0,00268 dibulatkan ke 2 desimal); bilangan bulat tampil ",00" | `paramDigits()` di `lib/format.ts`: bilangan bulat tanpa desimal, faktor < 0,1 dengan 2 angka penting ("0,0027") | Lulus |
| 7 | `/login` | 1024–1920 | 2 | (baru) Gambar lanskap dialihkan ke `/login` oleh gerbang `proxy.ts` | `kontur/` dikecualikan dari matcher proxy | Lulus |
| 8 | `/siting`, `/baseline` | 1280 (jendela Windows dengan scrollbar) | 1 | Legenda peta menyentuh tombol zoom (review akhir) | Legenda `/siting` turun ke bawah zoom; lebar legenda dibatasi `calc(100% - 4.5rem)` | Lulus |
| 9 | `/siting/runs` | 375 | 1 | Tombol zoom peta tergambar di atas navigasi bawah HP, menutupi "Lainnya" | Navigasi bawah `z-20` | Lulus |

Tidak ada temuan struktural yang perlu keputusan pemilik (`tests/e2e/qa/known.json` kosong).

## Bukti
- Sebelum: `docs/screenshots/sebelum/` (kode `origin/main` 1 Des, build lokal + API produksi), `report.json` 62 temuan.
- Sesudah: `docs/screenshots/sesudah/` (`next start` lokal dari kode `main` terbaru + API produksi, `QA_STRICT=1`), `report.json` = 0 temuan. Ulangi terhadap URL produksi setelah Vercel men-deploy commit ini.
- Lighthouse Accessibility: lihat bagian di bawah.

## Lighthouse Accessibility
Lighthouse 12, Edge headless, sesi tamu perencana, build lokal kode `main` terbaru:

| Halaman | Skor |
|---|---|
| `/siting` | 96 |
| `/ledger/[id]` | 100 |
| `/economics` | 100 |
