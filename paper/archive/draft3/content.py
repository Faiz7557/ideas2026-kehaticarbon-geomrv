"""Single source of the paper's text. Edit here, then run: python build.py

Inline markup: **bold**, *italic*, ^{sup}, _{sub}. Straight double quotes become curly quotes.
Block types (in BODY):
  ("h1", text) / ("h2", text)            section headings
  ("p", text)                             justified body paragraph
  ("eq", text, number)                    display equation, right-aligned number
  ("fig", file, width_cm, caption)        figure; numbered "Gambar n." automatically
  ("table", dict)                         IEEE-style table; numbered "TABEL I, II, ..." automatically
      dict keys: title, widths (cm), rows (first row = header), note (optional), center_cols (optional),
                 bold_rows (optional row indexes to bold)
"""

TITLE = ("KehatiCarbon GeoMRV: GeoAI untuk Pengeboran Rendah Karbon "
         "dari Pemilihan Lokasi hingga Restorasi Lahan")
AUTHORS = "Tomy Alvindo Danu Argo^{1*}, Faiz Iqbal I'tishom^{2}, M. Devian Rhefanza Rafi Zackary^{2}"
AFFILIATIONS = ["^{1}Program Studi Keselamatan dan Kesehatan Kerja, Universitas Airlangga",
                "^{2}Program Studi Teknologi Sains Data, Universitas Airlangga"]
EMAIL = "Email: tomyalvindoda123@gmail.com"

ABSTRACT = "Pengeboran darat Indonesia menghadapi target ratusan sumur per tahun, sementara kendala lahan secara nasional menahan 617 dari 832 sumur eksploitasi rencana 2026. Pada sumur di lahan bervegetasi, jejak karbon lebih banyak ditentukan oleh pembukaan *well pad* dan jalan akses daripada oleh solar rig, tetapi komponen ini belum dikelola alat digital yang terintegrasi. Paper ini mengusulkan KehatiCarbon GeoMRV, platform *Geospatial Artificial Intelligence* (GeoAI) dan *Digital Monitoring, Reporting, and Verification* (MRV) untuk seluruh siklus hidup sumur. Lima modulnya mencakup *baseline* karbon-biodiversitas dari fusi Sentinel-1, Sentinel-2, dan GEDI yang dikalibrasi plot Taman Kehati; *Smart Siting* berbasis permukaan biaya dalam Rupiah; *Footprint Watch* untuk pembukaan lahan di luar izin; *Well Carbon Ledger* untuk utang karbon per sumur; serta *Restoration MRV*. Studi kasus ilustratif menunjukkan bahwa pembukaan lahan 4 ha di hutan tanaman dan kebun campur melepas ±1.261 tCO_{2}, hampir enam kali emisi solar rig (±214 tCO_{2}), dan pemilihan lokasi teroptimasi memangkas utang karbon ±48%. Dari penghindaran PNBP penggunaan kawasan hutan dan kewajiban rehabilitasi saja, NPV lima tahun mencapai ±Rp17,3 miliar pada skala 80 sumur per tahun dengan titik impas ±33 sumur, sementara biaya platform per sumur setara ±4 jam tarif harian rig. Platform berada pada TRL 3–4 dan dirancang mencapai TRL 6 melalui pilot di Lapangan Sukowati, Bojonegoro."
KEYWORDS = "GeoAI, Digital MRV, pemilihan lokasi sumur, utang karbon, keanekaragaman hayati."

BODY = [
    # ------------------------------------------------------------------ 1
    ("h1", "1. PENDAHULUAN"),
    ("p", "Pertamina Hulu Energi (PHE) menargetkan sekitar 800 sumur pengembangan pada 2026 (\"PHE Target Lakukan "
          "Eksploitasi,\" 2026), tetapi lahan menjadi penghambatnya. Secara nasional, hingga "
          "Juni 2026 SKK Migas melaporkan baru 215 dari 832 sumur eksploitasi dalam rencana kerja 2026 yang dibor; 617 sumur lainnya tertahan kendala nonteknis, terutama izin pembebasan "
          "lahan (\"SKK Migas Keluhkan Izin Lahan,\" 2026). Padahal 824 dari 832 sumur tersebut sudah memiliki "
          "persetujuan UKL-UPL (\"SKK Migas Kawal Perizinan,\" 2026). Hambatan utamanya bukan dokumen lingkungan, "
          "melainkan status dan ketersediaan lahan. Di Bojonegoro, sumur eksplorasi Banyugeni-001 (3,5 ha) dan dua "
          "proyek lain tertahan karena lokasinya berada di lahan sawah dilindungi (LSD) (\"Tiga Sumur Migas "
          "Terhambat,\" 2026), sedangkan di Kalimantan–Sulawesi banyak lokasi pengeboran berada di kawasan hutan "
          "(\"SKK Migas Targetkan Pengeboran,\" 2024). Bila rig sudah dikontrak, lokasi yang belum siap muncul "
          "sebagai waktu tunggu lokasi (*waiting on location*) dan *standby* rig yang tercatat sebagai waktu "
          "nonproduktif (NPT), sekaligus menunda produksi."),
    ("p", "Tekanan kedua adalah dekarbonisasi. Pertamina menegaskan target *Net Zero Emission* 2060 atau lebih cepat "
          "(\"Pertamina Tegaskan Komitmen,\" 2025), dan dekarbonisasi pengeboran selama ini berfokus pada rig, "
          "misalnya elektrifikasi dan pencampuran gas. Akan tetapi, pada sumur di lahan bervegetasi, karbon yang hilang "
          "saat lahan dibuka untuk *well pad* dan jalan akses dapat jauh melampaui emisi rig, dan komponen ini hampir "
          "tidak pernah dihitung per sumur. Satu situs sumur darat memerlukan ±2,0–3,2 ha termasuk jalan (American "
          "Geosciences Institute, 2018). Bila berada di kawasan hutan, setiap hektare dikenai Penerimaan Negara Bukan "
          "Pajak (PNBP) setiap tahun selama Persetujuan Penggunaan Kawasan Hutan (PPKH) berlaku (Pemerintah Republik "
          "Indonesia, 2024; Kementerian Kehutanan, 2025)."),
    ("p", "Saat ini pemilihan lokasi, pemantauan jejak lahan, akuntansi emisi, dan pembuktian restorasi ditangani "
          "fungsi berbeda dengan data terpisah. Paper ini mengusulkan KehatiCarbon GeoMRV, platform GeoAI dan "
          "Digital MRV yang menyatukan keempatnya sepanjang siklus hidup sumur, dengan Taman Keanekaragaman Hayati "
          "(Kehati) sebagai situs kalibrasi model sekaligus bank restorasi. Kontribusinya ada tiga: (1) permukaan "
          "biaya pemilihan lokasi yang seluruh sukunya bersatuan Rupiah, sehingga karbon, biodiversitas, dan risiko "
          "perizinan dapat dibandingkan langsung; (2) buku karbon per sumur yang menyatukan karbon lahan dan emisi "
          "rig; serta (3) analisis keekonomian dan rencana implementasi yang dapat diuji dalam satu siklus anggaran."),

    # ------------------------------------------------------------------ 2
    ("h1", "2. TINJAUAN PUSTAKA DAN KESENJANGAN"),
    ("p", "Estimasi karbon hutan di Indonesia mengikuti rantai baku: pengukuran plot bersarang SNI 7724:2011 (Badan "
          "Standardisasi Nasional, 2011), persamaan alometrik pantropis (Chave et al., 2014), konversi biomassa ke "
          "karbon dengan fraksi 0,47, dan nilai stok per kelas tutupan lahan dari *Forest Reference Level* (FRL) "
          "nasional (Kementerian Lingkungan Hidup dan Kehutanan [KLHK], 2022). Ploton et al. (2020) "
          "menunjukkan bahwa validasi non-spasial dapat melebih-lebihkan kinerja model biomassa, sehingga validasi "
          "spasial wajib dipakai sebelum peta digunakan untuk keputusan."),
    ("table", dict(
        title="Posisi KehatiCarbon GeoMRV terhadap Solusi yang Ada (Penilaian Penulis)",
        widths=[5.0, 2.7, 2.7, 2.5, 3.1],
        rows=[
            ["Kategori solusi", "Siting pra-pengeboran", "Pantau batas izin", "Utang karbon per sumur",
             "MRV restorasi"],
            ["Penapisan risiko biodiversitas (IBAT, RepRisk)", "Sebagian (*buffer* 10 km)", "–", "–", "–"],
            ["Penyedia data dMRV kredit karbon (Sylvera, Kanop, Chloris)", "–", "–", "–", "Ya (proyek kredit)"],
            ["Pemantauan tutupan lahan (Global Forest Watch, SIMONTANA)", "–", "Sebagian (tanpa poligon izin)", "–",
             "Sebagian"],
            ["Dekarbonisasi rig (elektrifikasi, *gas blending*)", "–", "–", "Emisi rig saja", "–"],
            ["KehatiCarbon GeoMRV (usulan)", "Ya, LCP dalam Rupiah", "Ya, ≤12 hari", "Lahan + rig",
             "Ya, wajib vs sukarela"],
        ],
        center_cols=[1, 2, 3, 4], bold_rows=[5])),
    ("p", "Untuk pemilihan lokasi infrastruktur, analisis *least-cost path* (LCP) di atas permukaan biaya "
          "multikriteria sudah mapan; pada jalur pipa gas Muş, Turki, metode ini menurunkan biaya ±20% dibanding rute "
          "manual (Durmaz et al., 2019). Namun, seperti terlihat pada Tabel I, solusi yang ada menangani potongan "
          "masalah secara terpisah. Penulis tidak menemukan studi yang memasukkan stok karbon ke permukaan biaya "
          "*well pad*, lalu menautkannya ke buku karbon per sumur dan pemantauan restorasi."),

    # ------------------------------------------------------------------ 3
    ("h1", "3. KONSEP DAN METODOLOGI"),
    ("p", "Gambar 1 menunjukkan arsitektur platform. Lapisan *baseline* yang lolos gerbang validasi dipakai bersama poligon izin oleh tiga modul fase, dan Modul 4 mencatat utang serta pengembalian karbon tiap sumur. Plot restorasi dari Modul 5 dipakai lagi sebagai data kalibrasi Modul 1, jadi setiap lokasi yang direstorasi menambah data latih."),
    ("h2", "3.1 Modul 1: GeoAI Carbon-Biodiversity Baseline"),
    ("p", "Model memprediksi biomassa di atas permukaan (AGB) per piksel 10 m dari fusi Sentinel-1 (tembus awan), "
          "Sentinel-2, serta produk GEDI L4B dan ESA CCI Biomass sebagai *prior*, memakai Random Forest/XGBoost. "
          "*Quantile regression forest* menghasilkan selang prediksi 5–95% per piksel. Label latih berasal dari plot "
          "SNI 7724 di Taman Kehati dan di lanskap wilayah kerja (jati, kebun campur, tegalan), agar model tidak bias "
          "akibat perbedaan tipe vegetasi. Biomassa pohon dihitung dengan Persamaan (1) dan dikonversi dengan "
          "Persamaan (2):"),
    ("eq", "AGB = 0,0673 × (ρ · H · D^{2})^{0,976}", 1),
    ("eq", "C = (AGB + BGB) × 0,47;     CO_{2} = C × 44/12", 2),
    ("p", "dengan AGB dalam kg per pohon, ρ berat jenis kayu (g/cm^{3}), H tinggi (m), D diameter setinggi dada (cm), "
          "dan BGB = R · AGB biomassa akar dengan rasio akar-tajuk R menurut zona ekologi (Chave et al., 2014; "
          "Intergovernmental Panel on Climate Change [IPCC], 2019). Peta hanya diteruskan bila lolos **gerbang "
          "validasi**: validasi silang blok spasial dengan target R^{2} ≥ 0,6 dan ≥90% plot uji berada di dalam selang "
          "prediksi 90%, disertai pelaporan RMSE dan bias. Bila gagal, sistem memakai nilai stok per kelas FRL sebagai "
          "cadangan. Indeks Shannon-Wiener (H') dan Margalef dihitung dari data spesies plot untuk lapisan "
          "biodiversitas."),

    ("h2", "3.2 Modul 2: Smart Siting"),
    ("p", "Setiap sel lahan diberi biaya per hektare dalam Rupiah, lalu biaya setiap kandidat lokasi *s* (*pad* "
          "beserta jalan aksesnya) dihitung sebagai jumlah biaya sel yang terganggu:"),
    ("eq", "c_{i} = PNBP_{i} + p_{c} · ΔCO_{2,i} + R_{LSD,i} + V_{bio} · I_{b,i} + K_{i};     "
           "C(s) = Σ_{i∈s} c_{i} · a_{i}", 3),
    ("p", "dengan PNBP_{i} nilai kini PNBP penggunaan kawasan hutan, p_{c} harga bayangan karbon (Rp/tCO_{2}), "
          "ΔCO_{2,i} karbon yang hilang per hektare bila sel dibuka, R_{LSD,i} biaya lahan pengganti bila sel berstatus "
          "LSD (usulan SKK Migas: tiga kali luas), V_{bio} nilai jasa ekosistem biodiversitas Rp8.874.300/ha yang "
          "dicontohkan dalam PP 36/2024 (Pemerintah Republik Indonesia, 2024), I_{b,i} indeks biodiversitas relatif "
          "(0–1, dari H' dan sebaran spesies), K_{i} biaya konstruksi, dan a_{i} luas terganggu di sel i. Dengan "
          "demikian, seluruh suku bersatuan Rupiah. Jalur jalan akses dicari dengan algoritma Dijkstra di atas "
          "permukaan ini. Faktor sosial yang tidak dapat dirupiahkan, seperti permukiman dan situs budaya, menjadi "
          "kendala keras, dan kandidat dibatasi radius jangkauan pengeboran berarah ke target bawah permukaan. "
          "Luarannya tiga alternatif lokasi, masing-masing dengan Δha hutan, Δha LSD, ΔtCO_{2}, dan ΔRp."),

    ("fig", "fig01_arsitektur.png", 14.6,
     "Arsitektur KehatiCarbon GeoMRV sepanjang siklus hidup sumur; panah ungu adalah aliran data ke buku karbon."),


    ("h2", "3.3 Modul 3: Footprint Watch dan Modul 4: Well Carbon Ledger"),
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
          "n.d.), A_{r} luas restorasi, dan s laju serapan karbon (IPCC, 2019). Laju konstan bersifat optimistis "
          "untuk tegakan berumur lebih dari 20 tahun, sehingga pilot memakai kurva laju berbasis umur."),

    ("h2", "3.4 Modul 5: Restoration MRV dan Kesiapan Offset"),
    ("p", "Keberhasilan restorasi diukur dengan indikator resmi, yaitu kerapatan 625–1.100 batang/ha dan persentase "
          "tumbuh minimal 75% (KLHK, 2021), yang dihitung dari foto drone dan dicek dengan plot. Platform memisahkan "
          "**rekening restorasi wajib** (rehabilitasi daerah aliran sungai, kompensasi, dan pemulihan lokasi "
          "pascaoperasi menurut KESDM, 2018) dari **rekening sukarela** yang melebihi kewajiban. Hanya rekening "
          "sukarela yang dapat diajukan sebagai *offset*, dan jumlah karbonnya diambil dari batas bawah selang "
          "prediksi agar konservatif. Jalur sertifikasinya mengikuti kerangka Nilai Ekonomi Karbon dalam Perpres "
          "110/2025, yang mencabut Perpres 98/2021 (Pemerintah Republik Indonesia, 2025)."),

    # ------------------------------------------------------------------ 4
    ("h1", "4. DAMPAK TERHADAP OPERASI, HSSE, DAN LINGKUNGAN"),
    ("h2", "4.1 Studi Kasus Ilustratif: Utang Karbon Satu Sumur"),
    ("p", "Ilustrasi memakai sumur dengan jejak 4 ha (*pad* 2,5 ha dan jalan 1,5 ha), separuh hutan tanaman (100,4 tC/ha) dan separuh kebun campur (77,6 tC/ha), dengan stok tanah terbuka 3,0 tC/ha (KLHK, 2022); rig memakai 4.000 L solar per hari selama 20 hari. Smart Siting menggeser lokasi ke luar LSD dan memperpendek jalan sehingga jejak menjadi 3,5 ha (0,5 ha hutan tanaman, 1,0 ha kebun campur, dan 2,0 ha tegalan 16,9 tC/ha). Laju serapan mengikuti IPCC (2019): 5,5 tCO_{2}/ha/tahun untuk regenerasi alami dan 18,4 tCO_{2}/ha/tahun untuk penanaman. Hasilnya disajikan pada Tabel II."),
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
    ("p", "Tabel II memperlihatkan bahwa karbon lahan hampir enam kali emisi solar rig. Penghematan dari siting (±707 tCO_{2}) bahkan 3,3 kali seluruh emisi solar sumur itu, jadi menghapus seluruh konsumsi solar pun tidak menyamai efek memindahkan lokasi. Angka ini juga hampir separuh penurunan emisi rig kumulatif yang dilaporkan Pertamina Drilling, yaitu 1.550 tCO_{2}e hingga 2024 (\"Pertamina Drilling Perkuat Langkah,\" 2025). Lokasi paling rendah karbon (sawah, ±34 tCO_{2}/ha) justru paling mungkin terblokir status LSD, sehingga optimasi karbon saja akan memilih lahan yang tidak bisa dibebaskan; karena itu perizinan masuk ke permukaan biaya. Restorasi 3:1 lewat penanaman memangkas waktu pengembalian dari puluhan tahun menjadi ±4–7 tahun, dan di sinilah Taman Kehati berguna sebagai bank restorasi."),

    ("h2", "4.2 Dampak terhadap Kinerja Operasi"),
    ("p", "Smart Siting menyaring kendala kawasan hutan, LSD, dan biodiversitas sebelum akuisisi lahan, sehingga kandidat yang berisiko tertahan tersingkir sejak awal dan jadwal rig tidak bergantung pada lokasi bermasalah. Pada skala PHE, biaya platform ±Rp41 juta per sumur, sedangkan satu hari rig darat 750 HP bertarif ±USD 15.000 (±Rp244,5 juta). Artinya, platform sudah impas bila rata-rata menghindarkan ±4 jam *standby* rig per sumur, atau ±8 jam bila tarif *standby* hanya separuh tarif harian. Pilot mengukurnya dengan tiga KPI terhadap tahun dasar: (1) waktu penapisan kandidat lokasi (target turun ≥50%), (2) persentase lokasi terpilih yang tidak tertahan status lahan (target ≥90%), dan (3) hari *waiting on location* yang dihindari menurut laporan harian pengeboran. Sebagian dari 617 sumur yang tertahan terkendala masalah sosial dan hukum, dan itu di luar jangkauan platform ini."),

    ("h2", "4.3 Keselamatan, Kesehatan Kerja, dan Lingkungan"),
    ("p", "Dari sisi keselamatan dan kesehatan kerja (K3), survei di hutan dan lereng curam berisiko terjatuh, gigitan satwa, dan kelelahan panas; penginderaan jauh dan drone memangkas jam kerja di medan tersebut, sedangkan plot yang tetap diukur mengikuti SOP lapangan dan drone diterbangkan pilot bersertifikat. Untuk lingkungan, platform menurunkan karbon yang hilang, melindungi habitat bernilai biodiversitas tinggi, dan menyediakan bukti terdokumentasi untuk audit lingkungan dan PROPER, termasuk bukti bahwa pembukaan lahan tetap di dalam batas izin."),

    # ------------------------------------------------------------------ 5
    ("h1", "5. ANALISIS KEEKONOMIAN"),
    ("p", "Nilai platform dihitung per sumur yang lokasinya dioptimasi dan dipisahkan menjadi arus kas yang dihindari (PNBP penggunaan kawasan hutan serta rehabilitasi atau kompensasi) dan nilai bayangan karbon; penghindaran *standby* rig dan produksi tertunda tidak dimasukkan karena datanya paling lemah. Asumsi utama ada pada Tabel III. Model ini berlaku untuk sumur di kawasan hutan seperti Kalimantan–Sulawesi. Di Jawa, termasuk pilot Sukowati, nilai kas berasal dari biaya lahan pengganti LSD (usulan 3:1) dan hari tunda yang dihindari, yang dikalibrasi pada Fase 0. Pilot Jawa berfungsi untuk validasi teknis, sedangkan skala ekonomi dicapai di wilayah berhutan."),
    ("table", dict(
        title="Asumsi Model Keekonomian",
        widths=[4.2, 4.4, 7.4],
        rows=[
            ["Parameter", "Dasar (rentang)", "Dasar penetapan"],
            ["Luas kawasan hutan yang dihindari", "1,5 ha/sumur (0,5–3,0)", "Asumsi; *pad* 1–4,4 ha (\"Tiga Sumur,\" 2026)"],
            ["Tarif PNBP penggunaan kawasan hutan", "Rp6,6 juta/ha/th (2,2–26,4)",
             "Contoh migas di hutan lindung (Pemerintah Republik Indonesia, 2024)"],
            ["Sisa umur izin yang dihemat", "10 tahun (5–20)", "Asumsi"],
            ["Biaya rehabilitasi/kompensasi", "Rp25 juta/ha (10–50)", "Asumsi; perlu standar biaya resmi"],
            ["Emisi yang dihindari", "707 tCO_{2}/sumur (200–1.200)", "Tabel II"],
            ["Harga bayangan karbon", "Rp80.000/t (40.000–208.600)", "IDXCarbon Oktober 2026 (Bursa Efek Indonesia, 2026)"],
            ["Sumur dengan siting baru per tahun", "Pilot 10; PHE 80", "±10% dari ±800 sumur PHE per tahun"],
            ["CAPEX pilot", "Rp1,25 M", "60 plot × Rp10 juta; drone dan perangkat lunak Rp126 juta; pengembangan Rp500 juta"],
            ["OPEX pilot", "Rp0,70 M per tahun", "*Cloud* Rp123 juta; 2 analis Rp350 juta; ukur ulang 20 plot Rp200 juta; drone Rp30 juta"],
            ["CAPEX/OPEX skala PHE", "Rp3,0 M / Rp2,5 M per tahun", "3–4 tim regional"],
        ],
        center_cols=[1],
        note="M = miliar Rupiah. Diskonto 10%, horizon 5 tahun, kurs Rp16.300/USD.")),
    ("p", "Pada kasus dasar, setiap sumur menghindari PNBP bernilai kini ±Rp60,8 juta (1,5 ha × Rp6,6 juta selama "
          "10 tahun) dan rehabilitasi atau kompensasi ±Rp37,5 juta, sehingga nilai kasnya ±Rp98,3 juta per "
          "sumur; nilai bayangan 707 tCO_{2} menambah ±Rp56,6 juta. Tabel IV merangkum hasilnya."),
    ("table", dict(
        title="Hasil Model Keekonomian Ilustratif",
        widths=[4.6, 2.8, 2.8, 3.2, 2.6],
        rows=[
            ["Skenario", "Nilai kas per sumur", "NPV 5 th (kas)", "NPV 5 th (kas + karbon)", "Payback (kas)"],
            ["Pilot, dasar (10 sumur/th)", "Rp98,3 juta", "−Rp0,18 M", "+Rp1,97 M", "4,4 tahun"],
            ["PHE, rendah (40 sumur/th)", "Rp9,2 juta", "−Rp11,1 M", "−Rp9,9 M", "Tidak kembali"],
            ["PHE, dasar (80 sumur/th)", "Rp98,3 juta", "Rp17,3 M", "Rp34,5 M", "0,6 tahun"],
            ["PHE, tinggi (160 sumur/th)", "Rp318,6 juta", "Rp180,7 M", "Rp332,6 M", "<1 tahun"],
        ],
        center_cols=[1, 2, 3, 4], bold_rows=[3],
        note="Skenario rendah dan tinggi menggeser seluruh parameter Tabel III ke batas rentangnya secara "
             "bersamaan. M = miliar Rupiah.")),
    ("p", "Titik impas tercapai pada ±33 sumur ter-siting per tahun di skala PHE dan ±10 sumur di skala pilot. Satu wilayah kerja saja belum cukup; kasus bisnisnya baru terbentuk lewat replikasi. Gambar 2 menunjukkan bahwa NPV paling sensitif terhadap tarif PNBP, luas hutan yang dihindari, dan jumlah sumur. NPV hanya menjadi negatif bila luas hutan yang dihindari turun ke 0,5 ha per sumur, sehingga tarif resmi dan jejak sumur aktual perlu diverifikasi lebih dulu di pilot."),
    ("fig", "fig02_tornado.png", 12.5,
     "Sensitivitas NPV lima tahun (arus kas saja) pada skala PHE; setiap baris mengubah satu parameter dan menahan "
     "parameter lain pada kasus dasar."),
    ("p", "Kasus dasar belum menghitung *standby* rig yang dihindari, padahal biaya tahunan pilot hanya setara ±4,2 hari *standby* rig pada tarif ±USD 15.000/hari. Tarif itu sengaja konservatif, karena rig *super-spec* di Amerika Serikat bertarif ±USD 28.500/hari (\"2025 NOV Rig Census,\" 2025). Di skala PHE, biaya platform kurang dari 0,1% biaya satu sumur pengembangan, misalnya USD 3,18 juta untuk sumur KRG-042 Limau (\"SKK Migas: Pengeboran Sumur Migas di Limau,\" n.d.). Kredit karbon tidak dijadikan tumpuan karena IDXCarbon hanya memperdagangkan 169.404 tCO_{2}e pada Januari–Oktober 2026 (Rp58.800–80.000/t) dan belum memuat unit berbasis alam (Bursa Efek Indonesia, 2026)."),

    # ------------------------------------------------------------------ 6
    ("h1", "6. KESIAPAN DAN RENCANA IMPLEMENTASI"),
    ("p", "Platform saat ini berada pada *Technology Readiness Level* (TRL) 3–4: prototipe dasbor lapisan peta sudah berjalan (kehaticarbonindonesia.lovable.app), sedangkan Smart Siting dan Well Carbon Ledger masih berupa konsep yang tervalidasi analitis. Rencana pada Tabel V dimulai dengan *quick win* berbiaya rendah memakai data publik. Sukowati dipilih sebagai pilot karena memiliki sumur darat aktif, program Kehati dengan target perluasan kawasan konservasi 4,4 ha, dan inisiatif penurunan emisi (Pertamina Hulu Energi [PHE], n.d.-b). Replikasi relatif cepat karena citra satelit mencakup seluruh Indonesia; wilayah baru cukup menambah plot kalibrasi dan data izin."),
    ("table", dict(
        title="Rencana dan Jadwal Implementasi",
        widths=[3.7, 6.6, 4.4, 1.3],
        rows=[
            ["Fase dan waktu", "Kegiatan utama", "Luaran", "TRL"],
            ["0. Retrospektif (Des 2026–Mar 2027)",
             "Uji Smart Siting dan Ledger pada kasus Banyugeni-001 dan *pad* Sukowati yang sudah ada",
             "Δha, ΔtCO_{2}, ΔRp terhadap lokasi aktual", "4"],
            ["1. Pilot Zona 11 darat (Apr–Des 2027)",
             "Sukowati (Bojonegoro) dan Cepu/Nglobo; 60 plot, drone, 5–10 sumur baru; uji Footprint Watch",
             "Laporan validasi model dan KPI operasi", "5–6"],
            ["2. Integrasi PHE (2028)",
             "Hubungkan ke perencanaan pengeboran; ajukan lewat CIP dan UIIA; replikasi ke regional berhutan",
             "SOP dan dasbor operasional", "7"],
            ["3. Kesiapan *offset* (2029+)", "Registrasi restorasi sukarela dan verifikasi lembaga terakreditasi",
             "Unit karbon terverifikasi", "8"],
        ],
        center_cols=[3])),
    ("p", "Kolaborasi dibagi menurut peran: fungsi pengeboran, HSSE, dan pertanahan PHE sebagai pengguna; Pertamina Drilling memasok data solar rig; SKK Migas, Kementerian Kehutanan, dan ATR/BPN menyediakan poligon kawasan hutan dan LSD; BRIN, BIG, dan perguruan tinggi mendukung plot dan validasi; Perhutani dan masyarakat terlibat dalam restorasi. Untuk budaya inovasi dan SDM, platform diajukan melalui *Continuous Improvement Program* (CIP) PHE (PHE, n.d.-a) disertai pelatihan pengukuran plot dan pembacaan dasbor bagi staf HSSE lapangan."),

    # ------------------------------------------------------------------ 7
    ("h1", "7. RISIKO DAN MITIGASI"),
    ("p", "Tabel VI memetakan risiko utama menurut kemungkinan (K) dan dampak (D). Risiko tertinggi, yaitu akses data, menjadi alasan Fase 0 dirancang dengan data publik."),
    ("table", dict(
        title="Matriks Risiko Utama dan Mitigasinya",
        widths=[5.9, 0.8, 0.8, 1.6, 6.9],
        rows=[
            ["Risiko", "K", "D", "Tingkat", "Mitigasi"],
            ["Akses data koordinat sumur, poligon izin, dan LSD terbatas", "4", "4", "Tinggi",
             "Fase 0 memakai data publik; permintaan data resmi ke PHE, SKK Migas, ATR/BPN"],
            ["Model bias karena vegetasi Taman Kehati berbeda dari lanskap wilayah kerja", "3", "3", "Sedang",
             "Plot di kedua domain, validasi blok spasial, cadangan nilai FRL"],
            ["Lokasi optimum permukaan tidak cocok dengan target bawah permukaan", "2", "4", "Sedang",
             "Kendala radius pengeboran berarah; validasi bersama *drilling engineer*"],
            ["Regulasi berubah (tarif PNBP, aturan *offset*)", "3", "3", "Sedang",
             "Parameter regulasi berversi; kasus dasar tidak bergantung pada kredit"],
            ["Tuduhan *greenwashing* karena restorasi wajib diklaim sebagai kredit", "2", "5", "Sedang",
             "Rekening wajib dan sukarela dipisah; kredit dari batas bawah selang prediksi"],
            ["Kebocoran data lokasi sumur yang bersifat rahasia", "2", "4", "Sedang",
             "Dipasang di lingkungan TI PHE; akses berbasis peran dan log audit"],
            ["Keputusan AI sulit diaudit", "2", "2", "Rendah",
             "AI hanya memberi rekomendasi; keputusan tetap di tangan manusia dengan jejak versi model"],
        ],
        center_cols=[1, 2, 3],
        note="K = kemungkinan, D = dampak, skala 1–5 (penilaian penulis). Tingkat tinggi bila K × D ≥ 15, sedang "
             "6–14, dan rendah ≤ 5.")),

    # ------------------------------------------------------------------ 8
    ("h1", "8. KESIMPULAN DAN REKOMENDASI"),
    ("p", "Usulan utama paper ini adalah memindahkan dekarbonisasi pengeboran ke keputusan pertama, yaitu pemilihan lokasi sebelum *spud*. Pada sumur di lahan bervegetasi, karbon lahan yang dapat dihindari lebih besar daripada seluruh emisi solar rig, dan permukaan biaya dalam Rupiah membuat karbon, biodiversitas, dan perizinan dapat dibandingkan dalam satu satuan. Secara ekonomi platform layak pada skala replikasi PHE (titik impas ±33 sumur per tahun) dan sudah impas secara operasional bila menghindarkan ±4 jam *standby* rig per sumur. Platform ini hanya berguna bila fungsi pengeboran, HSSE, pertanahan, dan keberlanjutan memakai satu basis data spasial, dan itulah inti tema *One Alliance*. Keterbatasannya ada dua: studi kasus masih ilustratif dan tarif PNBP diambil dari contoh dalam regulasi. Karena itu kami merekomendasikan Fase 0 retrospektif selama tiga bulan untuk memverifikasi keduanya, lalu pilot Sukowati sebagai dasar replikasi."),
]
