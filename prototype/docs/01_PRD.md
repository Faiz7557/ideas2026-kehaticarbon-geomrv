# 01 — Product Requirement Document (PRD)

**Produk:** KehatiCarbon GeoMRV — Dashboard GeoAI Pengeboran Rendah Karbon
**Versi dokumen:** 1.0 (1 Desember 2026) · **Pemilik:** Tim ESGENZ, Universitas Airlangga
**Dasar:** full paper IDEAS 2026 draf 4 (`paper/script/content.py`), `KNOWLEDGE_BASE_RISET.md`, blueprint caliber (`00_BLUEPRINT_CALIBER.md`)
**Mode eksekusi:** agent-driven. Opus 5.5 High = orkestrator, Sonnet 5.5 Medium = eksekutor, Haiku 5.5 High = tugas ringan (lihat `../AGENTS.md`).

---

## 1. Ringkasan satu kalimat

**"Dekarbonisasi pengeboran dimulai sebelum *spud*: pilih lokasi *well pad* yang paling murah setelah karbon, biodiversitas, dan perizinan dihitung dalam Rupiah."**

Paper membuktikan bahwa pada sumur di lahan bervegetasi, karbon yang hilang saat lahan dibuka (±1.261 tCO₂) hampir enam kali emisi solar rig (±214 tCO₂), dan siting teroptimasi memangkas utang karbon ±48% (Tabel III). Dashboard ini membuat klaim itu **bisa dicoba**: juri atau perencana memilih target sumur, sistem menampilkan tiga alternatif lokasi beserta jalan aksesnya, menghitung selisih hektare, ton CO₂, dan Rupiah terhadap lokasi konvensional, lalu keputusan itu tercatat di buku karbon sumur.

## 2. Latar dan alasan sekarang

- **Masalah operasi:** hingga Juni 2026 baru 215 dari 832 sumur eksploitasi rencana 2026 yang dibor. Sebanyak 617 tertahan kendala nonteknis, terutama status lahan (kawasan hutan, LSD). Lokasi yang belum siap muncul sebagai *waiting on location* dan *standby* rig.
- **Masalah dekarbonisasi:** program saat ini berfokus pada rig (elektrifikasi, *gas blending*). Karbon lahan tidak dihitung per sumur.
- **Masalah data:** pemilihan lokasi, pemantauan jejak lahan, akuntansi emisi, dan pembuktian restorasi ditangani fungsi berbeda dengan data terpisah.
- **Kenapa sekarang:**
  1. Presentasi final IDEAS 2026 pada **9 Desember 2026** membutuhkan bukti TRL yang bisa didemokan.
  2. Prototype lama (`kehaticarbonindonesia.lovable.app`) hanya dasbor lapisan peta (TRL 3–4).
  3. Paper menjanjikan pilot dan replikasi (Tabel VI), sehingga prototype harus bisa tumbuh menjadi produk.

## 3. Tujuan, non-tujuan, anti-tujuan

### 3.1 Tujuan

| # | Tujuan | Ukuran berhasil |
|---|---|---|
| G1 | Juri bisa menjalankan Smart Siting sendiri dan melihat hasilnya berubah | Satu run siting selesai ≤ 3 detik (p95). Mengubah harga karbon atau radius jangkauan menghasilkan peringkat yang berubah secara terlihat |
| G2 | Setiap angka dapat ditelusuri ke sumber atau rumus | 100% KPI punya tag asal (Fakta/Estimasi/Asumsi/Demo) dan panel "Lihat perhitungan" |
| G3 | Engine mereproduksi angka paper | Ledger mereproduksi Tabel III. Ekonomi mereproduksi Tabel V (NPV dasar Rp17,3 M; titik impas ±33 sumur) dengan toleransi pembulatan paper |
| G4 | Lima modul paper hidup di satu alur | Baseline → Siting → Ledger → Footprint Watch → Restoration MRV terhubung lewat data, bukan halaman lepas |
| G5 | Bisa tumbuh menjadi produk | Arsitektur B (PostGIS + FastAPI + Next.js) di hosting gratis (Vercel, Render Free, Supabase Free). Peran dan audit log nyata. Data tersimpan persisten |
| G6 | Demo stabil di hari H | Jalur demo 5 menit (App Flow §6) lolos tiga kali berturut-turut di produksi pada 8 Des |

### 3.2 Non-tujuan (versi demo, Desember 2026)

- Koordinat sumur, poligon PPKH, dan poligon LSD **resmi**. Datanya tidak publik, sehingga dipakai versi Demo yang diberi label.
- Model AGB yang dikalibrasi plot lapangan di wilayah kerja. Itu kegiatan Fase 1 pilot (60 plot). Versi demo memakai model v0 dan cadangan kelas FRL (TRD §5).
- Penerbitan kredit karbon atau integrasi registri SRUK/IDXCarbon.
- Aplikasi mobile native, SSO korporat, dan integrasi sistem internal PHE.

### 3.3 Anti-tujuan (gagal walau "jalan")

- Dashboard yang menampilkan angka tanpa sumber, atau angka yang tidak cocok dengan paper.
- Klaim kredit karbon dari restorasi **wajib**, atau angka kredit yang memakai nilai tengah, bukan batas bawah.
- Peta lokasi demo yang bisa disangka lokasi sumur PHE yang sebenarnya.
- Demo yang bergantung pada satu layanan yang bisa mati tanpa cadangan.
- Halaman yang lebih banyak daripada yang bisa dijelaskan dalam 5 menit. Pelajaran caliber: satu hero.

## 4. Pengguna dan keputusan

| Peran (demo) | Nama demo | Keputusan utama | Halaman utama |
|---|---|---|---|
| **Perencana Sumur** (*drilling engineer*) | Raka Pratama | Memilih lokasi *pad* dan jalan akses untuk target bawah permukaan | Smart Siting, Ledger |
| **Lahan & Perizinan** | Sari Wulandari | Memastikan lokasi bisa dibebaskan (hutan, LSD, permukiman) | Smart Siting (tinjauan), Peta Karbon |
| **HSSE / Lingkungan** | Bayu Nugroho | Menindaklanjuti pembukaan lahan di luar izin; membuktikan restorasi | Footprint Watch, Restorasi |
| **Manajer Keberlanjutan** | Laras Anindita | Menyetujui lokasi akhir, membaca utang karbon dan kelayakan ekonomi | Ledger, Ekonomi, Tugas |
| **Verifikator** (read-only) | Dewi Kartika | Mengaudit bukti: gerbang validasi, sumber data, log aktivitas | Cek Data, Retrospektif |

Semua nama fiktif. Login demo memakai satu kata sandi, dengan pengalih peran seperti caliber. **Juri** adalah pembaca kelima: mereka harus bisa melihat input masuk dan output keluar dalam 5 menit.

## 5. Fitur dan prioritas

Prioritas: **P0** = wajib untuk demo 9 Des. **P1** = target demo, boleh dipotong sesuai urutan cut list. **P2** = fase produk.

### F1. Smart Siting — **HERO** (P0)

*Pertanyaan halaman: "Di mana sumur ini paling murah dibor, setelah karbon dan izin dihitung?"*

- Pengguna memilih AOI (Sukowati–Bojonegoro atau Cepu–Blora). Lalu ia menaruh **target bawah permukaan** di peta, atau memilih target demo yang tersedia.
- Parameter yang bisa diatur: radius jangkauan pengeboran berarah (default 1.500 m, rentang 0–3.000 m), luas *pad* (default 2,5 ha), lebar koridor jalan (default 10 m), harga bayangan karbon (default Rp80.000/tCO₂, rentang 40.000–208.600), dan tombol "hitung izin LSD/hutan".
- Keluaran:
  - **Lokasi konvensional**, yaitu kandidat sah terdekat dengan titik di atas target.
  - **Tiga alternatif terbaik.** Masing-masing punya poligon *pad*, garis jalan termurah (LCP), Δha hutan, Δha LSD, ΔtCO₂, ΔRp per komponen (PNBP, karbon, LSD, biodiversitas, konstruksi), dan jarak ke target.
- Headline otomatis. Contoh: *"Lokasi A memangkas 707 tCO₂ (−48% utang karbon sumur) dan Rp154 juta dibanding lokasi konvensional, tanpa menyentuh LSD."* Label opsi: K = konvensional, A = termurah, lalu B, C.
- **Kendala keras:** permukiman + buffer, badan air, dan sel di luar radius. Kandidat yang melanggar tidak pernah muncul, dan alasan penolakannya terhitung ("312 kandidat gugur: 280 permukiman, 32 air").
- **Ajukan lokasi:** memulai alur persetujuan (App Flow §4.1). Setelah disetujui Manajer, sumur masuk Ledger dengan status *planned*.
- **Ringkasan AI** (P1): 3–4 kalimat yang membandingkan alternatif, ditulis dari fakta engine. Ada fallback template.
- **Ekspor paket bukti** (P1): GeoJSON *pad* + jalan, dan CSV metrik per alternatif.

### F2. Peta Karbon / Baseline (P0)

*"Berapa karbon di lanskap ini, dan seberapa yakin kita?"*

- Lapisan yang bisa ditampilkan:
  - Stok karbon (tC/ha) dan CO₂ (tCO₂/ha) yang dipakai engine.
  - AGB model v0 beserta **P5 dan P95**.
  - Tutupan lahan (WorldCover), RGB Sentinel-2, lereng, dan indeks biodiversitas.
  - Kawasan hutan, LSD (Demo), permukiman, dan jalan.
- **Kartu gerbang validasi:** R², cakupan selang 90%, RMSE, dan bias. Kartu juga menyatakan **sumber karbon yang aktif**. Di R1 sumbernya selalu nilai kelas FRL, dan model v0 hanya pembanding karena gerbangnya diuji terhadap ESA CCI, bukan plot lapangan (TRD §5.5).
- **Klik piksel** menampilkan kelas tutupan, tC/ha, selang, sumber, dan tag.

### F3. Well Carbon Ledger (P0)

*"Berapa utang karbon tiap sumur, dan kapan lunas?"*

- Daftar sumur (planned / drilling / completed / restored) dengan D_w (Persamaan 4) yang dipecah menjadi karbon lahan dan solar rig.
- Detail sumur:
  - Komponen utang.
  - Input solar (V L/hari, t hari, EF).
  - Pilihan restorasi: rasio 1:1 atau 3:1, regenerasi alami 5,5 atau penanaman 18,4 tCO₂/ha/th, serta kurva berbasis umur (P1).
  - Waktu pengembalian karbon T dan grafik kumulatif utang vs serapan.
- **Uji penerimaan:** sumur ilustratif paper menghasilkan ±1.261 / ±214 / ±1.476 tCO₂ dan payback ±67 / ±20 / ±6,7 tahun. Versi siting menghasilkan ±554 / ±768 dan ±40 / ±12 / ±4,0 tahun.

### F4. Simulasi Ekonomi (P0)

*"Apakah platform ini layak secara ekonomi?"*

- Slider semua parameter Tabel IV:
  - Luas hutan dihindari, tarif PNBP, sisa umur izin, dan biaya rehabilitasi.
  - Emisi dihindari, harga karbon, dan sumur per tahun.
  - CAPEX dan OPEX.
  - Diskonto 10% dan horizon 5 tahun.
- Preset: Pilot hutan (10 sumur), PHE rendah (40), PHE dasar (80), PHE tinggi (160).
- Keluaran: nilai kas per sumur, NPV kas, NPV kas + karbon, payback, titik impas jumlah sumur, dan **tornado sensitivitas**.
- **Memo AI untuk manajemen** (P1): satu halaman yang hanya memakai angka dari engine.

### F5. Footprint Watch (P1)

*"Apakah pembukaan lahan tetap di dalam izin?"*

- Poligon izin (PPKH/KKPR, Demo) di sekitar *pad* dibandingkan dengan **deteksi perubahan Sentinel-1** dari pipeline (rasio log *backscatter* VV dua periode).
- Alert di luar batas izin menjadi **insiden HSSE**: luas, tanggal deteksi, tenggat triase (sisa hari), dan eksposur PNBP 10× tarif (Permenhut 14/2025 Psl. 23, diberi label Estimasi).
- Tombol **"Simulasikan pelanggaran"** (peran HSSE/admin, ditandai Demo) supaya jalur insiden bisa didemokan tanpa menunggu satelit.
- Ingest alert terjadwal mingguan (P2: integrasi alert terintegrasi GFW/RADD).

### F6. Restoration MRV & Kesiapan Offset (P1)

*"Apakah restorasi berhasil, dan berapa yang boleh diklaim?"*

- Situs restorasi dengan **rekening wajib** (rehabilitasi DAS, kompensasi, pemulihan pascaoperasi) dan **rekening sukarela**. Taman/program Kehati menjadi bank restorasi.
- Event monitoring (drone/plot): kerapatan batang/ha dan persentase tumbuh. Penilaian lolos/gagal memakai indikator KLHK 2021: 625–1.100 batang/ha dan tumbuh ≥75%.
- Estimasi karbon per situs (P5/P50/P95). **Hanya rekening sukarela yang lolos indikator** yang dihitung sebagai "siap offset", dan nilainya **P5**.
- Unggah bukti foto/CSV monitoring (P1). Situs **rekening wajib** yang lolos menurunkan utang karbon sumur terkait di Ledger (P50). Rekening sukarela tidak, karena serapannya masuk "siap offset" (P5), sehingga tidak ada hitung ganda.

### F7. Bisakah Dipercaya? (P0: Cek Data; P1: Retrospektif)

- **Cek Data** (P0):
  - Gerbang validasi model.
  - Register asumsi (tabel `ref.parameter`: nilai, rentang, sumber, label).
  - Register sumber data (lisensi, tanggal akuisisi).
  - Tabel kelas karbon FRL dengan ketidakpastian U%.
  - **Kartu jebakan data**: kajian Kehati menghilangkan suku H^1,684 dan memakai D = 20 cm, sehingga karbon terlalu rendah 29–41× (Tabel II).
- **Retrospektif Fase 0** (P1): rekonstruksi ilustratif sumur eksplorasi 3,5 ha di lahan sawah Bojonegoro. Lokasi aktual-ilustratif dibandingkan lokasi teroptimasi, ditampilkan sebagai Δha, ΔtCO₂, ΔRp, dan ΔLSD. Label: *"Rekonstruksi ilustratif; koordinat sumur asli tidak publik."*

### F8. Tugas & Aktivitas (P1)

- Papan tugas lintas peran: tinjau lokasi, triase alert, verifikasi restorasi. Tombol selalu menamai langkah berikutnya ("Setujui", "Teruskan ke HSSE", "Tandai positif palsu").
- Log aktivitas untuk setiap perubahan status (audit trail untuk verifikator).

### F9. Lintas fitur

| Fitur | Prioritas |
|---|---|
| Login demo + ganti peran; otorisasi per peran di API | P0 |
| Toggle bahasa ID (utama) / EN | P1 |
| Tur terpandu per peran | P2 |
| Responsif 375 px (lihat dan setujui; siting penuh di desktop) | P1 |
| PWA | P2 |

## 6. Ukuran keberhasilan

### 6.1 Demo (9 Des 2026)

- Jalur demo 5 menit lolos 3× berturut-turut di produksi.
- Semua uji reproduksi paper hijau (Tabel III, Tabel V, titik impas).
- Tidak ada angka di UI tanpa tag asal.
- Lighthouse Accessibility ≥ 90 di halaman Siting.

### 6.2 Produk (Fase 1 pilot, 2027; dari KPI paper §4.2)

| KPI | Target |
|---|---|
| Waktu penapisan kandidat lokasi vs tahun dasar | turun ≥50% |
| Lokasi terpilih yang tidak tertahan status lahan | ≥90% |
| Hari *waiting on location* dihindari | diukur dari laporan harian pengeboran |
| Waktu deteksi pembukaan di luar batas | ≤12 hari (dua revisit Sentinel-1) |
| Model AGB lolos gerbang | R² ≥ 0,6 dan ≥90% plot uji di dalam selang 90% |

## 7. Rilis dan cakupan

| Rilis | Waktu | Isi |
|---|---|---|
| **R0 Skeleton** | 2 Des | Web (Vercel) → API (Render) → DB (Supabase) live di produksi, login demo, 1 lapisan raster PMTiles |
| **R1 Demo** | 8 Des (freeze 18.00 WIB) | Semua P0 + P1 yang lolos cut list |
| **R2 Pilot-ready** | Fase 1 (Apr–Des 2027) | Data izin/LSD resmi, model terkalibrasi 60 plot, ingest alert terjadwal, PWA, SSO, deploy di lingkungan TI PHE |
| **R3 Integrasi** | 2028 | Hubungan ke perencanaan pengeboran, multi-wilayah, MVT tiles, laporan PROPER |

## 8. Asumsi dan batasan

- Data izin, LSD, dan koordinat sumur di demo adalah **Demo**: dibangkitkan dari aturan yang terdokumentasi (TRD §5.4), diarsir di peta, dan diberi label.
- Nilai kelas karbon memakai FRL KLHK 2022 Tabel 7 (F-12 s.d. F-21 di `KNOWLEDGE_BASE_RISET.md`). Karbon tanah tidak dihitung, sehingga angkanya **estimasi bawah**.
- Harga lahan pengganti LSD dan biaya konstruksi per hektare adalah **Asumsi** (belum ada sumber terverifikasi). Keduanya diekspos sebagai slider dan dicatat di register asumsi.
- Hosting **gratis tanpa kartu kredit dan tanpa Railway**: akun Vercel, Render, dan Supabase (semuanya login GitHub), Earthdata (opsional, GEDI), serta kunci OpenAI. Semuanya disiapkan pengguna (Implementation Plan §0). Konsekuensi paket gratis (API tidur 15 menit, CPU 0,1) ditangani di TRD §1.

## 9. Klaim yang boleh dan dilarang di UI/demo

- **Boleh:**
  - "Karbon lahan pada contoh ini hampir 6× emisi solar rig."
  - "Pada dataset demo ini, lokasi A memangkas X tCO₂."
  - "Kredit dihitung dari batas bawah."
- **Dilarang:**
  - Lokasi demo disebut lokasi PHE asli.
  - "Model akurat X%" sebelum gerbang lolos.
  - Kredit dari rekening wajib.
  - Rupiah absolut tanpa "ilustratif" atau "pada asumsi ini".
  - Menyebut "Taman Kehati Sukowati". Yang benar: "program Kehati Sukowati" (KB K-19).

## 10. Pertanyaan terbuka (dijawab sebelum R2, tidak memblokir R1)

1. Akses data resmi poligon PPKH/KKPR dan LSD (SKK Migas, ATR/BPN). Paper Fase 0.
2. Rincian 617 sumur tertahan per jenis izin (KB G8).
3. Standar biaya resmi rehabilitasi DAS per ha dan harga lahan pengganti LSD.
4. Lingkungan hosting produksi di dalam TI PHE (kebijakan data lokasi sumur rahasia).
