# Audit Draf 2 dan Perbaikan di Draf 3

Tanggal: 30 November 2026. Naskah yang diaudit: draf 2 (`archive/draft2/`). Hasil: draf 3 (`output/`), 10 halaman.
Skill yang dipakai: great-paper (pipeline), academic-paper-reviewer mode *quick* (kerangka audit), research-paper-writing (alur paragraf, klaim vs bukti), dataviz (Gambar 2).

## Temuan substansi

| # | Tingkat | Temuan di draf 2 | Perbaikan di draf 3 |
|---|---|---|---|
| 1 | Mayor | Angka 832 dan 617 sumur adalah angka **nasional** SKK Migas, tetapi diletakkan tepat setelah target 800 sumur PHE sehingga terbaca sebagai angka PHE | Ditulis "Secara nasional, ..." di Pendahuluan dan abstrak |
| 2 | Mayor | Persamaan (3): `biaya jalur = Σ c_i · l_i` mengalikan biaya per sel dengan panjang, sehingga satuannya tidak konsisten | `c_i` didefinisikan sebagai Rp/ha dan biaya kandidat `C(s) = Σ c_i · a_i` (a_i = luas terganggu), sehingga hasilnya Rupiah |
| 3 | Mayor | Persamaan (4): `V · t · EF` dengan EF 2,68 kgCO₂/L menghasilkan kg, padahal suku lain dalam ton | EF ditulis 2,68 × 10⁻³ tCO₂/L |
| 4 | Mayor | Gambar 2 (tornado) lama memplot NPV pesimis tarif PNBP sebagai −5,0; model memberi +5,0 | Gambar dibangun ulang dari angka model; label parameter diperjelas |
| 5 | Mayor | Dampak operasi (bobot 6%) masih kualitatif | Ditambah titik impas operasional: biaya platform ±Rp41 juta/sumur setara ±4 jam tarif rig 750 HP (±8 jam bila tarif *standby* separuh), plus target KPI pilot (≥50%, ≥90%) |
| 6 | Mayor | Flowchart lama salah logika: notifikasi HSSE ditarik dari Modul 4 (bukan Modul 3), keluaran Modul 3 dan 5 tertutup Modul 4, poligon izin dan data rig tidak jelas masuk ke mana, ada em dash | Flowchart baru: masukan dikelompokkan, gerbang validasi eksplisit (termasuk jalur gagal), luaran tiap modul di dalam kartunya, Modul 4 sebagai buku karbon yang membentang seluruh siklus, data rig masuk langsung ke buku karbon |
| 7 | Minor | BGB tidak dijelaskan cara hitungnya | `BGB = R · AGB` dengan rasio akar-tajuk IPCC |
| 8 | Minor | Nilai V_bio Rp8.874.300/ha disebut "nilai bayangan resmi", padahal itu contoh di Penjelasan PP 36/2024 | Ditulis "yang dicontohkan dalam PP 36/2024" |
| 9 | Minor | Tabel 6 lama mengklaim "kemungkinan × dampak" tetapi hanya memuat tingkat | Kolom K dan D (1–5) ditambah, aturan tingkat dijelaskan di catatan tabel; risiko kebocoran data lokasi sumur ditambahkan |
| 10 | Minor | Label "PHE, rendah (40 sumur/th)" menyiratkan hanya jumlah sumur yang berubah | Catatan Tabel IV: skenario rendah/tinggi menggeser semua parameter Tabel III |
| 11 | Minor | Tidak ada pernyataan kontribusi dan keterbatasan | Tiga kontribusi di akhir Pendahuluan; keterbatasan dan cara mengujinya di Kesimpulan |
| 12 | Minor | Singkatan tidak didefinisikan: LSD, PPKH, KKPR, HSSE, TRL, FRL, PNBP, K3 | Semua didefinisikan pada pemakaian pertama; "lahan sawah dilindungi" disingkat LSD secara konsisten |

## Temuan kepenulisan dan penyajian

- Tabel diubah ke gaya IEEE: label "TABEL I" dan judul *small caps* di atas tabel, hanya garis atas, garis bawah kepala kolom, dan garis bawah tabel, tanpa garis vertikal dan arsiran, isi 8 pt, catatan di bawah tabel, nomor Romawi, dirujuk di teks sebagai "Tabel I" dan seterusnya.
- Paragraf diringkas agar satu paragraf memuat satu pesan dengan kalimat pertama sebagai topik; duplikasi dihapus (sanksi 10× PNBP disebut sekali di 3.3; kolaborasi dipisah dari paragraf pilot).
- Dihapus agar muat 10 halaman tanpa mengurangi argumen: fakta 7.570 L/hari (tidak dipakai di perhitungan) beserta rujukan *World Oil*, dan kalimat hierarki mitigasi beserta rujukan IPIECA.
- Sitasi tetap APA 7 sesuai guidebook (format IEEE hanya untuk tabel). Urutan pustaka dicek otomatis.

## Yang masih perlu dicek tim

1. Tarif PNBP Rp6,6 juta/ha/th dan V_bio berasal dari contoh di Penjelasan PP 36/2024 (hasil OCR); tabel Lampiran yang mengikat belum terverifikasi.
2. Target KPI (≥50%, ≥90%) dan skor K/D di Tabel VI adalah usulan penulis; siap dipertahankan saat QnA.
3. Tarif rig USD 15.000/hari adalah asumsi konservatif (rig 750 HP), bukan tarif kontrak PDSI.
4. Pertanyaan QnA terkuat yang sudah diantisipasi: "pilot di Jawa, penghematan PNBP di hutan" (dijawab di Bab 5: dua jalur nilai) dan "707 tCO₂ dari skenario yang Anda pilih" (dijawab: Fase 0 retrospektif mengukur pada lokasi aktual).

## Pass humanize (skill ai-paraphrase, tingkat Sedang)

Sinyal awal lemah–sedang: tidak ada kosakata khas AI atau em dash; yang terasa mekanis adalah bold yang padat dan beberapa kalimat yang dipentaskan. Diperbaiki:

| Kategori | Diperbaiki | Contoh |
|---|---|---|
| F bold berlebihan | 8 dari 11 | bold pada angka (enam kali, ±4 jam, ±Rp98,3 juta, ±33 sumur, TRL 3–4) dan nama platform dihapus; bold istilah definisi (gerbang validasi, rekening wajib/sukarela) dipertahankan |
| J1 kontras kosong | 1 | "bertumpu pada replikasi, bukan pada pilot tunggal" menjadi pernyataan lurus |
| J4 pembuka mengumumkan | 2 | "Tiga temuan muncul.", "Di luar kasus dasar terdapat *upside* yang besar." |
| J3/A klaim didandani | 3 | "mendamaikan optimum…", "tuas dekarbonisasi terbesar" (diganti alasan konkret: menghapus seluruh solar pun tidak menyamai efek siting), "nilainya terbesar ketika…" |
| B ekor tak terverifikasi | 1 | "model makin akurat" diganti "setiap lokasi yang direstorasi menambah data latih" |
| K/E ritme | 4 | enumerasi Pertama/Kedua/Ketiga dilebur; awal kalimat "Platform…" beruntun divariasikan |

Tidak diubah: kontras "bukan dokumen lingkungan, melainkan status lahan" (didukung angka 824/832), daftar kontribusi (1)–(3) dan KPI (1)–(3) karena isinya memang tiga, istilah teknis berbahasa Inggris. Semua angka, nama, dan sitasi tetap sama.

---

# Draf 4 (1 Desember 2026): Integrasi Kajian Taman Kehati Jawa Timur

Sumber baru: `../Kajian Perolehan Karbon sebagai DampakIntervensi Value Carbon di Wilayah Taman Kehati Jawa Timur.pdf` (62 hlm, Bab II–IV + pustaka; tanpa nama penulis, institusi, dan tahun). Salinan draf 3 ada di `archive/draft3/`. Semua angka reanalisis direproduksi oleh `script/kajian_reanalysis.py` (berisi `assert`).

## Isi kajian (ringkas)

- Lokasi: Taman Kehati Wonosalam, Jombang (±15 ha) dan Taman Kehati Blitar (Jl. Kali Brantas, Kec. Sukorejo). Metode *total count*: pohon (D ≥ 20 cm) dan pancang (tinggi ≥ 1,5 m, D < 7 cm).
- Inventaris: Jombang 938 pohon (82 taksa) + 1.954 pancang (126 taksa); Blitar 220 pohon (56 taksa), dengan diameter per jenis.
- Rantai hitung: BK = 0,048 × DBH^1,430 (dikutip dari Wirabuana et al., 2020) → BGB = 0,24 × AGB → C = 0,47 × biomassa → CO₂ = 3,67 C → O₂ = 2,67 C → nilai karbon Rp211.680/tCO₂e (CDM, via Maruf et al., 2025) dan nilai oksigen Rp25.000/kg (BPS Cilacap 2013).
- Hasil kajian: Jombang 4,69 tC (0,31 tC/ha), 17,18 tCO₂, Rp991.093/th karbon + Rp313,5 juta/th oksigen. Blitar 0,50 tC, 1,82 tCO₂, Rp384.090/th + Rp33,1 juta/th.

## Temuan audit terhadap kajian

| # | Tingkat | Temuan | Bukti |
|---|---|---|---|
| K1 | Fatal | Persamaan Wirabuana dipotong. Persamaan aslinya ln Ŷ = −3,037 + 1,430 ln D + **1,684 ln H** (biomassa total pohon termasuk akar, kg; D 5,4–42,3 cm). Suku H^1,684 hilang, sehingga biomassa turun ±40 kali untuk H ≈ 9 m | Tabel 5 dan abstrak Wirabuana et al. (2020), Biodiversitas 21(9):4291–4300 |
| K2 | Fatal | Seluruh 82 jenis pohon Jombang bernilai 3,4811 kg/pohon = 0,048 × 20^1,430: diameter diseragamkan 20 cm dan berat jenis yang ditabelkan tidak dipakai | Tabel 4.5 kajian |
| K3 | Mayor | Akibat K1–K2, biomassa pancang (4.779 kg) lebih besar daripada pohon (3.265 kg): artefak, bukan "regenerasi produktif" | Bab 4.2.1 |
| K4 | Mayor | Stok karbon dilaporkan sebagai serapan "setiap tahunnya" (stok ≠ laju) | 4.3.1–4.3.2 |
| K5 | Mayor | Satuan tidak konsisten: harga per tCO₂e dikalikan 4,68 **tC** di Jombang, tetapi 1,818 **tCO₂** di Blitar | 4.3.1–4.3.2 |
| K6 | Mayor | Nilai oksigen (harga eceran Rp25.000/kg, 2013) 316 kali nilai karbon; produksi O₂ pohon dinilai kecil karena O₂ atmosfer melimpah (Nowak et al., 2007), dan O₂ dari stok bukan aliran tahunan | 4.3.1 |
| K7 | Minor | Harga CDM Rp211.680/tCO₂e usang; IDXCarbon 2026 Rp58.800–80.000/t | KNOWLEDGE_BASE_RISET E-06 |
| K8 | Minor | Persamaan Wirabuana sudah mencakup akar, tetapi BGB 24% ditambahkan lagi (hitung ganda kecil) | Wirabuana Tabel 3 |
| K9 | Minor | Mallotus paniculatus D 57 cm di luar rentang data persamaan (≤42,3 cm) | Tabel 4.10 |
| K10 | Minor | Lokasi Blitar tidak konsisten: Bab 2 menyebut RTH Kanigoro (Kabupaten), Bab 3 Kec. Sukorejo (Kota Blitar). Luas Taman Kehati Blitar tidak disebut; berita menyebut ±1,09 ha tetapi situsnya memblokir verifikasi, jadi paper membandingkan per pohon | Bab 2.2.1 vs 3.1 |
| K11 | Minor | Bagian 2.2 masih berisi kata "Buatin" (placeholder); kelas tiang (10–20 cm) tidak diinventaris; penulis/tahun tidak tercantum | hlm 3 |

## Reanalisis (dipakai di Tabel II paper)

Model diameter saja dari sumber yang sama: Y = e^−2,200 D^2,348 (biomassa total + akar, R² 0,873), C = 0,47Y.

| Lokasi | Kajian | Reanalisis | Faktor |
|---|---|---|---|
| Jombang, pohon | 1,90 tC (2,0 kg C/pohon) | ≥55,4 tC (≥59 kg C/pohon; D = 20 cm sebagai batas bawah) | ≥29× |
| Jombang, pohon + pancang | 0,31 tC/ha | ≥3,9 tC/ha | |
| Blitar, pohon | 0,50 tC (2,3 kg C/pohon) | 20,4 tC (93 kg C/pohon) | 41× (33× tanpa jenis D 57 cm) |

Pemeriksaan silang dengan Chave et al. (2005, hutan lembap, tanpa tinggi) memberi angka lebih tinggi lagi (Jombang ±114 tC, Blitar ±50 tC), jadi reanalisis paper konservatif. Hasilnya berada dalam rentang Taman Kehati Jawa lain (±3–68 tC/ha, KNOWLEDGE_BASE_RISET F-72). H' pohon (dihitung penulis): Jombang 3,66, Blitar 3,36; E = 0,83 di keduanya.

## Integrasi ke paper (draf 4)

- Bab 2: paragraf "kesenjangan kedua" (tiga kesalahan valuasi manual) + **Tabel II** baru (inventaris, H', kg C/pohon, stok kajian vs reanalisis). Tabel lama II–VI menjadi III–VII.
- Bab 3.1: inventaris Tabel II sebagai set kalibrasi awal (setelah tinggi diukur ulang); persamaan lokal Wirabuana untuk jati, mahoni, sengon, mindi (lanskap Bojonegoro mirip Madiun); gerbang validasi kini juga memeriksa satuan (tC/tCO₂e, stok/laju) dan batas berlaku persamaan.
- Abstrak, Kesimpulan (keterbatasan ketiga: stok Kehati baru batas bawah), Tabel VI Fase 0 (ukur tinggi pohon Kehati Jombang–Blitar), Tabel VII (risiko data lapangan lama salah hitung).
- Pustaka baru: kajian (laporan tak terbit, n.d.), Wirabuana et al. (2020), Nowak et al. (2007). Dihapus: American Geosciences Institute (2018) dan 2025 NOV Rig Census (tidak esensial, demi batas halaman).

## Kurasi agar tetap 10 halaman

Penambahan ±1,2 halaman diimbangi tanpa membuang argumen: kalimat redundan dihapus (mis. "seluruh suku bersatuan Rupiah" yang sudah ada di Pendahuluan), paragraf Bab 3, 5, 6, 8 dipadatkan, sel Tabel I/IV/VI/VII dipersingkat agar satu baris, lebar Gambar 1 14,6 → 13,4 cm dan Gambar 2 12,5 → 11 cm, spasi setelah paragraf 3 → 1,5 pt (spasi baris tetap 1,15 sesuai guidebook). Sisa ruang di halaman 10 ±2 baris.

## Yang perlu dilengkapi tim

1. Nama penulis/instansi dan tahun kajian untuk entri pustaka (saat ini "n.d." tanpa penulis).
2. Bila ada data tinggi pohon atau diameter per individu Jombang, jalankan ulang dengan model D+H; angka paper adalah batas bawah.
3. Konfirmasi luas Taman Kehati Blitar bila ingin melaporkan tC/ha.

---

# Draf 5 (1 Desember 2026): Perbaikan hasil /court

Sidang `/court` (12 juri, catatan di `../.court/20261201-093112/VERDICT.md`) memvonis GUILTY 7–5 untuk "kirim draf 4 apa adanya", dengan tiga syarat. Salinan draf 4 ada di `archive/draft4/`.

| # | Sumber | Temuan | Perbaikan di draf 5 |
|---|---|---|---|
| 1 | Syarat hakim 1 (5 juri bersalah + 3 juri bebas) | Baris pilot Tabel V memakai PNBP hutan, padahal Bab 5 menyatakan nilai kas Sukowati (Jawa) berasal dari lahan pengganti LSD | Baris diberi label "Skala pilot, hutan (10 sumur/th)"; catatan Tabel V: skala pilot = 10 sumur di hutan, bukan Sukowati; paragraf titik impas: "±10 sumur pada skala pilot di kawasan hutan". Nilai kas LSD tidak dihitung karena harga lahan pengganti dan hari tunda per sumur belum ada datanya (celah G8) |
| 2 | Syarat hakim 2 | Judul 13 kata; template "maksimal 12 kata (tidak termasuk kata sambung)", dan "untuk/dari" adalah kata depan | "untuk" dihapus: judul 12 kata total |
| 3 | Syarat hakim 3 | "Smart Siting menggeser lokasi ke luar LSD", padahal lokasi awal ilustrasi tidak memuat LSD | "menggeser lokasi ke tegalan (bukan sawah LSD)" |
| 4 | Juri The Teenager | Pendahuluan memakai 617 sumur, Bab 4.2 menutup dengan "di luar jangkauan" | 4.2: platform menyasar bagian 617 sumur yang tertahan status lahan; rinciannya diminta ke SKK Migas pada Fase 0 |
| 5 | Penuntut (dakwaan 4) | Abstrak dan kesimpulan menulis 29–41 kali, padahal 41 bergantung pada satu jenis di luar rentang persamaan | Abstrak dan kesimpulan: "sedikitnya 29 kali"; rentang 29–41 dan 33 kali tetap di Bab 2/Tabel II |
| 6 | Juri The Lawyer | Kajian tanpa penulis disebut memuat "kesalahan" | "tiga kelemahan khas perhitungan manual" (sampai penulis kajian diketahui) |

Tidak diubah (dakwaan gugur atau sudah diungkap paper): panjang abstrak (tidak ada aturan mengikat), TRL 3–4, studi kasus ilustratif, skenario "Tidak kembali", tarif PNBP yang belum terverifikasi.

Audit ulang angka: Tabel III (1.261 / 554 tCO₂), PV PNBP Rp60,8 juta, biaya platform ±Rp41 juta/sumur (CAPEX teranuitas + OPEX ÷ 80), ±4 jam dan ±4,2 hari *standby*, sawah ±34 tCO₂/ha: semuanya konsisten. Hasil: 10 halaman, checks lolos.
