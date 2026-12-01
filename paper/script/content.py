"""Single source of the paper's text. Edit here, then run: python build.py

Inline markup: **bold**, *italic*, ^{sup}, _{sub}. Straight double quotes become curly quotes.
Block types (in BODY and appendix.APPENDIX):
  ("h1", text) / ("h2", text)            section headings
  ("p", text)                             justified body paragraph
  ("eq", text, number)                    display equation, right-aligned number
  ("fig", file, width_cm, caption)        figure; numbered "Gambar n." (body) or "Gambar A.n." (appendix)
  ("table", dict)                         IEEE-style table; "TABEL I, II, ..." (body) or "TABEL A.1, ..." (appendix)
      dict keys: title, widths (cm), rows (first row = header), note (optional), center_cols (optional),
                 bold_rows (optional row indexes to bold)
  ("pagebreak",)                          new page
Section structure follows the organiser's rule: Latar Belakang, Metode, Hasil dan Pembahasan, Kesimpulan.
"""

TITLE = ("KehatiCarbon GeoMRV: GeoAI Pengeboran Rendah Karbon "
         "dari Pemilihan Lokasi hingga Restorasi Lahan")
AUTHORS = "Tomy Alvindo Danu Argo^{1*}, Faiz Iqbal I'tishom^{2}, M. Devian Rhefanza Rafi Zackary^{2}"
AFFILIATIONS = ["^{1}Program Studi Keselamatan dan Kesehatan Kerja, Universitas Airlangga",
                "^{2}Program Studi Teknologi Sains Data, Universitas Airlangga"]
EMAIL = "Email: tomyalvindoda123@gmail.com"

ABSTRACT = (
    "Pengeboran darat Indonesia menghadapi target ratusan sumur per tahun, tetapi kendala lahan menahan 617 dari "
    "832 sumur eksploitasi nasional rencana 2026. Pada sumur di lahan bervegetasi, jejak karbon lebih banyak "
    "ditentukan oleh pembukaan *well pad* dan jalan akses daripada oleh solar rig, tetapi komponen ini belum dikelola "
    "alat digital yang terintegrasi. Paper ini mengusulkan KehatiCarbon GeoMRV, platform *Geospatial Artificial "
    "Intelligence* (GeoAI) dan *Digital Monitoring, Reporting, and Verification* (MRV) dengan lima modul untuk seluruh "
    "siklus hidup sumur: *baseline* karbon-biodiversitas yang dikalibrasi plot Taman Kehati, *Smart Siting* berbasis "
    "permukaan biaya dalam Rupiah, *Footprint Watch*, *Well Carbon Ledger*, dan *Restoration MRV*. Reanalisis "
    "inventaris Taman Kehati Jombang dan Blitar (1.158 pohon) menunjukkan bahwa valuasi manual meremehkan stok karbon "
    "pohon sedikitnya 29 kali, sehingga setiap peta wajib lolos gerbang validasi. Studi kasus ilustratif menunjukkan "
    "bahwa pembukaan lahan 4 ha di hutan tanaman dan kebun campur melepas ±1.261 tCO_{2}, hampir enam kali emisi solar "
    "rig (±214 tCO_{2}), dan pemilihan lokasi teroptimasi memangkas utang karbon ±48%. Dari penghindaran PNBP "
    "penggunaan kawasan hutan dan kewajiban rehabilitasi saja, NPV lima tahun mencapai ±Rp17,3 miliar pada skala 80 "
    "sumur per tahun dengan titik impas ±33 sumur, sementara biaya platform per sumur setara ±4 jam tarif harian rig. "
    "Platform berada pada TRL 3–4 dan dirancang mencapai TRL 6 melalui pilot di Lapangan Sukowati, Bojonegoro.")
KEYWORDS = "GeoAI, Digital MRV, pemilihan lokasi sumur, utang karbon, keanekaragaman hayati."

BODY = [
    # ================================================================== 1
    ("h1", "1. LATAR BELAKANG"),
    ("h2", "1.1 Permasalahan Lahan dan Karbon dalam Operasi Pengeboran"),
    ("p", "Pertamina Hulu Energi (PHE) menargetkan sekitar 800 sumur pengembangan pada 2026 (\"PHE Target Lakukan "
          "Eksploitasi,\" 2026), tetapi lahan menjadi penghambatnya. Secara nasional, hingga Juni 2026 baru 215 dari "
          "832 sumur eksploitasi rencana kerja 2026 yang dibor; 617 lainnya tertahan kendala nonteknis, terutama izin "
          "pembebasan lahan (\"SKK Migas Keluhkan Izin Lahan,\" 2026), padahal 824 sumur sudah memiliki persetujuan "
          "UKL-UPL (\"SKK Migas Kawal Perizinan,\" 2026). Hambatannya bukan dokumen lingkungan, melainkan status "
          "lahan. Di Bojonegoro, sumur eksplorasi Banyugeni-001 (3,5 ha) dan dua proyek lain tertahan di lahan sawah "
          "dilindungi (LSD) (\"Tiga Sumur Migas Terhambat,\" 2026), sedangkan di Kalimantan–Sulawesi banyak lokasi "
          "pengeboran berada di kawasan hutan (\"SKK Migas Targetkan Pengeboran,\" 2024). Bila rig sudah dikontrak, "
          "lokasi yang belum siap muncul sebagai waktu tunggu lokasi (*waiting on location*) dan *standby* rig yang "
          "tercatat sebagai waktu nonproduktif (NPT), sekaligus menunda produksi."),
    ("p", "Tekanan kedua adalah dekarbonisasi. Pertamina menegaskan target *Net Zero Emission* 2060 atau lebih cepat "
          "(\"Pertamina Tegaskan Komitmen,\" 2025), dan dekarbonisasi pengeboran selama ini berfokus pada rig, "
          "misalnya elektrifikasi dan pencampuran gas. Padahal, pada sumur di lahan bervegetasi, karbon yang hilang "
          "saat lahan dibuka untuk *well pad* dan jalan akses dapat jauh melampaui emisi rig, dan hampir tidak pernah "
          "dihitung per sumur. Di kawasan hutan, setiap hektare juga dikenai Penerimaan Negara Bukan Pajak (PNBP) "
          "setiap tahun selama Persetujuan Penggunaan Kawasan Hutan (PPKH) berlaku (Pemerintah Republik Indonesia, "
          "2024; Kementerian Kehutanan, 2025)."),

    ("h2", "1.2 Kajian Pustaka dan Kesenjangan"),
    ("p", "Estimasi karbon hutan di Indonesia mengikuti rantai baku: pengukuran plot bersarang SNI 7724:2011 (Badan "
          "Standardisasi Nasional, 2011), persamaan alometrik pantropis (Chave et al., 2014), konversi biomassa ke "
          "karbon dengan fraksi 0,47, dan nilai stok per kelas tutupan lahan dari *Forest Reference Level* (FRL) "
          "nasional (Kementerian Lingkungan Hidup dan Kehutanan [KLHK], 2022). Ploton et al. (2020) "
          "menunjukkan bahwa validasi non-spasial dapat melebih-lebihkan kinerja model biomassa, sehingga validasi "
          "spasial wajib dipakai sebelum peta digunakan untuk keputusan. Di sisi industri, panduan IPIECA, API, dan "
          "IOGP (2020) meminta perusahaan migas menerapkan hierarki mitigasi, yaitu menghindari, meminimalkan, "
          "memulihkan, lalu mengimbangi dampak, sejak konsep awal hingga dekomisioning. Pada pengeboran darat, tahap "
          "menghindari paling murah dilakukan ketika lokasi sumur dipilih, tetapi belum ada alat yang mengukur "
          "hasilnya per sumur."),
    ("table", dict(
        title="Posisi KehatiCarbon GeoMRV terhadap Solusi yang Ada (Penilaian Penulis)",
        widths=[5.9, 2.5, 2.6, 2.2, 2.8],
        rows=[
            ["Kategori solusi", "Siting pra-pengeboran", "Pantau batas izin", "Utang karbon per sumur",
             "MRV restorasi"],
            ["Penapisan biodiversitas (IBAT, RepRisk)", "Sebagian (10 km)", "–", "–", "–"],
            ["dMRV kredit karbon (Sylvera, Kanop, Chloris)", "–", "–", "–", "Ya (proyek kredit)"],
            ["Tutupan lahan (Global Forest Watch, SIMONTANA)", "–", "Tanpa poligon izin", "–", "Sebagian"],
            ["Dekarbonisasi rig (elektrifikasi, *gas blending*)", "–", "–", "Rig saja", "–"],
            ["KehatiCarbon GeoMRV (usulan)", "Ya, LCP (Rp)", "Ya, ≤12 hari", "Lahan + rig", "Wajib vs sukarela"],
        ],
        center_cols=[1, 2, 3, 4], bold_rows=[5])),
    ("p", "Untuk pemilihan lokasi infrastruktur, analisis *least-cost path* (LCP) di atas permukaan biaya "
          "multikriteria sudah mapan; pada jalur pipa gas Muş, Turki, metode ini menurunkan biaya ±20% dibanding rute "
          "manual (Durmaz et al., 2019). Namun, Tabel I menunjukkan bahwa solusi yang ada menangani potongan "
          "masalah secara terpisah. Penulis tidak menemukan studi yang memasukkan stok karbon ke permukaan biaya "
          "*well pad*, lalu menautkannya ke buku karbon per sumur dan pemantauan restorasi."),
    ("p", "Kesenjangan kedua ada di tingkat tapak. Inventarisasi Taman Kehati Wonosalam, Jombang (15 ha), dan "
          "Blitar (*Kajian Perolehan Karbon*, n.d.) kaya data spesies (Tabel II), tetapi valuasi karbonnya memuat "
          "tiga kelemahan khas perhitungan manual. Pertama, persamaan Wirabuana et al. (2020) dipakai tanpa suku "
          "tinggi H^{1,684} dan semua pohon Jombang diberi diameter 20 cm, sehingga biomassa per pohon hanya 3,5 kg, "
          "bukan ±168 kg bila pohon itu setinggi 10 m. Kedua, stok dilaporkan sebagai serapan tahunan, dan harga "
          "acuan CDM Rp211.680/tCO_{2}e dikalikan ton karbon di Jombang tetapi ton CO_{2} di Blitar. Ketiga, oksigen "
          "dinilai Rp313,5 juta per tahun, 316 kali nilai karbonnya, padahal produksi oksigen pohon bernilai kecil "
          "karena oksigen atmosfer melimpah (Nowak et al., 2007). Reanalisis konservatif dengan model diameter saja "
          "dari sumber yang sama menaikkan stok karbon pohon 29–41 kali."),
    ("table", dict(
        title="Inventaris dan Reanalisis Karbon Pohon Taman Kehati Jawa Timur",
        widths=[2.3, 5.8, 1.5, 2.0, 2.0, 2.4],
        rows=[
            ["Lokasi", "Inventaris", "H' pohon", "kg C/pohon, kajian", "kg C/pohon, reanalisis",
             "Stok C pohon (t), kajian / reanalisis"],
            ["Jombang, 15 ha", "938 pohon (82 jenis); 1.954 pancang (126 jenis)", "3,66", "2,0", "≥59", "1,9 / ≥55,4"],
            ["Blitar", "220 pohon (56 jenis)", "3,36", "2,3", "93", "0,5 / 20,4"],
        ],
        center_cols=[2, 3, 4, 5],
        note="Hitungan penulis: Y = e^{−2,200} D^{2,348} (biomassa total + akar), C = 0,47Y. Jombang: D = 20 cm "
             "(batas bawah definisi pohon); dengan pancang ≥3,9 tC/ha (kajian 0,31). Blitar: D terukur; tanpa jenis "
             "ber-D 57 cm (di luar rentang persamaan) faktornya 33 kali.")),

    ("h2", "1.3 Tujuan dan Kontribusi"),
    ("p", "Saat ini pemilihan lokasi, pemantauan jejak lahan, akuntansi emisi, dan pembuktian restorasi ditangani "
          "fungsi berbeda dengan data terpisah. Paper ini bertujuan merancang KehatiCarbon GeoMRV, platform GeoAI dan "
          "Digital MRV yang menyatukan keempatnya sepanjang siklus hidup sumur, dengan Taman Keanekaragaman Hayati "
          "(Kehati) sebagai situs kalibrasi model sekaligus bank restorasi, lalu menguji dampak operasi dan "
          "kelayakan ekonominya. Kontribusinya ada tiga: (1) permukaan biaya pemilihan lokasi yang seluruh sukunya "
          "bersatuan Rupiah, sehingga karbon, biodiversitas, dan risiko perizinan dapat dibandingkan langsung; (2) "
          "buku karbon per sumur yang menyatukan karbon lahan dan emisi rig; serta (3) analisis keekonomian, model "
          "bisnis, dan rencana implementasi yang dapat diuji dalam satu siklus anggaran."),

    # ================================================================== 2
    ("h1", "2. METODE"),
    ("h2", "2.1 Desain dan Alur Penelitian"),
    ("p", "Penelitian ini adalah studi desain berbasis data sekunder yang berjalan dalam lima tahap: (1) kajian "
          "literatur dan regulasi untuk menetapkan parameter (tarif PNBP, faktor emisi, stok karbon per kelas FRL); "
          "(2) reanalisis inventaris Taman Kehati untuk menguji mutu data lapangan yang kelak menjadi label model; "
          "(3) perancangan arsitektur lima modul beserta persamaannya; (4) studi kasus ilustratif satu sumur untuk "
          "mengukur utang karbon dengan dan tanpa Smart Siting; serta (5) analisis arus kas terdiskonto, sensitivitas, "
          "simulasi Monte Carlo, dan matriks risiko. Data dan penggunaannya dirangkum pada Tabel III. Seluruh "
          "hitungan dibuat dalam skrip Python yang memeriksa sendiri setiap angka yang dikutip paper."),
    ("table", dict(
        title="Data, Sumber, dan Penggunaannya",
        widths=[5.0, 2.9, 5.0, 3.1],
        rows=[
            ["Data", "Resolusi / periode", "Sumber dan akses", "Dipakai di"],
            ["Sentinel-1 SAR; Sentinel-2 optik", "10 m; 5–6 hari", "Copernicus, terbuka", "Modul 1, 3"],
            ["GEDI L4B; ESA CCI Biomass (*prior*)", "1 km; 100 m", "NASA dan ESA, terbuka", "Modul 1"],
            ["Plot SNI 7724 (Kehati, wilayah kerja)", "60 plot pilot", "Tim dan mitra kampus", "Modul 1, 5"],
            ["Stok karbon per kelas tutupan", "Per kelas", "FRL nasional (KLHK, 2022)", "Modul 1, 4"],
            ["Poligon PPKH, KKPR, dan LSD", "Vektor", "Kemenhut, ATR/BPN (resmi)", "Modul 2, 3"],
            ["Solar dan durasi rig", "Per sumur", "Laporan harian pengeboran", "Modul 4"],
            ["Tarif PNBP; harga karbon", "Parameter", "PP 36/2024; IDXCarbon", "Modul 2, ekonomi"],
            ["Inventaris Taman Kehati", "1.158 pohon", "Kajian Jombang–Blitar (n.d.)", "Reanalisis"],
        ],
        center_cols=[1])),

    ("h2", "2.2 Arsitektur dan Modul 1: GeoAI Carbon-Biodiversity Baseline"),
    ("p", "Gambar 1 menunjukkan arsitektur platform: *baseline* yang lolos gerbang validasi dipakai tiga modul fase, "
          "Modul 4 mencatat utang karbon tiap sumur, dan plot restorasi Modul 5 menjadi data latih Modul 1. Modul 1 "
          "memprediksi biomassa di atas permukaan (AGB) per piksel 10 m dari fusi Sentinel-1 (tembus awan), "
          "Sentinel-2, serta produk GEDI L4B dan ESA CCI Biomass sebagai *prior*, memakai Random Forest/XGBoost. "
          "*Quantile regression forest* menghasilkan selang prediksi 5–95% per piksel. Label latih berasal dari plot "
          "SNI 7724 di Taman Kehati (dimulai dari inventaris Tabel II setelah tinggi pohon diukur ulang) dan di "
          "lanskap wilayah kerja (jati, kebun campur, tegalan) agar model tidak bias antartipe vegetasi. Biomassa dan "
          "karbon pohon dihitung dengan Persamaan (1) dan (2):"),
    ("eq", "AGB = 0,0673 × (ρ · H · D^{2})^{0,976}", 1),
    ("eq", "C = (AGB + BGB) × 0,47;     CO_{2} = C × 44/12", 2),
    ("p", "dengan AGB dalam kg per pohon, ρ berat jenis kayu (g/cm^{3}), H tinggi (m), D diameter setinggi dada (cm), "
          "dan BGB = R · AGB biomassa akar dengan rasio akar-tajuk R menurut zona ekologi (Chave et al., 2014; "
          "Intergovernmental Panel on Climate Change [IPCC], 2019). Jati, mahoni, sengon, dan mindi memakai persamaan "
          "lokal Wirabuana et al. (2020) yang sudah mencakup akar (berlaku untuk D 5–42 cm). Peta hanya diteruskan "
          "bila lolos **gerbang validasi**: validasi silang blok spasial dengan target R^{2} ≥ 0,6 dan ≥90% plot uji "
          "berada di dalam selang prediksi 90%, disertai pelaporan RMSE dan bias. Gerbang ini juga memeriksa satuan "
          "(tC atau tCO_{2}e, stok atau laju) dan batas berlaku persamaan, dua sumber kesalahan di balik Tabel II. "
          "Bila gagal, sistem memakai nilai stok per kelas FRL sebagai cadangan. Lapisan biodiversitas memakai "
          "indeks Shannon-Wiener (H') dan Margalef dari data spesies plot."),

    ("h2", "2.3 Modul 2: Smart Siting"),
    ("p", "Setiap sel lahan diberi biaya per hektare dalam Rupiah, lalu biaya setiap kandidat lokasi *s* (*pad* "
          "beserta jalan aksesnya) dihitung sebagai jumlah biaya sel yang terganggu:"),
    ("eq", "c_{i} = PNBP_{i} + p_{c} · ΔCO_{2,i} + R_{LSD,i} + V_{bio} · I_{b,i} + K_{i};     "
           "C(s) = Σ_{i∈s} c_{i} · a_{i}", 3),
    ("p", "dengan PNBP_{i} nilai kini PNBP penggunaan kawasan hutan, p_{c} harga bayangan karbon (Rp/tCO_{2}), "
          "ΔCO_{2,i} karbon yang hilang per hektare bila sel dibuka, R_{LSD,i} biaya lahan pengganti bila sel berstatus "
          "LSD (usulan SKK Migas: tiga kali luas), V_{bio} nilai jasa ekosistem biodiversitas Rp8.874.300/ha yang "
          "dicontohkan dalam PP 36/2024 (Pemerintah Republik Indonesia, 2024), I_{b,i} indeks biodiversitas relatif "
          "(0–1, dari H' dan sebaran spesies), K_{i} biaya konstruksi, dan a_{i} luas terganggu di sel i; jalan akses "
          "dicari dengan algoritma Dijkstra di atas permukaan ini. Faktor sosial yang tidak dapat dirupiahkan, seperti "
          "permukiman dan situs budaya, menjadi kendala keras, dan kandidat dibatasi radius jangkauan pengeboran "
          "berarah ke target bawah permukaan. Luarannya tiga alternatif lokasi, masing-masing dengan Δha hutan, Δha "
          "LSD, ΔtCO_{2}, dan ΔRp."),

    ("fig", "fig01_arsitektur.png", 13.4,
     "Arsitektur KehatiCarbon GeoMRV sepanjang siklus hidup sumur; panah ungu adalah aliran data ke buku karbon."),

    ("h2", "2.4 Modul 3: Footprint Watch dan Modul 4: Well Carbon Ledger"),
    ("p", "Footprint Watch membandingkan citra Sentinel-1 (koherensi dan *backscatter*, revisit 6 hari) dan "
          "Sentinel-2 terhadap poligon PPKH dan Kesesuaian Kegiatan Pemanfaatan Ruang (KKPR), lalu mengirim "
          "notifikasi ke fungsi *Health, Safety, Security, and Environment* (HSSE) bila terdeteksi pembukaan di luar "
          "batas, dengan target waktu deteksi ≤12 hari (dua kali revisit Sentinel-1). Ini penting karena kegiatan di "
          "luar batas sebelum penataan batas dikenai 10 kali tarif PNBP per tahun (Kementerian Kehutanan, 2025, "
          "Pasal 23). Well Carbon Ledger menghitung utang karbon tiap sumur (D_{w}) dan waktu pengembalian "
          "karbonnya (T):"),
    ("eq", "D_{w} = Σ_{k} A_{k} (C_{k} − C_{pad}) × 44/12 + V · t · EF;     T = D_{w} / (A_{r} · s)", 4),
    ("p", "dengan A_{k} luas kelas tutupan k yang dibuka, C_{k} stok karbonnya (tC/ha), C_{pad} stok tanah terbuka, "
          "V konsumsi solar harian, t durasi pengeboran, EF faktor emisi solar ±2,68 × 10^{−3} tCO_{2}/L yang "
          "diturunkan dari faktor nasional 72,93 tCO_{2}/TJ (Kementerian Energi dan Sumber Daya Mineral [KESDM], "
          "n.d.), A_{r} luas restorasi, dan s laju serapan karbon (IPCC, 2019). Pilot memakai kurva laju "
          "berbasis umur karena laju konstan optimistis untuk tegakan berumur lebih dari 20 tahun."),

    ("h2", "2.5 Modul 5: Restoration MRV dan Kesiapan Offset"),
    ("p", "Keberhasilan restorasi diukur dengan indikator resmi, yaitu kerapatan 625–1.100 batang/ha dan persentase "
          "tumbuh minimal 75% (KLHK, 2021), yang dihitung dari foto drone dan dicek dengan plot. Platform memisahkan "
          "**rekening restorasi wajib** (rehabilitasi daerah aliran sungai, kompensasi, dan pemulihan lokasi "
          "pascaoperasi menurut KESDM, 2018) dari **rekening sukarela** yang melebihi kewajiban. Hanya rekening "
          "sukarela yang dapat diajukan sebagai *offset*, dan jumlah karbonnya diambil dari batas bawah selang "
          "prediksi agar konservatif. Jalur sertifikasinya mengikuti kerangka Nilai Ekonomi Karbon dalam Perpres "
          "110/2025, yang mencabut Perpres 98/2021 (Pemerintah Republik Indonesia, 2025)."),

    ("h2", "2.6 Analisis Keekonomian, Model Bisnis, dan Risiko"),
    ("p", "Nilai platform per sumur ter-siting dipisahkan menjadi arus kas yang dihindari (PNBP kawasan hutan serta "
          "rehabilitasi atau kompensasi) dan nilai bayangan karbon. *Standby* rig dan produksi tertunda hanya diuji "
          "sebagai *upside* karena datanya paling lemah. Nilai kas per sumur (V), NPV, dan titik impas (N^{*}):"),
    ("eq", "V = a · [τ · AF(r, L) + ρ];     AF(r, n) = [1 − (1 + r)^{−n}] / r", 5),
    ("eq", "NPV = −I_{0} + Σ_{t=1}^{5} (N · V − O) / (1 + r)^{t};     N^{*} = [O + I_{0} / AF(r, 5)] / V", 6),
    ("p", "dengan a luas hutan yang dihindari per sumur (ha), τ tarif PNBP (Rp/ha/tahun), L sisa umur izin yang "
          "dihemat, ρ biaya rehabilitasi per hektare, I_{0} CAPEX, O OPEX tahunan, N sumur ter-siting per tahun, "
          "dan r diskonto 10%. Ketidakpastian diuji satu per satu (tornado) dan bersama-sama (Monte Carlo 20.000 "
          "iterasi, distribusi segitiga pada rentang Tabel V). Model bisnis disusun dengan *Business Model Canvas* "
          "dan *Value Proposition Canvas* (Lampiran A); risiko dinilai dengan matriks kemungkinan × dampak."),

    # ================================================================== 3
    ("h1", "3. HASIL DAN PEMBAHASAN"),
    ("h2", "3.1 Studi Kasus Ilustratif: Utang Karbon Satu Sumur"),
    ("p", "Ilustrasi memakai sumur dengan jejak 4 ha (*pad* 2,5 ha dan jalan 1,5 ha), separuh hutan tanaman "
          "(100,4 tC/ha) dan separuh kebun campur (77,6 tC/ha), dengan stok tanah terbuka 3,0 tC/ha (KLHK, 2022). Rig "
          "diasumsikan memakai 4.000 L solar per hari selama 20 hari, lebih rendah dari ±7.570 L/hari rig darat "
          "berspesifikasi tinggi di Amerika Serikat (World Oil, 2023), sehingga emisi rig tidak dibesar-besarkan. "
          "Smart Siting menggeser lokasi ke tegalan (bukan sawah LSD) dan memperpendek jalan sehingga jejak menjadi "
          "3,5 ha (0,5 ha hutan tanaman, 1,0 ha kebun campur, dan 2,0 ha tegalan 16,9 tC/ha). Laju serapan IPCC "
          "(2019) adalah 5,5 tCO_{2}/ha/tahun (regenerasi alami) dan 18,4 tCO_{2}/ha/tahun (penanaman). Hasilnya "
          "disajikan pada Tabel IV."),
    ("table", dict(
        title="Utang Karbon dan Waktu Pengembalian Karbon Sumur Ilustratif",
        widths=[8.0, 3.9, 4.1],
        rows=[
            ["Komponen", "Tanpa Smart Siting", "Dengan Smart Siting"],
            ["Karbon lahan yang hilang (tCO_{2})", "±1.261", "±554"],
            ["Emisi solar rig (tCO_{2})", "±214", "±214"],
            ["Utang karbon total (tCO_{2})", "±1.476", "±768 (−48%)"],
            ["Pengembalian, restorasi 1:1, regenerasi alami (tahun)", "±67", "±40"],
            ["Pengembalian, restorasi 1:1, penanaman (tahun)", "±20", "±12"],
            ["Pengembalian, restorasi 3:1 di bank Kehati, penanaman (tahun)", "±6,7", "±4,0"],
        ],
        center_cols=[1, 2], bold_rows=[3],
        note="Perhitungan penulis dengan Persamaan (4); karbon tanah tidak dihitung, sehingga angka ini estimasi "
             "bawah.")),
    ("p", "Tabel IV memperlihatkan bahwa karbon lahan hampir enam kali emisi solar rig. Penghematan dari siting "
          "(±707 tCO_{2}) 3,3 kali seluruh emisi solar sumur itu dan hampir separuh penurunan emisi rig kumulatif "
          "Pertamina Drilling, yaitu 1.550 tCO_{2}e hingga 2024 (\"Pertamina Drilling Perkuat Langkah,\" 2025). "
          "Lokasi paling rendah karbon (sawah, ±34 tCO_{2}/ha) justru paling mungkin terblokir status LSD, sehingga "
          "optimasi karbon saja akan memilih lahan yang tidak bisa dibebaskan; karena itu perizinan masuk ke "
          "permukaan biaya. Restorasi 3:1 lewat penanaman memangkas waktu pengembalian menjadi ±4–7 tahun, dan di "
          "sinilah Taman Kehati berguna sebagai bank restorasi. Dengan kata lain, platform menggerakkan perusahaan "
          "ke tahap teratas hierarki mitigasi: menghindari dampak sebelum *spud*, bukan mengimbanginya setelah "
          "lahan terbuka."),

    ("h2", "3.2 Dampak terhadap Kinerja Operasi"),
    ("p", "Smart Siting menyaring kendala kawasan hutan, LSD, dan biodiversitas sebelum akuisisi lahan, sehingga "
          "kandidat yang berisiko tertahan tersingkir sejak awal. Pada skala PHE, biaya platform ±Rp41 juta per "
          "sumur, sedangkan satu hari rig darat 750 HP bertarif ±USD 15.000 (±Rp244,5 juta); platform sudah impas "
          "bila rata-rata menghindarkan ±4 jam *standby* rig per sumur, atau ±8 jam bila tarif *standby* hanya "
          "separuh tarif harian. Pilot mengukurnya dengan empat KPI terhadap tahun dasar: (1) waktu penapisan "
          "kandidat lokasi (target turun ≥50%), (2) persentase lokasi terpilih yang tidak tertahan status lahan "
          "(target ≥90%), (3) hari *waiting on location* yang dihindari menurut laporan harian pengeboran, dan (4) "
          "jam-orang survei di medan berisiko per sumur. Platform menyasar bagian 617 sumur yang tertahan status "
          "lahan (hutan, LSD); rinciannya diminta ke SKK Migas pada Fase 0, sedangkan sengketa sosial dan hukum di "
          "luar jangkauannya."),

    ("h2", "3.3 Keselamatan, Kesehatan Kerja, dan Lingkungan"),
    ("p", "Survei lokasi konvensional menempatkan tim di hutan dan lereng curam dengan bahaya terjatuh, gigitan "
          "satwa berbisa, tersesat, dan kelelahan panas. Mengikuti hierarki pengendalian bahaya, platform bekerja "
          "pada tingkat eliminasi dan substitusi: kandidat disaring dari citra dan drone, sehingga survei lapangan "
          "hanya dilakukan di lokasi terpilih. Bahaya sisa dikendalikan secara administratif (SOP plot, izin kerja, "
          "sistem *buddy*, pilot drone bersertifikat) dan dengan alat pelindung diri. Untuk lingkungan, platform "
          "menurunkan karbon yang hilang, melindungi habitat bernilai tinggi, dan menyediakan bukti PROPER bahwa "
          "pembukaan lahan tetap dalam batas izin, selaras dengan SDG 9, 13, dan 15."),

    ("h2", "3.4 Keekonomian dan Model Bisnis"),
    ("p", "Asumsi model (Tabel V) berlaku untuk sumur di kawasan hutan seperti Kalimantan–Sulawesi. Di Jawa, "
          "termasuk Sukowati, nilai kas berasal dari lahan pengganti LSD dan hari tunda yang dihindari, sehingga pilot "
          "Jawa memvalidasi teknologi dan skala ekonomi dicapai di wilayah berhutan."),
    ("table", dict(
        title="Asumsi Model Keekonomian",
        widths=[4.4, 3.8, 7.8],
        rows=[
            ["Parameter", "Dasar (rentang)", "Dasar penetapan"],
            ["Luas hutan yang dihindari", "1,5 ha/sumur (0,5–3,0)", "Asumsi; *pad* 1–4,4 ha (\"Tiga Sumur,\" 2026)"],
            ["Tarif PNBP kawasan hutan", "Rp6,6 juta/ha/th (2,2–26,4)",
             "Contoh migas di hutan lindung (Pemerintah Republik Indonesia, 2024)"],
            ["Sisa umur izin yang dihemat", "10 tahun (5–20)", "Asumsi"],
            ["Rehabilitasi/kompensasi", "Rp25 juta/ha (10–50)", "Asumsi; perlu standar biaya resmi"],
            ["Emisi yang dihindari", "707 tCO_{2}/sumur (200–1.200)", "Tabel IV"],
            ["Harga bayangan karbon", "Rp80.000/t (40.000–208.600)",
             "IDXCarbon Oktober 2026 (Bursa Efek Indonesia, 2026)"],
            ["Sumur ter-siting per tahun", "Pilot 10; PHE 80", "±10% dari ±800 sumur PHE per tahun"],
            ["CAPEX pilot", "Rp1,25 M",
             "60 plot × Rp10 juta; drone + perangkat lunak Rp126 juta; pengembangan Rp500 juta"],
            ["OPEX pilot", "Rp0,70 M per tahun",
             "*Cloud* Rp123 juta; 2 analis Rp350 juta; ukur ulang plot Rp200 juta; drone Rp27 juta"],
            ["CAPEX/OPEX skala PHE", "Rp3,0 M / Rp2,5 M per tahun", "3 tim regional (rincian di Lampiran A)"],
        ],
        center_cols=[1],
        note="M = miliar Rupiah. Diskonto 10%, horizon 5 tahun, kurs Rp16.300/USD.")),
    ("p", "Pada kasus dasar, setiap sumur menghindari PNBP bernilai kini ±Rp60,8 juta (1,5 ha × Rp6,6 juta selama "
          "10 tahun) dan rehabilitasi atau kompensasi ±Rp37,5 juta, sehingga nilai kasnya ±Rp98,3 juta per "
          "sumur; nilai bayangan 707 tCO_{2} menambah ±Rp56,6 juta. Tabel VI merangkum hasilnya."),
    ("table", dict(
        title="Hasil Model Keekonomian Ilustratif",
        widths=[4.6, 2.8, 2.8, 3.2, 2.6],
        rows=[
            ["Skenario", "Nilai kas per sumur", "NPV 5 th (kas)", "NPV 5 th (kas + karbon)", "Payback (kas)"],
            ["Skala pilot, hutan (10 sumur/th)", "Rp98,3 juta", "−Rp0,18 M", "+Rp1,97 M", "4,4 tahun"],
            ["PHE, rendah (40 sumur/th)", "Rp9,2 juta", "−Rp11,1 M", "−Rp9,9 M", "Tidak kembali"],
            ["PHE, dasar (80 sumur/th)", "Rp98,3 juta", "Rp17,3 M", "Rp34,5 M", "0,6 tahun"],
            ["PHE, tinggi (160 sumur/th)", "Rp318,6 juta", "Rp180,7 M", "Rp332,6 M", "<1 tahun"],
        ],
        center_cols=[1, 2, 3, 4], bold_rows=[3],
        note="Skenario rendah dan tinggi menggeser parameter Tabel V ke batas rentangnya secara bersamaan, kecuali "
             "tarif PNBP skenario tinggi yang tetap Rp6,6 juta (kelas L1). Skala pilot memakai 10 sumur di hutan, "
             "bukan Sukowati (Jawa). M = miliar Rupiah.")),
    ("p", "Titik impas tercapai pada ±33 sumur ter-siting per tahun di skala PHE dan ±10 sumur pada skala pilot di "
          "kawasan hutan; satu wilayah kerja saja belum cukup. Gambar 2 menunjukkan bahwa NPV paling sensitif "
          "terhadap tarif PNBP, luas hutan yang dihindari, dan jumlah sumur, dan baru negatif bila luas hutan yang "
          "dihindari di bawah ±0,63 ha per sumur. Dalam simulasi Monte Carlo, peluang NPV positif {MC_P}%, atau "
          "{MC_P_L1}% bila tarif dibatasi kelas L1 (Lampiran A), sehingga tarif resmi dan jejak sumur aktual perlu "
          "diverifikasi lebih dulu di pilot."),
    ("fig", "fig02_tornado.png", 11.0,
     "Sensitivitas NPV lima tahun (arus kas saja) pada skala PHE; setiap baris mengubah satu parameter dan menahan "
     "parameter lain pada kasus dasar."),
    ("p", "Kasus dasar belum menghitung *standby* rig yang dihindari, padahal biaya tahunan pilot hanya setara ±4,2 "
          "hari *standby* rig, dan di skala PHE biaya platform kurang dari 0,1% biaya satu sumur pengembangan, "
          "misalnya USD 3,18 juta untuk KRG-042 Limau (\"SKK Migas: Pengeboran Sumur Migas di Limau,\" n.d.). "
          "Menghindari 4 jam *standby* per sumur saja menaikkan NPV menjadi Rp29,7 miliar. Biaya platform setara "
          "±Rp58.200 per tCO_{2} yang dihindari, di bawah harga IDXCarbon Rp80.000/t, dan setelah dikurangi arus kas "
          "yang dihindari biaya abatemennya negatif (−Rp80.900/tCO_{2}): penurunan emisi ini menghemat uang. Kredit "
          "karbon tidak dijadikan tumpuan karena IDXCarbon hanya memperdagangkan 169.404 tCO_{2}e pada "
          "Januari–Oktober 2026, tanpa unit berbasis alam (Bursa Efek Indonesia, 2026)."),
    ("p", "Model bisnisnya bertahap. Pada Fase 1–2, platform adalah layanan internal PHE yang biayanya (±Rp41 juta "
          "per sumur) dibebankan ke anggaran sumur sebagai *charge-back*. Setelah TRL 7, platform dapat dilisensikan "
          "ke KKKS darat lain dengan harga di antara biaya dan nilai kas per sumur; lisensi Rp60 juta per sumur "
          "menambah NPV ±Rp{LIC_NPV} miliar. Rekening restorasi sukarela menjadi opsi ketiga setelah pasar karbon "
          "berbasis alam terbentuk. Kanvas model bisnis, arus kas tahunan, dan nilai ambang ada di Lampiran A."),

    ("h2", "3.5 Kesiapan Teknologi dan Rencana Implementasi"),
    ("p", "Platform kini berada pada *Technology Readiness Level* (TRL) 3–4: prototipe dasbor lapisan peta sudah "
          "berjalan (kehaticarbonindonesia.lovable.app), sedangkan Smart Siting dan Well Carbon Ledger baru "
          "tervalidasi analitis. Gambar 3 memuat empat fase dan target TRL-nya. *Quick win*-nya adalah Fase 0 yang "
          "hanya memakai data publik untuk menguji Smart Siting dan Ledger secara retrospektif; pilot di Sukowati dan "
          "Cepu/Nglobo membawa platform ke TRL 6, integrasi PHE ke TRL 7, dan kesiapan *offset* ke TRL 8. Sukowati "
          "dipilih karena memiliki sumur darat aktif, program Kehati dengan target perluasan kawasan konservasi "
          "4,4 ha, dan inisiatif penurunan emisi (Pertamina Hulu Energi [PHE], n.d.-b). Replikasi cepat karena citra "
          "satelit mencakup seluruh Indonesia; wilayah baru cukup menambah plot dan data izin."),
    ("fig", "fig03_gantt.png", 13.6,
     "Jadwal implementasi bertahap dan target TRL; belah ketupat menandai tonggak keputusan lanjut atau berhenti."),

    ("h2", "3.6 Kolaborasi dan Pengembangan Sumber Daya Manusia"),
    ("p", "Platform hanya bernilai bila fungsi yang selama ini terpisah berbagi satu basis data spasial, inti tema "
          "*One Alliance*. Tabel VII memetakan peran dan manfaat setiap pihak agar kolaborasi tidak bergantung pada "
          "niat baik."),
    ("table", dict(
        title="Peran dan Manfaat Pemangku Kepentingan",
        widths=[4.6, 2.6, 4.3, 4.5],
        rows=[
            ["Pihak", "Peran", "Kontribusi", "Manfaat yang diterima"],
            ["Pengeboran dan perencanaan sumur PHE", "Pengguna utama", "Kandidat lokasi, target sumur",
             "Lokasi bebas kendala, tunda turun"],
            ["HSSE, pertanahan, dan perizinan PHE", "Pengguna", "Status lahan, poligon izin",
             "Penapisan dini, bukti kepatuhan"],
            ["Pertamina Drilling", "Penyedia data", "Solar dan hari bor per rig", "Buku karbon per rig"],
            ["SKK Migas, Kemenhut, ATR/BPN", "Regulator", "Poligon hutan, LSD, KKPR", "Perizinan lebih terukur"],
            ["BRIN, BIG, perguruan tinggi", "Mitra ilmiah", "Plot, validasi model", "Data dan publikasi"],
            ["Perhutani, pemda, masyarakat", "Mitra restorasi", "Lahan, tenaga tanam", "Kerja hijau, jasa ekosistem"],
        ])),
    ("p", "SDM dikembangkan dalam tiga jenjang: pelatihan dasbor satu hari bagi perencana sumur dan HSSE, "
          "pelatihan lima hari pengukuran plot dan operasi drone bagi tim regional, serta magang tiga bulan "
          "pemodelan GeoAI bagi analis bersama mitra kampus. Platform diajukan melalui *Continuous Improvement "
          "Program* (CIP) PHE (PHE, n.d.-a), sehingga setiap regional yang mereplikasinya tercatat sebagai gugus "
          "inovasi."),

    ("h2", "3.7 Risiko dan Mitigasi"),
    ("p", "Tabel VIII memetakan risiko menurut kemungkinan (K) dan dampak (D); risiko tertinggi, akses data, menjadi "
          "alasan Fase 0 memakai data publik."),
    ("table", dict(
        title="Matriks Risiko Utama dan Mitigasinya",
        widths=[6.0, 0.7, 0.7, 1.3, 7.3],
        rows=[
            ["Risiko", "K", "D", "Tingkat", "Mitigasi"],
            ["Data koordinat sumur, izin, dan LSD terbatas", "4", "4", "Tinggi",
             "Fase 0 data publik; minta data resmi PHE dan ATR/BPN"],
            ["Model bias atau data lapangan lama salah hitung", "3", "3", "Sedang",
             "Plot Kehati dan wilayah kerja; hitung ulang data mentah"],
            ["Lokasi tak sesuai target bawah permukaan", "2", "4", "Sedang",
             "Kendala radius pengeboran berarah; cek *drilling engineer*"],
            ["Regulasi berubah (tarif PNBP, aturan *offset*)", "3", "3", "Sedang",
             "Parameter berversi; kasus dasar tanpa kredit karbon"],
            ["Tuduhan *greenwashing* atas klaim restorasi wajib", "2", "5", "Sedang",
             "Rekening wajib dan sukarela dipisah; batas bawah selang"],
            ["Kebocoran data lokasi sumur yang rahasia", "2", "4", "Sedang",
             "Di lingkungan TI PHE; akses berbasis peran, log audit"],
            ["Insiden K3 saat survei plot dan terbang drone", "2", "3", "Sedang",
             "SOP plot, izin kerja, pilot bersertifikat, sistem *buddy*"],
            ["Keputusan AI sulit diaudit", "2", "2", "Rendah",
             "AI hanya merekomendasi; keputusan oleh manusia"],
        ],
        center_cols=[1, 2, 3],
        note="K = kemungkinan, D = dampak, skala 1–5 (penilaian penulis). Tingkat tinggi bila K × D ≥ 15, sedang "
             "6–14, dan rendah ≤ 5.")),

    ("h2", "3.8 Keterbatasan"),
    ("p", "Ada empat keterbatasan: (1) studi kasus memakai stok per kelas FRL tanpa karbon tanah, sehingga utang "
          "karbon adalah estimasi bawah; (2) tarif PNBP diambil dari contoh dalam penjelasan PP 36/2024, bukan tabel "
          "lampirannya; (3) biaya rehabilitasi Rp25 juta/ha belum berdasar standar biaya resmi; dan (4) stok Taman "
          "Kehati hasil reanalisis adalah batas bawah karena tinggi pohon belum diukur. Fase 0 menutup keempatnya."),

    # ================================================================== 4
    ("h1", "4. KESIMPULAN"),
    ("p", "Dekarbonisasi pengeboran paling efektif dimulai dari keputusan pertama, yaitu pemilihan lokasi sebelum "
          "*spud*: karbon lahan yang dapat dihindari melebihi seluruh emisi solar rig, dan permukaan biaya dalam "
          "Rupiah membuat karbon, biodiversitas, dan perizinan sebanding. Valuasi manual Taman Kehati dapat meleset "
          "sedikitnya 29 kali, sehingga gerbang validasi adalah syarat. Platform layak pada skala PHE (NPV ±Rp17,3 "
          "miliar, titik impas ±33 sumur per tahun, peluang NPV positif {MC_P_L1}–{MC_P}%), impas bila menghindarkan "
          "±4 jam *standby* rig per sumur, dan menurunkan emisi dengan biaya abatemen negatif. Kami menyarankan: (1) "
          "Fase 0 retrospektif untuk memverifikasi tarif PNBP, jejak sumur, dan tinggi pohon Kehati; (2) pilot "
          "Sukowati sebagai dasar replikasi; (3) permintaan data izin dan LSD resmi ke SKK Migas dan ATR/BPN; serta "
          "(4) pengajuan lewat CIP agar pengeboran, HSSE, pertanahan, dan keberlanjutan berbagi satu basis data."),
]


def _fill_model_numbers():
    """Numbers in {BRACES} come straight from economics.py so text and model cannot drift apart."""
    import economics as E
    mc, mc1 = E.monte_carlo(), E.monte_carlo(tau_max=E.P["tau"][1])
    vals = dict(MC_P=E.num(mc["p_pos"] * 100, 0), MC_P50=E.num(mc["p50"], 1),
                MC_P_L1=E.num(mc1["p_pos"] * 100, 0), LIC_NPV=E.num(E.licensing()["npv"] / 1e3, 1))
    for i, b in enumerate(BODY):
        if b[0] == "p":
            text = b[1]
            for k, v in vals.items():
                text = text.replace("{" + k + "}", v)
            BODY[i] = ("p", text)


_fill_model_numbers()
from appendix import APPENDIX  # noqa: E402  (Lampiran A; built from economics.py)
