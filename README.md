# KehatiCarbon GeoMRV — Ringkasan Project

**Tim ESGENZ, Universitas Airlangga** · Paper Competition **IDEAS 2026** (Pertamina Hulu Energi × IATMI-SM UPN "Veteran" Yogyakarta)
Tema: *"One Alliance, Endless IDEAS"*. Subtema: transformasi operasi pengeboran berkelanjutan melalui teknologi cerdas (efisiensi, dekarbonisasi, HSSE).

| Anggota | Program studi |
|---|---|
| Tomy Alvindo Danu Argo (ketua) | Keselamatan dan Kesehatan Kerja |
| Faiz Iqbal I'tishom | Teknologi Sains Data |
| M. Devian Rhefanza Rafi Zackary | Teknologi Sains Data |

Status per **1 Desember 2026**:
- Full paper draf 5 selesai (10 halaman).
- Dokumen perencanaan prototype dashboard selesai. Kode prototype belum ditulis.

| Tenggat | Kegiatan |
|---|---|
| 1 Des 2026, 23.59 WIB | Pengumpulan full paper + slide |
| 9 Des 2026 | Final: presentasi 10 menit + QnA 10 menit |

---

## 1. Ide dalam satu paragraf

**Dekarbonisasi pengeboran biasanya dimulai di rig. Kami memulainya satu langkah lebih awal, yaitu saat memilih lokasi *well pad*.**

KehatiCarbon GeoMRV adalah platform *Geospatial Artificial Intelligence* (GeoAI) dan *Digital Monitoring, Reporting, and Verification* (MRV) untuk seluruh siklus hidup sumur. Platform ini memetakan stok karbon dan biodiversitas lanskap, lalu memilih lokasi *pad* dan jalan akses dengan biaya terendah. Biaya itu dihitung dalam Rupiah dan sudah mencakup karbon, biodiversitas, dan perizinan (PNBP kawasan hutan, lahan sawah dilindungi/LSD). Setelah itu platform:
- mencatat utang karbon tiap sumur;
- memantau pembukaan lahan terhadap batas izin;
- membuktikan keberhasilan restorasi.

Taman/program Kehati berperan sebagai **situs kalibrasi model** sekaligus **bank restorasi**.

## 2. Full paper

**Judul (12 kata):** *KehatiCarbon GeoMRV: GeoAI Pengeboran Rendah Karbon dari Pemilihan Lokasi hingga Restorasi Lahan*

**Lima modul:**
1. **GeoAI Carbon-Biodiversity Baseline.** Fusi Sentinel-1/2, GEDI, dan ESA CCI, dengan selang prediksi dan **gerbang validasi** (R² ≥ 0,6; cakupan selang 90% ≥ 90%).
2. **Smart Siting.** Permukaan biaya dalam Rupiah, ditambah *least-cost path* untuk jalan akses.
3. **Footprint Watch.** Deteksi pembukaan lahan di luar batas izin dari Sentinel-1, dengan target ≤ 12 hari.
4. **Well Carbon Ledger.** Utang karbon sumur (karbon lahan + solar rig) dan waktu lunas karbonnya.
5. **Restoration MRV.** Memisahkan rekening restorasi wajib dari rekening sukarela. Kredit dihitung dari batas bawah selang.

**Temuan utama:**

| Temuan | Angka |
|---|---|
| Sumur eksploitasi 2026 yang tertahan kendala nonteknis (terutama status lahan) | 617 dari 832 |
| Reanalisis kajian Taman Kehati Jombang–Blitar (1.158 pohon): valuasi manual terlalu rendah | sedikitnya 29× |
| Sumur ilustratif 4 ha: karbon lahan vs solar rig | ±1.261 vs ±214 tCO₂ (hampir 6×) |
| Smart Siting memangkas utang karbon sumur | ±48% |
| NPV 5 tahun (PNBP + rehabilitasi saja), skala 80 sumur/tahun | ±Rp17,3 miliar |
| Titik impas | ±33 sumur/tahun |
| Biaya platform per sumur | setara ±4 jam tarif harian rig |
| TRL | 3–4 sekarang, target TRL 6 lewat pilot Lapangan Sukowati, Bojonegoro |

**Riwayat:**
- Draf 1–3: perbaikan dari simulasi review juri (`REVIEW_JURI_DRAFT1.md`).
- Draf 4: audit dan reanalisis kajian Kehati (Tabel II).
- Draf 5: perbaikan dari stress-test "court" 12 juri (`.court/`, vonis 7–5). Perbaikannya: judul dipangkas ke 12 kata, baris pilot Tabel V dilabeli ulang, dan siting dipindah ke tegalan.

**Catatan terbuka:**
- Catatan di bawah Tabel V menyebut skenario tinggi "menggeser seluruh parameter ke batas rentang". Padahal angka baris "PHE, tinggi" hanya cocok bila tarif PNBP tetap Rp6,6 juta/ha/th (dengan Rp26,4 juta, NPV-nya Rp487 miliar). Catatannya perlu diselaraskan.
- Slide 5 halaman (.pptx) dan logo tim belum ada di repo.

## 3. Prototype dashboard (perencanaan selesai, kode belum dibuat)

Dokumen lengkap ada di [`prototype/`](prototype/README.md). Prototype ini dibangun untuk demo final 9 Des, lalu dilanjutkan menjadi produk (R2).

- **Fitur utama (hero):** *Smart Siting*.
  1. Pengguna memilih target sumur.
  2. Sistem menampilkan lokasi konvensional (K) dan tiga alternatif (A termurah, B, C), lengkap dengan jalan aksesnya.
  3. Setiap alternatif dibandingkan dalam Δha hutan/LSD, ΔtCO₂, dan ΔRp.
  4. Lokasi diajukan, disetujui lintas fungsi (Lahan → HSSE → Manajer), lalu masuk Buku Karbon Sumur.
- **Halaman pendukung:** Peta Karbon, Ledger, Simulasi Ekonomi (mereproduksi Tabel V paper), Footprint Watch, Restorasi MRV, Retrospektif Fase 0, Cek Data, dan Tugas.
- **Data:** data publik asli (Sentinel-1/2, ESA WorldCover, Copernicus DEM, ESA CCI Biomass, OSM, peta kawasan hutan KLHK) untuk dua area uji, Sukowati–Bojonegoro dan Cepu–Blora. Data LSD, izin, dan koordinat sumur tidak publik, jadi dibuat sendiri dan diberi label **Demo**.
- **Arsitektur:**
  - FastAPI + PostGIS + Next.js 16, di hosting **gratis tanpa kartu kredit** (Vercel Hobby, Render Free, Supabase Free).
  - Tampilan peta memakai PMTiles statis.
  - Siting dihitung di browser (Web Worker TypeScript). API memvalidasi dan menyimpan hasilnya.
  - AI (OpenAI) hanya menulis kalimat. Semua angka dari mesin hitung.
- **Eksekusi agent-driven:** Opus 5.5 (high) sebagai orkestrator, Sonnet 5.5 (medium) sebagai eksekutor dan pemeriksa, Haiku 5.5 (high) untuk tugas ringan. Rencana dibagi ke milestone M0–M5 dengan gerbang G0–G5 (2–8 Des).
- **Pelajaran dari dashboard tim di lomba CALIBER 2026** (folder lokal, tidak di-push): satu fitur utama saja, setiap angka diberi label asal, dan halaman "Bisakah dipercaya?". Lihat [`prototype/docs/00_BLUEPRINT_CALIBER.md`](prototype/docs/00_BLUEPRINT_CALIBER.md).

| Dokumen | Isi |
|---|---|
| [PRD](prototype/docs/01_PRD.md) | Tujuan, pengguna, fitur P0–P2, metrik, rilis |
| [TRD](prototype/docs/02_TRD.md) | Arsitektur, data & pipeline, rumus engine, API, keamanan |
| [App Flow](prototype/docs/03_APP_FLOW.md) | Alur per peran, mesin status, naskah demo 5 menit |
| [Design Brief](prototype/docs/04_DESIGN_BRIEF.md) | Bahasa status, tag asal angka, token visual, kartografi |
| [Backend Schema](prototype/docs/05_BACKEND_SCHEMA.md) | DDL PostGIS, seed, reset demo |
| [Implementation Plan](prototype/docs/06_IMPLEMENTATION_PLAN.md) | Tugas TDD per milestone, agen per tugas, cut list |
| [AGENTS.md](prototype/AGENTS.md) | Model operasi agen |

Untuk mulai membangun: buka Claude Code di `prototype/`, pilih Opus 5.5 dengan effort high, lalu jalankan `docs/06_IMPLEMENTATION_PLAN.md` mulai dari M0.

## 4. Peta repositori

| Path | Isi |
|---|---|
| `PAPERCOMPETITION26_FullPaper_ESGENZ_Universitas Airlangga.pdf/.docx` | Full paper siap kirim (hasil build, **jangan diedit manual**) |
| `paper/` | Sumber paper: `script/content.py` (teks), `references.py` (APA 7), `figures.py`, `build.py`, `kajian_reanalysis.py`, serta `archive/draft2–4`. Panduan di [`paper/README.md`](paper/README.md) |
| `KNOWLEDGE_BASE.md` | Aturan lomba, rubrik penilaian, format, analisis celah |
| `KNOWLEDGE_BASE_RISET.md` | Registri fakta riset berlabel [V]/[S]/[D]/[A], input model ekonomi, dan rujukan |
| `ARAH_PENGEMBANGAN_IDE.md` | Peta arah ide: enam sumbu, empat opsi, dan alasan memilih "D-ramping" |
| `REVIEW_JURI_DRAFT1.md` | Simulasi review juri draf 1 dan status perbaikannya |
| `reports/`, `research_notes/` | Laporan keekonomian dan catatan riset mentah (lahan/PNBP, karbon, rig/NPT, pasar karbon, siting) |
| `.court/` | Transkrip stress-test "court" 12 juri untuk draf 4 |
| `prototype/` | Dokumen perencanaan dashboard (bagian 3) |
| `paper_build/` | Usang, diganti `paper/` |

**Build ulang paper:**

```
cd paper/script
pip install -r requirements.txt
python build.py
```

Build mengecek jumlah halaman (maks. 10), em dash, rujukan tabel/gambar, dan urutan pustaka.

## 5. Prinsip yang dipegang di seluruh project

- **Klaim konservatif.** Kredit karbon hanya *upside*. Kasus dasar ekonomi memakai PNBP + rehabilitasi saja. Restorasi wajib tidak pernah diklaim sebagai kredit sukarela.
- **Angka harus bersumber.** Angka mengikuti label di `KNOWLEDGE_BASE_RISET.md`. Studi kasus ditandai "ilustratif", dan data demo ditandai "Demo".
- **Validasi dulu, klaim kemudian.** Gerbang validasi wajib dilewati sebelum peta dipakai untuk keputusan. Reanalisis kajian Kehati menunjukkan mengapa.
