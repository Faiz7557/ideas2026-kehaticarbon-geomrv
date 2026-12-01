# Peta Arah Pengembangan Ide — KehatiCarbon GeoMRV untuk IDEAS 2026

Disusun: 30 November 2026. Melengkapi `KNOWLEDGE_BASE.md`. Status: **draf untuk keputusan tim**.

---

## 1. Titik Berangkat

**Ide saat ini:** platform GeoAI yang memetakan karbon dan biodiversitas *di dalam* Taman Kehati, lalu menyusun Digital MRV dan kesiapan kredit karbon.

**Masalahnya untuk lomba ini:**
- Fokus ide ada pada kawasan konservasi, padahal subtema lomba adalah **operasi pengeboran**.
- Isinya sebagian besar sudah ada di deck AGC 2026 dan pendekatan CarbonCred AI. Risikonya, orisinalitas dinilai rendah.

**Prinsip pengembangan:** pertahankan kekuatan inti (GeoAI biomassa, integrasi karbon-biodiversitas, MRV yang jujur soal ketidakpastian). **Pindahkan objeknya** dari "taman" ke "**jejak karbon dan lahan dari aktivitas pengeboran**". Taman Kehati tetap ada, tetapi tidak lagi menjadi satu-satunya objek. Perannya berubah menjadi aset pendukung (lihat Bagian 3).

## 2. Fakta Jangkar yang Sudah Dicek (30 Nov 2026)

| Fakta | Implikasi | Sumber |
|---|---|---|
| Wilayah kerja PHE/Pertamina EP sudah punya program dan kawasan Kehati (mis. Taman Kehati Tambun, program Kehati PEP Limau). Biodiversitas juga dinilai dalam PROPER. | Taman Kehati memang aset nyata di ekosistem PHE, jadi relevan dan bukan dibuat-buat. | [PHE Kehati](https://phe.pertamina.com/id/kehati/pt-badak), [PEP Limau Kehati 2022](https://phe.pertamina.com/uploads/Kehati/Upload/File/f8c59145-1370-442b-baaa-70a0d2b17471PEPLimauProgramKehati2022.pdf), [Katadata PROPER PHE 2026](https://katadata.co.id/ekonomi-hijau/ekonomi-sirkular/69d752ad1cbfe/grup-pertamina-hulu-energi-indonesia-raih-enam-proper-hijau) |
| Emisi pembakaran diesel saat pengeboran darat dimodelkan sekitar **417–510 tCO₂e per sumur** (studi shale AS; belum termasuk metana fugitif). | Angka ilustrasi untuk "utang karbon sumur". **Wajib diberi catatan** bahwa ini konteks AS, bukan data Indonesia. | [GHGfrack, Stanford (ACS EST)](https://ngi.stanford.edu/sites/ngi/files/media/file/acs.est_.6b01940.pdf), [IPIECA drilling rigs](https://www.ipieca.org/resources/energy-efficiency-compendium/drilling-rigs-2023) |
| Pemegang PPKH (Persetujuan Penggunaan Kawasan Hutan), termasuk sektor migas, wajib membayar PNBP PKH tahunan dan melakukan **rehabilitasi DAS (penanaman)**. | Luas hutan yang terganggu langsung menjadi biaya. Rehabilitasi DAS butuh pemantauan keberhasilan tanam, yaitu MRV. | [PP 26/2020](https://peraturan.go.id/files/pp26-2020pjl.pdf), [Permenhut 14/2025 PNBP PKH](https://peraturan.go.id/files/permenhut-no-14-tahun-2025.pdf), [Listrik Indonesia](https://listrikindonesia.com/detail/17671/hati-hati-perusahaan-yang-nambang-di-tengah-hutan-wajib-patuhi-hal-ini) |
| Kredit karbon Pertamina di IDXCarbon sejauh ini berasal dari panas bumi dan biogas. Proyek **Nature-Based Solution (NBS) masih tahap pengembangan**. Pasar karbon nasional ditargetkan beroperasi penuh pertengahan 2026. | Ada celah nyata: Pertamina belum punya sistem MRV untuk NBS. Ide ini bisa mengisi celah tersebut. | [Kontan COP30](https://industri.kontan.co.id/news/transaksi-kredit-karbon-dari-pltp-pltbg-pertamina-capai-37000-ton-c02e-di-cop30), [Kontan bursa karbon Juni 2026](https://industri.kontan.co.id/news/bursa-karbon-beroperasi-penuh-juni-2026-pertamina-nre-siapkan-portofolio-proyek), [Pertamina IDXCarbon](https://pertamina.com/en/news-room/news-release/idx-carbon-officially-launched-pertamina-is-the-sole-seller-listed-on-the-indonesian-carbon-market) |

Belum ditemukan dan **masih perlu dicari**: luas tipikal well pad dan jalan akses di Indonesia, tarif PNBP PKH per hektar, biaya rehabilitasi DAS per hektar, tarif harian rig darat, dan harga karbon IDXCarbon terkini.

## 3. Enam Sumbu Pengembangan

Ide bisa digeser di enam sumbu berikut. Pilihan di setiap sumbu menentukan bentuk akhir paper.

### Sumbu 1 — Di fase mana platform menyentuh operasi pengeboran?

| Fase | Masalah nyata | Peran GeoAI | Kriteria yang terdongkrak |
|---|---|---|---|
| **Pra-pengeboran** (pemilihan lokasi well pad, jalan akses, jalur flowline; perizinan) | Pembukaan lahan bernilai karbon/biodiversitas tinggi; PPKH dan AMDAL memakan waktu; lokasi terlambat siap membuat jadwal rig mundur | Peta biaya karbon-biodiversitas → rekomendasi lokasi dan jalur dengan jejak terkecil | Relevansi, dampak operasi, penghematan biaya, HSSE |
| **Saat pengeboran** | Pembukaan lahan melebihi batas izin; tumpahan atau limbah lumpur; emisi diesel rig dan flaring | Deteksi perubahan dibandingkan poligon izin; buku emisi per sumur | HSSE, risiko operasi, dekarbonisasi |
| **Pasca-pengeboran** (pengurangan well pad, P&A, ASR, rehabilitasi DAS) | Keberhasilan revegetasi sulit dibuktikan; kewajiban rehabilitasi DAS; belum ada MRV NBS | MRV restorasi multitemporal + kesiapan kredit/offset | Lingkungan, keekonomian, replikasi |

### Sumbu 2 — Apa peran Taman Kehati?

| Peran | Penjelasan | Kelebihan | Kelemahan |
|---|---|---|---|
| (a) Objek utama (ide saat ini) | Petakan karbon di dalam taman | Data sudah ada | Tidak terhubung ke pengeboran; additionality lemah |
| (b) Penyerap / offset | Serapan karbon taman mengimbangi emisi sumur | Narasi dekarbonisasi jelas | Kawasan yang sudah dilindungi sulit diklaim sebagai serapan "tambahan" |
| (c) **Situs kalibrasi model** | Plot lapangan Kehati (Jombang, Blitar) menjadi data latih dan validasi. Model lalu diterapkan ke lanskap wilayah kerja | **Kebaruan teknis**; memakai data yang dimiliki secara jujur | Perlu bahasan pergeseran domain (beda tipe vegetasi) |
| (d) **Bank restorasi / kompensasi biodiversitas** | Lokasi penanaman pengayaan dan kompensasi atas lahan yang terganggu pengeboran | Additionality lebih kuat bila penanaman melebihi kewajiban | Perlu desain tata kelola |

**Rekomendasi:** gabungan **(c) + (d)**. Taman Kehati menjadi "laboratorium kalibrasi sekaligus bank restorasi", bukan objek tunggal.

### Sumbu 3 — Dari mana nilai ekonominya?

| Sumber nilai | Cara menghitung (rumus kasar) | Kekuatan bukti |
|---|---|---|
| Penghindaran luas hutan terganggu | Δha × (PNBP PKH/ha/tahun × umur izin + biaya rehabilitasi DAS/ha) | Tinggi (berbasis regulasi) |
| Penghindaran karbon hilang | Δha × stok karbon/ha × 3,67 × harga/pajak karbon | Sedang (bergantung asumsi harga) |
| Efisiensi survei lapangan | (hari survei manual − hari survei RS+drone) × biaya tim/hari | Sedang |
| Pengurangan tunda kesiapan lokasi | hari tunda yang dihindari × tarif harian rig (standby) | Tinggi bila ada data; **jangan berlebihan** |
| Offset/kredit dari restorasi sukarela | tCO₂e yang tervalidasi (batas bawah selang kepercayaan) × harga | Rendah–sedang (pasar dan metodologi belum pasti) |
| PROPER / reputasi ESG | Kualitatif | Sedang (non-moneter) |

**Rekomendasi:** taruh beban keekonomian di **tiga baris pertama** karena paling bisa dipertanggungjawabkan. Kredit karbon cukup menjadi *upside*, bukan tumpuan.

### Sumbu 4 — Seberapa jauh klaim kredit karbon?

| Tingkat | Klaim | Risiko di QnA |
|---|---|---|
| 1 | "MRV-ready": data siap diaudit | Rendah |
| 2 | Offset internal emisi residual pengeboran | Sedang |
| 3 | Menerbitkan dan menjual kredit di IDXCarbon | Tinggi (additionality, metodologi, validasi/verifikasi) |

**Rekomendasi:** klaim tingkat 1 dan 2. Tingkat 3 cukup disebut sebagai peta jalan. Rehabilitasi DAS yang **wajib** tidak boleh diklaim sebagai kredit sukarela karena tidak memenuhi additionality. Yang bisa diklaim hanya penanaman yang melebihi kewajiban.

### Sumbu 5 — Seberapa "cerdas" teknologinya?

| Level | Isi | Catatan |
|---|---|---|
| Dasar (deck lama) | Sentinel-2 + NDVI/SAVI/EVI + Random Forest/XGBoost + alometrik | Sudah ada; tidak cukup baru |
| **Pengembangan** | + **Sentinel-1 SAR**, yang tembus awan (penting untuk Indonesia); + **GEDI** (lidar satelit untuk tinggi tajuk/biomassa) sebagai prediktor; + drone untuk skala plot | Fusi multisensor = kedalaman teknis |
| **Pengembangan** | **Permukaan biaya karbon-biodiversitas + Least-Cost Path** untuk well pad dan jalan akses (MCDA) | Inti relevansi ke pengeboran |
| **Pengembangan** | **Deteksi perubahan dibandingkan poligon izin** + notifikasi | HSSE dan kepatuhan |
| **Pengembangan** | **Kuantifikasi ketidakpastian** (validasi silang spasial, selang prediksi); kredit dihitung dari batas bawah | "Konservatif sejak desain" = kredibel |

### Sumbu 6 — Siapa pengguna dan keputusan apa yang diambilnya?

| Pengguna | Keputusan |
|---|---|
| Perencana sumur / drilling engineer | Memilih lokasi well pad dan jalur akses |
| Tim HSSE / lingkungan | Memantau kepatuhan jejak lahan, menyusun laporan PROPER |
| Tim lahan & perizinan | Menyiapkan dokumen PPKH/AMDAL lebih cepat |
| Tim ASR / restorasi | Membuktikan keberhasilan revegetasi |
| Manajemen keberlanjutan | Menghitung emisi bersih per sumur, rencana offset |
| Regulator / verifikator (SKK Migas, KLHK) | Meninjau bukti MRV |

## 4. Empat Arah Pengembangan

| | **A. Offset Kehati** | **B. Smart Siting Pra-Pengeboran** | **C. Buku Emisi Net-Zero per Sumur** | **D. GeoMRV Siklus Hidup Sumur** |
|---|---|---|---|---|
| Inti | Serapan Taman Kehati mengimbangi emisi pengeboran | GeoAI memilih lokasi well pad dan jalan akses dengan jejak karbon-biodiversitas terkecil | Akuntansi emisi per sumur (diesel, flaring) + offset | Pra (siting) → saat (kepatuhan jejak) → pasca (MRV restorasi) + utang karbon sumur |
| Beda dari ide lama | Kecil | Besar | Sedang | Besar |
| Relevansi pengeboran (6%) | Rendah–sedang | **Tinggi** | Sedang–tinggi | **Tinggi** |
| Dampak operasi (6%) | Rendah | **Tinggi** | Sedang | **Tinggi** |
| Penghematan biaya (10%) | Sedang | **Tinggi** | Sedang | **Tinggi** |
| Kelayakan keekonomian (10%) | Lemah | Kuat | Sedang | Kuat |
| TRL (8%) | Prototipe ada | Modul baru (konsep) | Konsep | Prototipe sebagian |
| HSSE (15%) | Lingkungan saja | Lingkungan + sosial | Dekarbonisasi | **Lengkap** |
| Peran GeoAI | Kuat | Kuat | Lemah (lebih ke akuntansi) | Kuat |
| Risiko di QnA | Additionality | Data izin/lokasi | Data emisi rig | Lingkup terlalu luas |
| Muat 10 halaman & 1 hari? | Mudah | Mudah | Sedang | **Sulit bila semua dibahas sama dalam** |

## 5. Rekomendasi: Arah D yang Difokuskan ("D-ramping")

**Konsep:** *GeoAI Digital MRV untuk jejak karbon dan biodiversitas di sepanjang siklus hidup sumur pengeboran*, dengan Taman Kehati sebagai situs kalibrasi dan bank restorasi.

**Kedalaman tidak dibuat sama.** Dua titik dibahas dalam, satu titik dibahas ringan:
1. **Pra-pengeboran (dalam):** permukaan biaya karbon-biodiversitas + Least-Cost Path. Bagian ini menjadi sumber angka penghematan: luas hutan terganggu ↓, PNBP dan kewajiban rehabilitasi DAS ↓, karbon hilang ↓.
2. **Pasca-pengeboran (dalam):** MRV restorasi well pad dan rehabilitasi DAS. Taman Kehati menjadi bank restorasi. Kesiapan offset dan kredit dibahas sebagai *upside*.
3. **Saat pengeboran (ringan):** deteksi perubahan dibandingkan poligon izin + input emisi diesel/flaring sederhana. Gunanya menutup lingkar **"Utang Karbon Sumur"**: karbon hilang akibat pembukaan lahan + emisi operasi, dibandingkan pemulihan lewat restorasi. Keluarannya metrik **carbon payback time** per sumur.

**Modul baru (pengganti lima fitur lama):**

| # | Modul | Asal | Fase |
|---|---|---|---|
| 1 | **GeoAI Carbon-Biodiversity Baseline** — fusi Sentinel-2 + Sentinel-1 + GEDI, dikalibrasi plot Kehati | Gabungan fitur lama 1–3, ditingkatkan | Semua |
| 2 | **Smart Siting** — permukaan biaya MCDA + Least-Cost Path untuk well pad dan jalan akses | **Baru** | Pra |
| 3 | **Footprint Watch** — deteksi perubahan terhadap batas izin, notifikasi HSSE | **Baru** | Saat |
| 4 | **Well Carbon Ledger** — utang karbon sumur dan carbon payback time | **Baru** | Saat–pasca |
| 5 | **Restoration MRV & Offset Readiness** — pemantauan revegetasi, kredit konservatif (batas bawah CI) | Pengembangan fitur lama 4–5 | Pasca |

**Kebaruan yang bisa diklaim** (dibanding deck AGC dan CarbonCred AI):
1. Jejak karbon-biodiversitas dipakai sebagai **kriteria desain lokasi sumur**, bukan sekadar pelaporan.
2. Metrik **Utang Karbon Sumur + Carbon Payback Time** yang menghubungkan emisi operasi dengan pemulihan berbasis alam.
3. **Taman Kehati sebagai situs kalibrasi** model untuk lanskap wilayah kerja (transfer model dengan pelaporan ketidakpastian).
4. **Fusi optik + SAR + lidar satelit** untuk wilayah tropis berawan.
5. **Kredit konservatif sejak desain**: klaim dihitung dari batas bawah selang kepercayaan.

**Kandidat judul (≤12 kata):**
- *GeoAI Digital MRV Jejak Karbon dan Biodiversitas pada Siklus Hidup Sumur Pengeboran* (11 kata)
- *KehatiCarbon GeoMRV: Platform GeoAI Rendah Karbon untuk Siklus Hidup Sumur Pengeboran* (10 kata)

**TRL:** saat ini sekitar TRL 3–4 (prototipe dasbor lapisan peta sudah ada; modul siting dan ledger masih konsep). Target TRL 6 setelah pilot di satu wilayah kerja darat.

**Lokasi pilot:** wilayah kerja darat Jawa Timur. Alasannya, data plot Kehati Jombang dan Blitar ada di provinsi yang sama, dan operasi darat Pertamina juga ada di Jawa Timur. Lokasi WK yang spesifik **perlu dipastikan**.

## 6. Pertanyaan Keputusan untuk Tim

| # | Pertanyaan | Opsi | Rekomendasi |
|---|---|---|---|
| Q1 | Arah utama | A / B / C / D-ramping | **D-ramping** |
| Q2 | Peran Taman Kehati | objek utama / offset / kalibrasi / bank restorasi | **Kalibrasi + bank restorasi** |
| Q3 | Tumpuan keekonomian | hemat PNBP+rehabilitasi DAS / karbon dihindari / survei / tunda rig / kredit | **PNBP+rehabilitasi DAS, karbon dihindari, survei**; kredit sebagai *upside* |
| Q4 | Tingkat klaim kredit | MRV-ready / offset internal / jual di bursa | **MRV-ready + offset internal** |
| Q5 | Teknologi tambahan | SAR, GEDI, drone, LCP, deteksi perubahan | Semua disebut; kedalaman pada **LCP + fusi sensor** |
| Q6 | Lokasi pilot | WK darat Jawa Timur / WK lain / generik | **WK darat Jawa Timur** |
| Q7 | Nama produk | tetap KehatiCarbon GeoMRV / nama baru | Tetap, karena prototipe dan identitas sudah ada |
