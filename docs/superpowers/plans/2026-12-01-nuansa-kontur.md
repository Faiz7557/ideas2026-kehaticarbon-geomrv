# Nuansa "Kontur" + QA Keterbacaan Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Menambah nuansa hijau di bingkai dashboard (sidebar, login, header) dan membuat semua halaman bebas overlap, terpotong, dan scroll horizontal di 375/1366/1920 px.

**Architecture:** Aset statis (citra Sentinel-2 + kontur dari DEM) dibuat sekali oleh skrip pipeline dan di-commit ke `web/public/kontur/`. Bingkai memakai token CSS baru `--chrome*`. Harness Playwright memotret setiap halaman di tiga lebar dan memeriksa DOM secara otomatis (overflow, terpotong, target sentuh, overlap lapisan peta/header); temuannya diperbaiki sampai laporan bersih.

**Tech Stack:** Next.js 16 + Tailwind 4 (`prototype/web`), Vitest, Playwright 1.65 dengan Edge terpasang, Python 3.12 via `uv` (rasterio, numpy, matplotlib, pillow) untuk aset, Lighthouse CLI.

**Spec:** `docs/superpowers/specs/2026-12-01-nuansa-kontur-design.md`

## Global Constraints

- Semua kerja di worktree `C:\Uner\Lomba\kc-fe` (branch `fe-kontur`). **Jangan pernah** menjalankan `stash`, `reset`, `checkout --`, `restore`, atau `pull --autostash` di checkout utama `C:\Uner\Lomba\Pertamina Paper Competition`; checkout itu berisi pekerjaan belum-commit milik sesi lain.
- Push: dari worktree, `git pull --rebase origin main` lalu `git push origin HEAD:main`. Pesan commit tanpa atribusi Claude.
- Warna data, peta, status, opsi siting, grafik, dan `--accent` **tidak diubah**.
- Tanpa daun, ikon bumi/daur ulang, foto hutan stok, gradien hijau besar, atau teks klaim lingkungan.
- Kontras teks ≥ 4,5:1; elemen grafik ≥ 3:1; target sentuh ≥ 44 px di 375 px.
- Atribusi "Sentinel-2 & Copernicus DEM" tampil di panel lanskap login.
- Tidak ada gerak baru (Design Brief §8 tetap).
- Batas perbaikan QA: jarak, ukuran, urutan elemen yang ada, posisi legenda/atribusi, legenda grafik, pemotongan/overflow. Tidak menyusun ulang halaman, tidak menambah/menghapus KPI/konten, tidak mengubah alur. Pelanggaran struktural dicatat dan ditanyakan.
- Playwright memakai `channel: "msedge"` (browser bawaan Playwright tidak terunduh).
- Produksi: `https://kehaticarbon-geomrv.vercel.app`, login tamu lewat tombol "Coba demo" (`POST /api/v1/auth/guest`, `DEMO_OPEN` aktif). API Render bisa tidur ±60 dtk.

## Review Focus

1. **Teks EN lebih panjang** di `/siting` dan `/economics` 375 px. → Task 1 harness juga menjalankan keduanya dengan cookie `kc_lang=en`.
2. **Hasil siting yang sudah dijalankan** (`/siting` setelah Jalankan): 4 kartu opsi + legenda di 375 px. → Task 1 harness punya langkah "Jalankan T-01".
3. **Tekstur header di 1280–1366 px dengan headline panjang** tidak boleh di belakang teks. → Task 4 aturan `header-texture`.
4. **API cold start** memberi temuan palsu. → Task 1 menunggu `networkidle` + tanpa `[aria-busy="true"]`.
5. **Login di 1024 px**: kartu login < 360 px. → Task 5 memeriksa lebar kartu.

---

## File Structure

| File | Tanggung jawab |
|---|---|
| `prototype/web/tests/e2e/qa/qa-check.ts` (baru) | Pemeriksaan DOM: overflow, terpotong, target sentuh, overlap lapisan |
| `prototype/web/tests/e2e/qa-shots.spec.ts` (baru) | Loop halaman × lebar, screenshot, laporan JSON |
| `prototype/pipeline/scripts/make_kontur.py` (baru) | Membuat `s2-bjn.webp`, `kontur-bjn.svg`, `meta.json` |
| `prototype/web/public/kontur/*` (baru) | Aset statis hasil skrip |
| `prototype/web/lib/kontur-assets.test.ts` (baru) | Anggaran ukuran + validitas aset |
| `prototype/web/lib/contrast.test.ts` (baru) | Rasio kontras token bingkai dari `globals.css` |
| `prototype/web/app/globals.css` | Token `--chrome`, `--chrome-line`, `--chrome-ink` |
| `prototype/web/components/ui/shell.tsx` | Sidebar memakai `--chrome` |
| `prototype/web/components/ui/page-header.tsx` | Grid dua kolom + tekstur kontur |
| `prototype/web/app/login/page.tsx` | Panel lanskap ≥ 1024 px |
| file yang ditunjuk temuan QA | Perbaikan keterbacaan |
| `prototype/docs/04_DESIGN_BRIEF.md`, `DECISIONS.md`, `qa_keterbacaan.md` (baru) | Keputusan dan hasil QA |

---

### Task 1: Harness QA + baseline "sebelum"

**Interfaces — Produces:**
- `export type Finding = { page: string; width: number; lang: "id" | "en"; kind: "hscroll" | "clipped" | "tap" | "overlap"; selector: string; detail: string }`
- `export async function checkPage(page: Page, meta: { page: string; width: number; lang: "id" | "en" }): Promise<Finding[]>`
- Env spec: `QA_TAG` (folder keluaran), `QA_STRICT=1` (gagal bila ada temuan), `E2E_BASE_URL`.
- Atribut `data-qa-layer="<nama>"` = elemen yang tidak boleh saling menimpa.

- [ ] **Step 1:** `npm ci` di `C:\Uner\Lomba\kc-fe\prototype\web`.
- [ ] **Step 2:** `checkPage` (lewat `page.evaluate`, elemen terlihat di `main`/`aside`):
  - `hscroll`: `documentElement.scrollWidth > innerWidth + 1`.
  - `clipped`: elemen berteks, `overflow` ∈ {hidden, clip}, `scrollWidth > clientWidth + 1` atau `scrollHeight > clientHeight + 1`, kecuali ellipsis ber-`title`; plus elemen dengan `rect.right > innerWidth + 1`.
  - `tap` (lebar ≤ 400): `button, a, input, select, [role=button]` sisi < 44 px, kecuali `a` di dalam teks paragraf.
  - `overlap`: pasangan dari `.maplibregl-ctrl-attrib, .maplibregl-ctrl-group, [data-qa-layer]` yang beririsan > 1 px.
- [ ] **Step 3:** `qa-shots.spec.ts`: login tamu, `PAGES` = `/login`, `/siting`, `/siting` setelah Jalankan T-01, `/baseline`, `/ledger`, `/ledger/T-02-A`, `/economics`, `/watch?aoi=blr` (sebelum/sesudah simulasi), `/restoration`, `/trust`, `/retro`, `/tasks`; `WIDTHS` 375×812, 1366×768, 1920×1080; `/siting` dan `/economics` juga EN. JPEG q60 fullPage ke `../docs/screenshots/${QA_TAG}/`, temuan ke `report.json`.
- [ ] **Step 4:** Baseline produksi `QA_TAG=sebelum`. Laporan **harus** memuat overlap legenda vs atribusi di `/siting`; kalau tidak, perbaiki `checkPage`.
- [ ] **Step 5:** Commit `test(qa): harness keterbacaan 375/1366/1920 dan baseline sebelum`.

### Task 2: Aset kontur dan citra

**Produces:** `/kontur/s2-bjn.webp`, `/kontur/kontur-bjn.svg` (`fill="none"`, `viewBox="0 0 W H"` = dimensi WebP), `/kontur/meta.json` = `{ width, height, bbox_wgs84, interval_m, sources: ["Copernicus Sentinel-2", "Copernicus DEM GLO-30"], aoi: "bjn" }`.

- [ ] **Step 1:** Tes gagal `lib/kontur-assets.test.ts`: total ≤ 300 KB; `viewBox` = `0 0 ${meta.width} ${meta.height}`; ≥ 20 `<path`; tidak ada `fill` selain `none`; `meta.sources` memuat `"Copernicus DEM GLO-30"`.
- [ ] **Step 2:** `npx vitest run lib/kontur-assets.test.ts` → FAIL.
- [ ] **Step 3:** `pipeline/scripts/make_kontur.py` (PEP 723: rasterio, numpy, matplotlib, pillow), argumen `--raw`, `--out`, `--interval` (default 10 m). Band `[2,1,0]` dari `s2_dry.tif`, stretch `/0.3*255` seperti `kcpipe/export.py`; crop campuran sawah/hutan/sungai di luar pusat kota; lebar 1200 px; WebP q ≤ 70. Kontur DEM di grid crop yang sama via `matplotlib.contour`, path ke `d` SVG dibulatkan 1 desimal.
- [ ] **Step 4:** `uv run pipeline/scripts/make_kontur.py --raw "C:/Uner/Lomba/Pertamina Paper Competition/prototype/pipeline/out/bjn/raw" --out web/public/kontur`.
- [ ] **Step 5:** Tes → PASS; lihat kedua gambar, pastikan terbaca sebagai lanskap.
- [ ] **Step 6:** Commit `feat(web): aset lanskap Sentinel-2 dan kontur DEM untuk bingkai`.

### Task 3: Token bingkai + sidebar

**Produces:** `--chrome`, `--chrome-line`, `--chrome-ink`; kelas `bg-chrome`, `text-chrome-ink`.

- [ ] **Step 1:** Tes gagal `lib/contrast.test.ts`: parse hex dari `app/globals.css`, kontras WCAG ≥ 4,5 untuk `chrome-ink`/`chrome`, `ink`/`chrome`, `ink-2`/`chrome`, `accent`/`accent-soft`.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** Token `#EEF3EE`, `rgb(29 92 60 / .10)`, `#1D5C3C` + `@theme inline`. `<aside>` → `bg-chrome`; nama produk `text-chrome-ink`; label grup sidebar `text-ink-3` → `text-ink-2` (hanya sidebar).
- [ ] **Step 4:** Tes PASS; `npm run lint && npm run build`.
- [ ] **Step 5:** Commit `feat(web): token bingkai hijau dan sidebar Kontur`.

### Task 4: Header bertekstur kontur

- [ ] **Step 1:** Aturan `checkPage`: `[data-qa-layer="header-texture"]` beririsan dengan `h1`/`header p` → `overlap`; terlihat saat `innerWidth < 1280` → `overlap`.
- [ ] **Step 2:** `PageHeader`: grid `xl:grid-cols-[minmax(0,72ch)_1fr]`; kolom 2 `hidden xl:block`, `aria-hidden`, `mask-image: url(/kontur/kontur-bjn.svg)` + gradien pudar ke kiri, `background-color` garis kontur. Signature tidak berubah.
- [ ] **Step 3:** Harness lokal (`next dev` port 3100, API produksi). Folder `screenshots/lokal/` di-gitignore.
- [ ] **Step 4:** Commit `feat(web): tekstur kontur di header halaman`.

### Task 5: Login dengan panel lanskap

- [ ] **Step 1:** Aturan `checkPage` `/login`: ≥ 1024 px panel `[data-qa-layer="login-landscape"]` terlihat dan kartu ≥ 360 px; < 1024 px panel tersembunyi.
- [ ] **Step 2:** `LoginPage`: grid `lg:grid-cols-[55fr_45fr]`; kiri `hidden lg:block` berisi `s2-bjn.webp` `object-cover` + lapisan kontur + keterangan `Sukowati–Bojonegoro · Sentinel-2 & Copernicus DEM · Demo` (kontras ≥ 4,5:1); kanan kartu lama, judul `text-chrome-ink`.
- [ ] **Step 3:** Harness lokal `/login` (375/1024/1366/1920) bersih; `demo-path` lokal PASS.
- [ ] **Step 4:** Commit `feat(web): panel lanskap Sentinel-2 dan kontur di halaman login`.

### Task 6: Perbaiki temuan QA

- [ ] **Step 1:** Tabel `prototype/docs/qa_keterbacaan.md` dari `report.json` + temuan visual (kolom: #, halaman, lebar, kriteria §6, temuan, perbaikan, status). Struktural → `tanya pemilik`.
- [ ] **Step 2:** Perbaiki per halaman, satu commit per halaman. Legenda dan atribusi peta tidak beririsan dan legenda tidak terpotong; grafik sensitivitas `/economics` diberi legenda dua seri; ruang kosong besar dihilangkan tanpa menambah konten. Cek `git log -3 origin/main -- <file>` dulu.
- [ ] **Step 3:** Harness lokal `QA_STRICT=1` sampai PASS.
- [ ] **Step 4:** `npm test && npm run lint && npm run build`.

### Task 7: Dokumen, push, verifikasi produksi

- [ ] **Step 1:** Design Brief §1 ("Peta kerja seorang insinyur, dengan bingkai lanskap"; hijau hanya di bingkai; larangan lain tetap), §5 token `--chrome*`, §10 dua butir baru (tanpa saling menimpa; tanpa terpotong). `DECISIONS.md` satu baris 2026-12-01.
- [ ] **Step 2:** Commit, `git pull --rebase origin main`, `git push origin HEAD:main`.
- [ ] **Step 3:** Tunggu deploy: `curl` `/kontur/meta.json` tiap 30 dtk maks. 10 menit → 200. Bila 404 tetap, laporkan perlu deploy manual.
- [ ] **Step 4:** Produksi: harness `QA_TAG=sesudah QA_STRICT=1` PASS; `demo-path` PASS; Lighthouse aksesibilitas `/siting`, `/ledger/T-02-A`, `/economics` ≥ 90 (Edge via `CHROME_PATH`, cookie sesi tamu), skor dicatat.
- [ ] **Step 5:** Commit + push `docs(qa): screenshot sesudah dan skor Lighthouse`.
