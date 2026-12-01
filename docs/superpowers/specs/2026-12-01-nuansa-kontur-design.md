# Nuansa "Kontur" + QA Keterbacaan Prototype KehatiCarbon GeoMRV

> Tanggal: 1 Des 2026. Pemilik: Faiz (front end). Status: draf, menunggu persetujuan.
> Lingkup: `prototype/web` (produksi `https://kehaticarbon-geomrv.vercel.app`), `prototype/docs/04_DESIGN_BRIEF.md`.
> Tenggat terkait: freeze prototype 8 Des 18.00 WIB, final 9 Des.

## 1. Intent

Pemilik ingin dashboard **terasa lebih hijau / lingkungan**, tetapi **hanya sebagai nuansa visual, bukan klaim produk**. Design Brief §1 saat ini melarang estetika hijau ("Peta kerja seorang insinyur, bukan brosur hijau"); pemilik memutuskan nuansa hijau tetap ditambahkan, lewat arah **A "Kontur"**: hijau hanya di bingkai aplikasi, bahasa visualnya garis kontur topografi dan citra satelit milik sendiri, sehingga tetap terbaca sebagai alat kerja teknik.

Sekaligus, pemilik minta **keterbacaan, hierarki visual, dan tidak ada elemen yang tumpang tindih, overlap, atau terpotong**. Ini menyatu dengan Task 5.2 rencana implementasi (checklist Design Brief §10), dengan satu perbedaan: temuan **diperbaiki**, tidak hanya dilaporkan.

Hasil di-commit dan di-push langsung ke `main`.

## 2. Tujuan, non-tujuan, anti-tujuan

**Tujuan**
- Nuansa hijau terasa di bingkai: sidebar, halaman login, dan header halaman.
- Semua halaman lolos checklist §10 + kriteria pemilik (§6) di 375, 1366, dan 1920 px.
- Design Brief diperbarui supaya keputusan ini tidak dibalik agen atau anggota lain.

**Non-tujuan**
- Mengubah warna data, peta, status, opsi siting, atau grafik. Semua palet §3 dan §5.2 Design Brief tetap.
- Mengubah warna aksen `--accent` (teal). Arah B ditolak karena bentrok dengan `--ok`.
- Mengubah alur, fitur, API, atau teks konten (kecuali perbaikan keterbacaan yang perlu, misalnya legenda yang hilang).

**Anti-tujuan** (gagal walau "jalan")
- Ada daun, ikon bumi/daur ulang, foto hutan stok, gradien hijau besar, atau kata yang menyiratkan klaim lingkungan baru.
- Pola kontur berada di belakang teks atau menurunkan kontras teks di bawah 4,5:1.
- Perubahan bingkai menggeser tata letak sehingga muncul overlap atau scroll horizontal baru.
- E2E `demo-path` gagal setelah perubahan.

## 3. Batasan

- Rhefanza aktif push ke `prototype/web` pada hari yang sama, dan sesi Claude lain mengubah `paper/`. Perubahan harus kecil per commit, `git pull --rebase` sebelum tiap push, dan hanya file yang kita ubah yang di-commit (perubahan `paper/` yang belum di-commit bukan milik kita).
- Next 16 (`cacheComponents` aktif), Tailwind 4 dengan token di `web/app/globals.css`.
- Atribusi data wajib tampil bila citra/DEM dipakai (© Copernicus Sentinel, Copernicus DEM).
- Kontras teks ≥ 4,5:1; elemen grafik ≥ 3:1 (Design Brief §5). Target sentuh ≥ 44 px di HP.
- Render Free tidur; uji produksi harus menunggu cold start (login sudah membangunkan API).

## 4. Pendekatan yang dipertimbangkan

| Arah | Inti | Trade-off | Status |
|---|---|---|---|
| **A. Kontur** | Hijau di bingkai: sidebar hijau sangat muda, panel lanskap di login (citra Sentinel-2 + kontur dari DEM sendiri), tekstur kontur tipis di header | Nuansa lingkungan terasa, tetap "peta kerja insinyur"; tidak menyentuh data; perubahan terlokalisasi di 3 komponen | **Dipilih** |
| B. Aksen hijau | `--accent` teal → hijau hutan | Paling terasa, tetapi "opsi terpilih" bentrok dengan status Aman `--ok`; perubahan menyebar ke semua halaman | Ditolak |
| C. Tema hijau penuh | Gradien hijau, ikon daun, foto hutan | Risiko greenwashing di mata juri migas; merusak keterbacaan peta dan grafik | Ditolak |

## 5. Desain "Kontur"

### 5.1 Token baru (`globals.css` + Design Brief §5)
| Token | Nilai awal | Peran |
|---|---|---|
| `--chrome` | `#EEF3EE` | latar sidebar (menggantikan `bg-panel-2` di `<aside>`) |
| `--chrome-line` | `rgb(29 92 60 / .10)` | garis kontur di header dan login |
| `--chrome-ink` | `#1D5C3C` | judul merek di sidebar dan login (hijau tua = ujung ramp karbon §5.2) |

Nilai awal; builder menyetel agar seluruh teks sidebar (termasuk `--ink-3` label grup dan item aktif `bg-accent-soft`) tetap ≥ 4,5:1 di atas `--chrome`, dan item aktif tetap jelas beda dari latar. `--ink-3` di atas `#EEF3EE` hanya ±4,2:1, jadi **perbaikannya hanya di dalam sidebar** (label grup memakai `--ink-2`, atau `--chrome` dibuat sedikit lebih terang). Token tinta global tidak diubah.

### 5.2 Sidebar (`components/ui/shell.tsx`)
- `<aside>` memakai `--chrome`. Nama produk memakai `--chrome-ink`.
- Navigasi bawah HP (`md:hidden`) tetap `bg-panel` (tidak diubah).

### 5.3 Login (`app/login/page.tsx`)
- Layar ≥ 1024 px: dua kolom. Kiri: panel lanskap (±55% lebar) berisi potongan citra Sentinel-2 true color area uji Sukowati–Bojonegoro dengan garis kontur dari Copernicus DEM di atasnya, plus keterangan kecil "Sukowati–Bojonegoro · Sentinel-2 & Copernicus DEM · Demo". Kanan: kartu login yang sudah ada, tidak diubah isinya.
- < 1024 px: panel lanskap disembunyikan; tampilan seperti sekarang.
- Aset dibuat sekali dari data pipeline yang sudah ada (`pipeline/out/bjn/raw/s2_dry.tif`, `pipeline/out/bjn/raw/dem.tif`; `pipeline/out` di-gitignore, jadi hanya hasil statisnya yang di-commit ke `web/public/`). Skrip pembuatnya di-commit di `pipeline/scripts/` agar bisa diulang.
- Potongan citra: builder memilih bbox di dalam AOI `bjn` yang memuat campuran sawah/tegalan, hutan, dan sungai (bukan pusat kota), dengan urutan band dan stretch true color mengikuti kode `fetch` pipeline. Tidak perlu menandai lokasi sumur.

### 5.4 Header halaman (`components/ui/page-header.tsx`)
- Tekstur kontur SVG statis di sisi kanan header, memudar ke transparan ke arah teks, opasitas ≤ `--chrome-line`.
- **Tidak pernah berada di belakang teks** pada lebar mana pun. Aturannya struktural, bukan diukur: header menjadi grid dua kolom `minmax(0,72ch)` (teks) + `1fr` (tekstur), dan tekstur hanya hidup di kolom kedua. Tekstur hanya tampil di ≥ 1280 px; di bawahnya kolom kedua tidak dirender.
- Bentuk kontur diambil dari DEM yang sama (bukan pola generik), satu SVG dipakai ulang di semua halaman.

### 5.5 Gerak
Tidak ada gerak baru. Aturan Design Brief §8 tetap.

## 6. QA keterbacaan (Task 5.2, diperluas)

**Halaman:** `/login`, `/siting` (sebelum dan sesudah Jalankan), `/siting/runs/[id]`, `/baseline`, `/ledger`, `/ledger/[wellId]`, `/economics`, `/watch` (sebelum dan sesudah simulasi), `/restoration`, `/trust`, `/retro`, `/tasks`. Bahasa ID; EN dicek di `/siting` dan `/economics` saja (teks EN lebih panjang).

**Lebar:** 375, 1366, 1920 px.

**Kriteria lulus** (checklist §10 + pemilik):
1. Tidak ada elemen yang saling menimpa, termasuk legenda/atribusi/kontrol peta dan tooltip.
2. Tidak ada teks atau komponen terpotong (ellipsis disengaja dengan `title` boleh).
3. Tidak ada scroll horizontal di 375 px.
4. Hierarki: tiap halaman dibuka pertanyaan → kalimat jawaban → maks. 4 KPI → detail; satu tombol utama per kartu.
5. Kontras teks ≥ 4,5:1; setiap grafik punya legenda atau label langsung untuk setiap seri warna.
6. Setiap angka utama punya tag asal; istilah teknis (LCP, AGB, QRF, R², P5) hanya di "Lihat perhitungan" dan `/trust`.
7. Target sentuh ≥ 44 px di 375 px.
8. Lighthouse Accessibility ≥ 90 di `/siting`, `/ledger/[id]`, `/economics`.

**Batas perbaikan:** boleh mengubah jarak, ukuran, urutan elemen yang sudah ada, posisi legenda/atribusi, menambah legenda grafik, dan memperbaiki pemotongan/overflow. **Tidak boleh** menyusun ulang halaman, menambah/menghapus KPI atau konten, atau mengubah alur. Bila sebuah halaman melanggar kriteria 4 secara struktural (misalnya > 4 KPI), catat di `qa_keterbacaan.md` dan tanyakan ke pemilik, jangan dirombak.

**Lingkungan:** screenshot "sebelum" diambil dari produksi saat ini (login tamu, `DEMO_OPEN` sudah aktif). Perbaikan diuji di `next dev` lokal yang memakai API produksi. Screenshot "sesudah", Lighthouse, dan E2E `demo-path` diambil dari produksi setelah Vercel deploy. Playwright memakai Edge terpasang (`channel: "msedge"`) karena browser bawaan Playwright belum terunduh.

**Temuan awal** (dari screenshot 1600 px, sebelum QA penuh):
- `/siting`: legenda peta terpotong ("Bank restorasi Kehati") dan tertimpa baris atribusi; ruang kosong besar di bawah panel kontrol kiri.
- `/economics`: grafik sensitivitas tanpa legenda batang oranye vs biru; ruang kosong besar di bawah grafik.

**Bukti:** screenshot sebelum/sesudah per halaman per lebar di `prototype/docs/screenshots/` dan tabel checklist (lulus/gagal + path bukti) di `prototype/docs/qa_keterbacaan.md`.

## 7. Hasil kerja
1. Token dan perubahan bingkai §5 (`globals.css`, `shell.tsx`, `page-header.tsx`, `login/page.tsx`, aset di `web/public/`, skrip di `pipeline/scripts/`).
2. Perbaikan semua temuan QA §6.
3. `04_DESIGN_BRIEF.md`: §1 diubah (hijau boleh di bingkai, tidak di data; larangan daun/foto stok/gradien besar tetap), §5 tambah token `--chrome*`, §10 tambah kriteria 1–2 di atas. Entri baru di `DECISIONS.md`.
4. E2E `demo-path` lulus terhadap produksi setelah deploy.

## 8. Keputusan saya (bisa dikoreksi)
- Lebar 1366 px ditambahkan karena laptop demo umum memakai lebar itu.
- Temuan QA diperbaiki langsung (rencana asli hanya melaporkan), sesuai permintaan pemilik.
- Bila perbaikan QA menyentuh file yang baru diubah Rhefanza, perbaikan dibuat sekecil mungkin dan di-rebase; bila bentrok logika, berhenti dan tanya.
- Panel lanskap memakai AOI `bjn` karena DEM-nya sudah ada lokal (`blr` belum punya `dem.tif`).
- Teks perubahan Design Brief §1/§5/§10 saya susun sendiri; pemilik meninjaunya lewat diff commit.
- Perbaikan kontras sidebar dibatasi di sidebar (§5.1); tekstur header memakai aturan grid (§5.4); batas perbaikan QA di §6.

## 9. Diserahkan ke builder
- Nilai akhir token `--chrome*` (dalam batas kontras §5.1).
- Interval kontur, cara membuat SVG/PNG (rasterio + matplotlib atau setara), ukuran dan kompresi aset (target total ≤ 300 KB).
- Cara memperbaiki tiap temuan QA, selama kriteria §6 dan non-tujuan §2 terpenuhi.
- Cara menjalankan Lighthouse (CLI atau Playwright) dan mengambil screenshot.
