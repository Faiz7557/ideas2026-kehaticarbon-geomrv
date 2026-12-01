"""Fill the IDEAS 2026 template with the KehatiCarbon GeoMRV full paper.

Usage: python build_paper.py <template.docx> <figdir> <out.docx>
"""
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

TPL, FIG, OUT = sys.argv[1:4]
FONT = "Times New Roman"
doc = Document(TPL)

TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^\{.+?\}|_\{.+?\}|\[\[.+?\]\])")


def add_runs(par, text, size=12, bold=False):
    """Inline markup: **bold**, *italic*, ^{sup}, _{sub}, [[yellow placeholder]]."""
    text = re.sub(r'"([^"]*)"', r"“\1”", text)  # curly quotes
    for part in TOKEN.split(text):
        if not part:
            continue
        r_bold, r_ital, sup, sub, hl = bold, False, False, False, False
        if part.startswith("**"):
            add_runs(par, part[2:-2], size=size, bold=True)  # allow nested sub/sup/italic
            continue
        elif part.startswith("*"):
            part, r_ital = part[1:-1], True
        elif part.startswith("^{"):
            part, sup = part[2:-1], True
        elif part.startswith("_{"):
            part, sub = part[2:-1], True
        elif part.startswith("[["):
            part, hl = part[2:-2], True
        run = par.add_run(part)
        run.font.name = FONT
        run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
        run.font.size = Pt(size)
        run.bold = r_bold
        run.italic = r_ital
        if sup:  # superscript and subscript share w:vertAlign; set only the one used
            run.font.superscript = True
        if sub:
            run.font.subscript = True
        if hl:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return par


def fmt(par, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=4, indent=True, line=1.15, keep=False):
    pf = par.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.first_line_indent = Cm(1) if indent else Cm(0)
    pf.keep_with_next = keep
    return par


def clear(par):
    for child in list(par._p):
        if child.tag != qn("w:pPr"):
            par._p.remove(child)


# ---------------- title block (edit template paragraphs in place) ----------------
P = doc.paragraphs
TITLE = ("KehatiCarbon GeoMRV: GeoAI untuk Pengeboran Rendah Karbon "
         "dari Pemilihan Lokasi hingga Restorasi Lahan")
clear(P[0]); add_runs(P[0], TITLE, size=14, bold=True)
P[1]._p.getparent().remove(P[1]._p)  # template instruction line
P = doc.paragraphs

clear(P[1])
add_runs(P[1], "Tomy Alvindo Danu Argo^{1*}, Faiz Iqbal I'tishom^{2}, M. Devian Rhefanza Rafi Zackary^{2}", size=10)
clear(P[2]); add_runs(P[2], "^{1}Program Studi Keselamatan dan Kesehatan Kerja, Universitas Airlangga", size=10)
clear(P[3]); add_runs(P[3], "^{2}Program Studi Teknologi Sains Data, Universitas Airlangga", size=10)
aff3 = P[4]  # template's third affiliation line: both members share one study program
clear(P[5]); add_runs(P[5], "Email: tomyalvindoda123@gmail.com", size=9)
clear(P[7]); add_runs(P[7], "Abstrak", size=12, bold=True)
P[7].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

ABSTRAK = (
    "Operasi pengeboran darat Indonesia menghadapi dua tekanan sekaligus, yaitu target ratusan sumur per tahun "
    "dan kendala lahan yang menahan 617 dari 832 sumur eksploitasi rencana 2026. Pada sumur di lahan bervegetasi, "
    "jejak karbon lebih banyak ditentukan oleh pembukaan *well pad* dan jalan akses daripada oleh konsumsi solar rig, "
    "tetapi komponen ini belum dikelola oleh alat digital yang terintegrasi. Paper ini mengusulkan KehatiCarbon GeoMRV, "
    "platform *Geospatial Artificial Intelligence* (GeoAI) dan *Digital Monitoring, Reporting, and Verification* (MRV) "
    "untuk seluruh siklus hidup sumur. Platform terdiri atas lima modul: (1) *baseline* karbon-biodiversitas dari fusi "
    "Sentinel-1, Sentinel-2, dan GEDI yang dikalibrasi plot lapangan di Taman Kehati dan wilayah kerja; (2) *Smart Siting* "
    "berbasis permukaan biaya multikriteria dalam Rupiah dan *least-cost path*; (3) *Footprint Watch* untuk mendeteksi "
    "pembukaan lahan di luar batas izin; (4) *Well Carbon Ledger* yang menghitung utang karbon dan waktu pengembalian "
    "karbon per sumur; serta (5) *Restoration MRV* yang memisahkan restorasi wajib dan sukarela. Analisis ilustratif "
    "menunjukkan bahwa pada sumur dengan jejak 4 ha di hutan tanaman dan kebun campur, pembukaan lahan melepas ±1.261 "
    "tCO_{2}, hampir enam kali emisi solar rig (±214 tCO_{2}), dan pemilihan lokasi yang dioptimasi memangkas utang karbon "
    "±48%. Model keekonomian berbasis PNBP penggunaan kawasan hutan dan kewajiban rehabilitasi menghasilkan NPV lima tahun "
    "±Rp17,3 miliar pada skala 80 sumur per tahun dengan titik impas ±33 sumur, sebelum memperhitungkan penghindaran "
    "*standby* rig dan nilai karbon. Platform berada pada TRL 3–4 dan dirancang mencapai TRL 6 melalui pilot di "
    "Lapangan Sukowati, Bojonegoro."
)
clear(P[8]); add_runs(P[8], ABSTRAK)
fmt(P[8], indent=False, after=0)
clear(P[10])
add_runs(P[10], "**Kata Kunci: **GeoAI, Digital MRV, pemilihan lokasi sumur, utang karbon, keanekaragaman hayati.")

P = doc.paragraphs
for p in P[11:]:  # drop trailing empty template paragraphs
    if not p.text.strip():
        p._p.getparent().remove(p._p)
aff3._p.getparent().remove(aff3._p)


# ---------------- body helpers ----------------
def H1(text):
    fmt(add_runs(doc.add_paragraph(), text, bold=True), align=WD_ALIGN_PARAGRAPH.LEFT,
        before=8, after=3, indent=False, keep=True)


def H2(text):
    fmt(add_runs(doc.add_paragraph(), text, bold=True), align=WD_ALIGN_PARAGRAPH.LEFT,
        before=4, after=2, indent=False, keep=True)


def para(text):
    fmt(add_runs(doc.add_paragraph(), text))


def eq(text, num):
    p = doc.add_paragraph()
    add_runs(p, text)
    add_runs(p, f"\t({num})")
    fmt(p, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=2, indent=False)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.9), WD_TAB_ALIGNMENT.RIGHT)


def caption(text, keep=False):
    p = doc.add_paragraph()
    add_runs(p, text, size=10)
    fmt(p, align=WD_ALIGN_PARAGRAPH.CENTER, before=3, after=3, indent=False, line=1.0, keep=keep)


def set_borders(table):
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "4"); el.set(qn("w:color"), "808080")
        borders.append(el)
    table._tbl.tblPr.append(borders)


def shade(cell, color):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(shd)


def table(rows, widths_cm, cap, size=9.5):
    caption(cap, keep=True)
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(t)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.width = Cm(widths_cm[c])
            p = cell.paragraphs[0]
            add_runs(p, val, size=size, bold=(r == 0))
            fmt(p, align=WD_ALIGN_PARAGRAPH.CENTER if r == 0 else WD_ALIGN_PARAGRAPH.LEFT,
                after=0, indent=False, line=1.0, keep=(r < len(rows) - 1))
            if r == 0:
                shade(cell, "D9E2F3")
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    spacer = doc.add_paragraph()
    fmt(spacer, after=0, indent=False, line=0.5)
    return t


def figure(path, width_cm, cap):
    p = doc.add_paragraph()
    p.add_run().add_picture(path, width=Cm(width_cm))
    fmt(p, align=WD_ALIGN_PARAGRAPH.CENTER, before=4, after=0, indent=False, line=1.0, keep=True)
    caption(cap)


# ---------------- 1. PENDAHULUAN ----------------
H1("1. PENDAHULUAN")
para("Pertamina Hulu Energi (PHE) menargetkan sekitar 800 sumur pengembangan pada 2026 (\"PHE Target Lakukan "
     "Eksploitasi,\" 2026). Namun, hingga Juni 2026 SKK Migas melaporkan baru 215 dari 832 sumur eksploitasi dalam "
     "WP&B 2026 yang dibor; 617 sumur lainnya tertahan kendala nonteknis, terutama izin pembebasan lahan "
     "(\"SKK Migas Keluhkan Izin Lahan,\" 2026). Pada saat yang sama, 824 dari 832 sumur tersebut sudah memiliki "
     "persetujuan UKL-UPL (\"SKK Migas Kawal Perizinan,\" 2026). Artinya, hambatan utama bukan dokumen lingkungan, "
     "melainkan status dan ketersediaan lahan. Di Bojonegoro–Blora, sumur eksplorasi Banyugeni-001 (3,5 ha) dan dua "
     "proyek lain tertahan karena lokasinya berada di lahan sawah dilindungi (\"Tiga Sumur Migas Terhambat,\" 2026). "
     "Bila rig sudah dikontrak, keterlambatan kesiapan lokasi ini muncul sebagai waktu tunggu lokasi (*waiting on "
     "location*) dan *standby* rig yang tercatat sebagai waktu nonproduktif (NPT), sekaligus menunda produksi. Di luar "
     "Jawa, SKK Migas Kalimantan–Sulawesi menyebut banyak lokasi pengeboran kini berada di kawasan hutan dan sawah "
     "sehingga perizinannya tidak mudah (\"SKK Migas Targetkan Pengeboran,\" 2024).")
para("Tekanan kedua adalah dekarbonisasi. Pertamina menegaskan target *Net Zero Emission* 2060 atau lebih cepat "
     "(\"Pertamina Tegaskan Komitmen,\" 2025), dan upaya dekarbonisasi pengeboran selama ini berfokus pada rig, "
     "misalnya elektrifikasi dan pencampuran gas. Rig darat spesifikasi tinggi memang membakar ±7.570 L solar per hari "
     "(\"Rig Electrification,\" 2023). Akan tetapi, pada sumur di lahan bervegetasi, karbon yang hilang saat lahan "
     "dibuka untuk *well pad* dan jalan akses dapat jauh melampaui emisi rig, dan komponen ini hampir tidak pernah "
     "dihitung per sumur. Satu situs sumur darat memerlukan ±2,0–3,2 ha termasuk jalan (American Geosciences "
     "Institute, 2018). Bila berada di kawasan hutan, setiap hektare dikenai PNBP penggunaan kawasan hutan setiap tahun "
     "selama izin berlaku (Pemerintah Republik Indonesia, 2024; Kementerian Kehutanan, 2025).")
para("Saat ini pemilihan lokasi, pemantauan jejak lahan, akuntansi emisi, dan pembuktian restorasi ditangani fungsi berbeda dengan data terpisah. Paper ini mengusulkan **KehatiCarbon GeoMRV**, platform GeoAI dan Digital MRV yang menyatukan keempatnya sepanjang siklus hidup sumur, dengan Taman Keanekaragaman Hayati (Kehati) sebagai situs kalibrasi model sekaligus bank restorasi. Paper ini merancang arsitektur dan metodologinya, mengkuantifikasi dampaknya per sumur, menilai keekonomiannya, serta menyusun rencana implementasi dan mitigasi risiko.")

# ---------------- 2. TINJAUAN PUSTAKA ----------------
H1("2. TINJAUAN PUSTAKA DAN KESENJANGAN")
para("Estimasi karbon hutan di Indonesia mengikuti rantai baku: pengukuran plot bersarang SNI 7724:2011 (Badan "
     "Standardisasi Nasional, 2011), persamaan alometrik pantropis (Chave et al., 2014), konversi biomassa ke karbon "
     "dengan fraksi 0,47, dan nilai stok per kelas tutupan lahan dari *Forest Reference Level* nasional (Kementerian "
     "Lingkungan Hidup dan Kehutanan [KLHK], 2022). Citra optik "
     "terganggu awan dan jenuh pada biomassa tinggi, sehingga radar Sentinel-1 dan lidar GEDI menjadi pelengkap. Ploton et al. (2020) menunjukkan bahwa validasi non-spasial dapat melebih-lebihkan kinerja "
     "model biomassa, sehingga validasi spasial wajib dipakai sebelum peta digunakan untuk keputusan.")
para("Untuk pemilihan lokasi infrastruktur, analisis *least-cost path* (LCP) di atas permukaan biaya multikriteria sudah "
     "mapan; pada jalur pipa gas Muş, Turki, metode ini menurunkan biaya ±20% dibanding rute manual (Durmaz et al., "
     "2019). Industri migas juga memakai hierarki mitigasi hindari–minimalkan–pulihkan–kompensasi (IPIECA et al., "
     "2020). Tabel 1 menunjukkan bahwa solusi yang ada menangani "
     "potongan masalah secara terpisah. Penulis tidak menemukan studi yang memasukkan stok karbon ke permukaan biaya "
     "*well pad* lalu menautkannya ke buku karbon per sumur dan pemantauan restorasi.")
table([
    ["Kategori solusi", "Siting pra-pengeboran", "Pantau batas izin", "Utang karbon per sumur", "MRV restorasi"],
    ["Penapisan risiko biodiversitas (IBAT, RepRisk)", "Sebagian (buffer 10 km)", "–", "–", "–"],
    ["Penyedia data dMRV kredit karbon (Sylvera, Kanop, Chloris)", "–", "–", "–", "Ya (proyek kredit)"],
    ["Pemantauan tutupan lahan (Global Forest Watch, SIMONTANA)", "–", "Sebagian (tanpa poligon izin)", "–", "Sebagian"],
    ["Program dekarbonisasi rig (elektrifikasi, *gas blending*)", "–", "–", "Emisi rig saja", "–"],
    ["**KehatiCarbon GeoMRV (usulan)**", "**Ya, LCP dalam Rupiah**", "**Ya, ≤12 hari**", "**Lahan + rig**",
     "**Ya, wajib vs sukarela**"],
], [5.2, 2.6, 2.6, 2.4, 3.2], "**Tabel 1.** Posisi KehatiCarbon GeoMRV terhadap solusi yang ada (penilaian penulis)")

# ---------------- 3. METODOLOGI ----------------
H1("3. KONSEP DAN METODOLOGI")
para("Gambar 1 menunjukkan arsitektur platform. Satu lapisan *baseline* (Modul 1) melayani empat modul yang dipetakan "
     "ke fase pra-pengeboran, saat pengeboran, dan pasca-pengeboran.")
figure(f"{FIG}/gambar1_arsitektur.png", 13.0, "**Gambar 1.** Arsitektur KehatiCarbon GeoMRV di sepanjang siklus hidup sumur")

H2("3.1 Modul 1 – GeoAI Carbon-Biodiversity Baseline")
para("Model memprediksi biomassa di atas permukaan (AGB) per piksel 10 m dari fusi Sentinel-1 (tembus awan), "
     "Sentinel-2, serta produk GEDI L4B dan ESA CCI Biomass sebagai *prior*, memakai Random Forest/XGBoost. *Quantile "
     "regression forest* menghasilkan selang prediksi 5–95% per piksel. Label latih berasal dari plot SNI 7724 di Taman "
     "Kehati dan di lanskap wilayah kerja (jati, kebun campur, tegalan), agar model tidak bias akibat perbedaan tipe "
     "vegetasi. Biomassa pohon dihitung dengan Persamaan (1) dan dikonversi dengan Persamaan (2):")
eq("AGB = 0,0673 × (ρ · H · D^{2})^{0,976}", 1)
eq("C = (AGB + BGB) × 0,47;   CO_{2} = C × 44/12", 2)
para("dengan AGB dalam kg per pohon, ρ berat jenis kayu (g/cm^{3}), H tinggi (m), D diameter setinggi dada (cm), dan BGB biomassa akar "
     "(Chave et al., 2014; Intergovernmental Panel on Climate Change [IPCC], 2019). Peta hanya diteruskan ke modul lain "
     "bila lolos **gerbang validasi**: validasi silang blok spasial dengan target R^{2} ≥ 0,6 dan ≥90% plot uji berada "
     "di dalam selang prediksi 90% (target pilot). Bila gagal, sistem memakai nilai stok per kelas FRL sebagai "
     "cadangan. Indeks Shannon-Wiener (H') dan Margalef dihitung dari data spesies plot untuk lapisan biodiversitas.")

H2("3.2 Modul 2 – Smart Siting")
para("Setiap sel lahan diberi biaya dalam Rupiah sejauh mungkin, lalu jalur jalan akses dan lokasi *pad* dicari dengan "
     "algoritma Dijkstra di atas permukaan biaya tersebut:")
eq("c_{i} = PNBP_{i} + p_{c} · ΔCO_{2,i} + R_{LSD,i} + V_{bio} · I_{b,i} + K_{i};   biaya jalur = Σ c_{i} · l_{i}", 3)
para("dengan PNBP_{i} nilai kini PNBP penggunaan kawasan hutan, p_{c} harga bayangan karbon, ΔCO_{2,i} karbon yang "
     "hilang bila sel dibuka, R_{LSD,i} biaya lahan pengganti bila sel berstatus lahan sawah dilindungi (usulan SKK "
     "Migas: tiga kali luas), V_{bio} nilai bayangan resmi biodiversitas Rp8.874.300/ha (Pemerintah Republik Indonesia, "
     "2024) yang dikalikan indeks biodiversitas relatif I_{b,i} (0–1, dari H' dan sebaran spesies), K_{i} biaya "
     "konstruksi, dan l_{i} panjang lintasan, sehingga semua suku bersatuan Rupiah. Faktor sosial yang tidak dapat "
     "dirupiahkan, seperti permukiman dan situs budaya, menjadi kendala keras. Kandidat juga dibatasi radius jangkauan "
     "pengeboran berarah ke target bawah permukaan. Luarannya tiga alternatif lokasi, "
     "masing-masing dengan Δha hutan, Δha lahan sawah dilindungi, ΔtCO_{2}, dan ΔRp.")

H2("3.3 Modul 3 – Footprint Watch dan Modul 4 – Well Carbon Ledger")
para("Footprint Watch membandingkan citra Sentinel-1 (koherensi dan *backscatter*, revisit 6 hari) dan Sentinel-2 "
     "terhadap poligon izin PPKH/KKPR, lalu mengirim notifikasi HSSE bila terdeteksi pembukaan di luar batas, dengan "
     "target waktu deteksi ≤12 hari (dua kali revisit Sentinel-1). Ini "
     "penting karena kegiatan di luar batas sebelum penataan batas dikenai 10 kali tarif PNBP per tahun (Kementerian "
     "Kehutanan, 2025, Pasal 23). Well Carbon Ledger menghitung utang karbon tiap sumur (D_{w}) dan waktu "
     "pengembalian karbonnya (T):")
eq("D_{w} = Σ_{k} A_{k} (C_{k} − C_{pad}) × 44/12 + V · t · EF;     T = D_{w} / (A_{r} · s)", 4)
para("dengan A_{k} luas kelas tutupan k yang dibuka, C_{k} stok karbonnya, C_{pad} stok tanah terbuka, V konsumsi solar "
     "harian, t durasi pengeboran, EF faktor emisi solar ±2,68 kgCO_{2}/L yang diturunkan dari faktor nasional 72,93 "
     "tCO_{2}/TJ (Kementerian Energi dan Sumber Daya Mineral [KESDM], n.d.), A_{r} luas restorasi, dan s laju serapan "
     "karbon (IPCC, 2019). Laju konstan bersifat optimistis untuk tegakan berumur >20 tahun, sehingga pilot memakai "
     "kurva laju berbasis umur.")

H2("3.4 Modul 5 – Restoration MRV dan Kesiapan Offset")
para("Keberhasilan restorasi diukur dengan indikator resmi: kerapatan 625–1.100 batang/ha dan persentase tumbuh minimal "
     "75% (KLHK, 2021), dihitung dari foto drone dan dicek dengan plot. Platform memisahkan **rekening restorasi wajib** "
     "(rehabilitasi DAS, kompensasi, dan pemulihan lokasi pascaoperasi menurut KESDM, 2018) dari **rekening sukarela** "
     "yang melebihi kewajiban. Hanya rekening sukarela yang dapat diajukan sebagai *offset*, dan jumlah karbonnya diambil "
     "dari batas bawah selang prediksi agar konservatif. Jalur sertifikasinya mengikuti kerangka Nilai Ekonomi Karbon "
     "dalam Perpres 110/2025, yang mencabut Perpres 98/2021 (Pemerintah Republik Indonesia, 2025).")

# ---------------- 4. DAMPAK ----------------
H1("4. DAMPAK TERHADAP OPERASI, HSSE, DAN LINGKUNGAN")
H2("4.1 Studi Kasus Ilustratif: Utang Karbon Satu Sumur")
para("Ilustrasi memakai sumur dengan jejak 4 ha (*pad* 2,5 ha, jalan 1,5 ha), separuh hutan tanaman (100,4 tC/ha) dan separuh kebun campur (77,6 tC/ha), dengan stok tanah terbuka 3,0 tC/ha (KLHK, 2022). Rig memakai 4.000 L solar per hari selama 20 hari. Siting menggeser jejak menjadi 3,5 ha (0,5 ha hutan tanaman, 1,0 ha kebun campur, dan 2,0 ha tegalan 16,9 tC/ha) di luar lahan sawah dilindungi. Laju serapan mengikuti IPCC (2019): 5,5 tCO_{2}/ha/tahun untuk regenerasi alami dan 18,4 tCO_{2}/ha/tahun untuk penanaman.")
table([
    ["Komponen", "Tanpa Smart Siting", "Dengan Smart Siting"],
    ["Karbon lahan yang hilang", "±1.261 tCO_{2}", "±554 tCO_{2}"],
    ["Emisi solar rig", "±214 tCO_{2}", "±214 tCO_{2}"],
    ["**Utang karbon total**", "**±1.476 tCO_{2}**", "**±768 tCO_{2} (−48%)**"],
    ["Pengembalian: restorasi 1:1, regenerasi alami", "±67 tahun", "±40 tahun"],
    ["Pengembalian: restorasi 1:1, penanaman", "±20 tahun", "±12 tahun"],
    ["Pengembalian: restorasi 3:1 di bank Kehati, penanaman", "±6,7 tahun", "±4,0 tahun"],
], [7.6, 4.0, 4.4], "**Tabel 2.** Utang karbon dan waktu pengembalian karbon sumur ilustratif (perhitungan penulis)")
para("Tiga temuan muncul. Pertama, karbon lahan hampir **enam kali** emisi solar rig, dan penghematan dari siting "
     "(±707 tCO_{2}) setara 3,3 kali seluruh emisi solar sumur tersebut. Siting adalah tuas dekarbonisasi per sumur "
     "yang terbesar dan melengkapi program elektrifikasi rig. Sebagai pembanding, Pertamina Drilling melaporkan "
     "penurunan emisi rig kumulatif 1.550 tCO_{2}e hingga 2024 (\"Pertamina Drilling Perkuat Langkah,\" 2025); siting "
     "satu sumur saja menghindari hampir separuhnya. Kedua, lokasi paling rendah karbon (sawah, ±34 tCO_{2}/ha) "
     "justru paling mungkin terblokir status lahan sawah dilindungi, sehingga optimasi satu kriteria akan gagal; inilah "
     "alasan permukaan biaya harus multikriteria. Ketiga, rasio dan metode restorasi menggeser waktu pengembalian dari "
     "skala puluhan tahun ke kurang dari satu periode kontrak, sehingga Taman Kehati bernilai sebagai bank restorasi. "
     "Karbon tanah tidak dihitung, jadi angka ini merupakan estimasi bawah.")

H2("4.2 Dampak terhadap Kinerja Operasi")
para("Smart Siting menyaring kendala kawasan hutan, lahan sawah dilindungi, dan biodiversitas sebelum akuisisi lahan, "
     "sehingga kandidat yang berisiko tertahan dapat dihindari sejak awal dan jadwal rig tidak bergantung pada lokasi "
     "yang izinnya bermasalah. Pada pilot, dampaknya diukur dengan tiga KPI terhadap tahun dasar: (1) waktu penapisan "
     "kandidat lokasi per sumur, (2) persentase lokasi terpilih yang tidak tertahan status lahan, dan (3) hari *waiting "
     "on location* yang dihindari. Platform tidak diklaim menyelesaikan seluruh 617 sumur yang tertahan, karena sebagian "
     "kendalanya bersifat sosial dan hukum di luar ranah geospasial.")

H2("4.3 Keselamatan, Kesehatan Kerja, dan Lingkungan")
para("Dari sisi K3, survei lapangan di hutan dan lereng curam membawa risiko terjatuh, gigitan satwa, dan kelelahan "
     "panas. Penginderaan jauh dan drone memangkas jam kerja personel di medan tersebut, sedangkan plot yang tetap "
     "diukur mengikuti SOP kerja lapangan dan drone diterbangkan pilot bersertifikat. Dari sisi lingkungan, platform menghitung dan menurunkan karbon "
     "yang hilang, melindungi habitat bernilai biodiversitas tinggi, dan menyediakan bukti terdokumentasi untuk audit "
     "lingkungan serta penilaian PROPER. Dari sisi kepatuhan, Footprint Watch mencegah pembukaan lahan di luar batas "
     "izin yang berisiko sanksi 10 kali tarif PNBP.")

# ---------------- 5. KEEKONOMIAN ----------------
H1("5. ANALISIS KEEKONOMIAN")
para("Nilai platform dihitung per sumur yang lokasinya dioptimasi dan dipisahkan menjadi **arus kas yang dihindari** "
     "(PNBP penggunaan kawasan hutan dan kewajiban rehabilitasi/kompensasi) dan **nilai bayangan karbon**. Penghindaran "
     "*standby* rig dan produksi tertunda tidak dimasukkan ke kasus dasar karena datanya paling lemah. Asumsi utama "
     "disajikan pada Tabel 3; diskonto 10% selama lima tahun dan kurs Rp16.300/USD. Model ini berlaku untuk sumur di "
     "kawasan hutan seperti di Kalimantan–Sulawesi. Untuk lokasi Jawa seperti pilot Sukowati, nilai kas berasal dari "
     "biaya lahan pengganti lahan sawah dilindungi (usulan rasio 3:1) dan hari tunda yang dihindari; parameter ini "
     "dikalibrasi pada Fase 0 karena harga lahan sangat bervariasi. Dengan demikian, pilot Jawa berfungsi untuk "
     "validasi teknis, sedangkan skala ekonomi dicapai di wilayah berhutan.")
table([
    ["Parameter", "Dasar (rentang)", "Dasar penetapan"],
    ["Luas kawasan hutan yang dihindari/sumur", "1,5 ha (0,5–3,0)", "Asumsi; *pad* 1–4,4 ha (\"Tiga Sumur,\" 2026)"],
    ["Tarif PNBP penggunaan kawasan hutan", "Rp6,6 juta/ha/th (2,2–26,4)", "Contoh migas di hutan lindung (Pemerintah Republik Indonesia, 2024)"],
    ["Sisa umur izin yang dihemat", "10 tahun (5–20)", "Asumsi"],
    ["Biaya rehabilitasi/kompensasi", "Rp25 juta/ha (10–50)", "Asumsi, perlu standar biaya resmi"],
    ["Emisi yang dihindari/sumur", "707 tCO_{2} (200–1.200)", "Tabel 2"],
    ["Harga bayangan karbon", "Rp80.000/t (40.000–208.600)", "IDXCarbon Oktober 2026 (Bursa Efek Indonesia, 2026)"],
    ["Sumur dengan siting baru/tahun", "Pilot 10; PHE 80", "±10% dari ±800 sumur PHE/tahun"],
    ["CAPEX pilot", "Rp1,25 M", "60 plot × Rp10 jt; drone dan perangkat lunak Rp126 jt; pengembangan Rp500 jt"],
    ["OPEX pilot", "Rp0,70 M per th", "*Cloud* Rp123 jt; 2 analis Rp350 jt; ukur ulang 20 plot Rp200 jt; drone Rp30 jt"],
    ["CAPEX / OPEX skala PHE", "Rp3,0 M / Rp2,5 M per th", "3–4 tim regional"],
], [4.6, 3.6, 7.8], "**Tabel 3.** Asumsi model keekonomian")
para("Pada kasus dasar, setiap sumur menghindari PNBP bernilai kini ±Rp60,8 juta (1,5 ha × Rp6,6 juta selama 10 tahun) "
     "dan rehabilitasi/kompensasi ±Rp37,5 juta, sehingga nilai kasnya **±Rp98,3 juta per sumur**; nilai bayangan "
     "707 tCO_{2} menambah ±Rp56,6 juta. Tabel 4 merangkum hasilnya.")
table([
    ["Skenario", "Nilai kas/sumur", "NPV 5 th (kas)", "NPV 5 th (kas + karbon)", "Payback (kas)"],
    ["Pilot, dasar (10 sumur/th)", "Rp98,3 juta", "−Rp0,18 M", "+Rp1,97 M", "4,4 tahun"],
    ["PHE, rendah (40 sumur/th)", "Rp9,2 juta", "−Rp11,1 M", "−Rp9,9 M", "Tidak kembali"],
    ["**PHE, dasar (80 sumur/th)**", "**Rp98,3 juta**", "**Rp17,3 M**", "**Rp34,5 M**", "**0,6 tahun**"],
    ["PHE, tinggi (160 sumur/th)", "Rp318,6 juta", "Rp180,7 M", "Rp332,6 M", "<1 tahun"],
], [4.6, 2.8, 2.8, 3.2, 2.6], "**Tabel 4.** Hasil model keekonomian ilustratif (M = miliar Rupiah)")
para("Platform mencapai **titik impas pada ±33 sumur ter-siting per tahun** di skala PHE dan ±10 sumur di skala pilot. "
     "Karena itu, pilot satu wilayah kerja hampir tidak impas dari PNBP saja, dan kasus bisnisnya bergantung pada "
     "replikasi. Gambar 2 menunjukkan bahwa NPV paling sensitif terhadap kelas tarif PNBP, luas hutan yang dihindari, "
     "dan jumlah sumur, sehingga verifikasi tarif resmi menjadi prioritas pada tahap pilot.")
para("Di luar kasus dasar terdapat *upside* yang besar. Dengan asumsi tarif rig darat 750 HP ±USD 15.000/hari "
     "(konservatif dibanding ±USD 28.500/hari rig *super-spec* di Amerika Serikat; \"2025 NOV Rig Census,\" 2025), "
     "biaya tahunan pilot setara hanya ±4,2 hari *standby* rig. Mencegah 0,5 ha pembukaan di luar batas izin juga "
     "menghindari sanksi ±Rp33 juta per tahun. Biaya platform di skala PHE (±Rp41 juta per sumur) kurang dari 0,1% "
     "biaya sumur pengembangan, misalnya USD 3,18 juta untuk sumur KRG-042 Limau (\"SKK Migas: Pengeboran Sumur Migas "
     "di Limau,\" n.d.). Kredit karbon belum dijadikan tumpuan: IDXCarbon hanya memperdagangkan 169.404 tCO_{2}e pada "
     "Januari–Oktober 2026 pada harga Rp58.800–80.000/t, tanpa unit berbasis alam (Bursa Efek Indonesia, 2026).")

figure(f"{FIG}/gambar2_tornado.png", 12.5, "**Gambar 2.** Sensitivitas NPV lima tahun (arus kas saja) pada skala PHE")

# ---------------- 6. IMPLEMENTASI ----------------
H1("6. KESIAPAN DAN RENCANA IMPLEMENTASI")
para("Platform saat ini berada pada **TRL 3–4**: prototipe dasbor lapisan peta sudah berjalan "
     "(kehaticarbonindonesia.lovable.app), sedangkan Smart Siting dan Well Carbon Ledger masih pada tahap konsep yang "
     "tervalidasi analitis. Rencana bertahap pada Tabel 5 dimulai dengan *quick win* berbiaya rendah memakai data publik.")
para("Sukowati dipilih karena memiliki sumur darat aktif, program Kehati dengan target perluasan kawasan konservasi 4,4 ha, dan inisiatif penurunan emisi (Pertamina Hulu Energi [PHE], n.d.-b). Replikasi cepat karena data satelit berlaku nasional; tiap wilayah cukup menambah plot kalibrasi dan data izin. Kolaborasi melibatkan fungsi pengeboran, HSSE, dan pertanahan PHE; Pertamina Drilling (data solar); SKK Migas; Kementerian Kehutanan dan ATR/BPN (poligon hutan dan lahan sawah dilindungi); BRIN/BIG dan perguruan tinggi (plot dan validasi); serta Perhutani dan masyarakat. Untuk budaya inovasi dan SDM, platform diajukan melalui program *Continuous Improvement* PHE (PHE, n.d.-a) disertai pelatihan pengukuran plot dan pembacaan dasbor bagi staf HSSE lapangan.")
table([
    ["Fase dan waktu", "Kegiatan utama", "Luaran", "TRL"],
    ["0. Retrospektif (Des 2026–Mar 2027)", "Uji Smart Siting dan Ledger pada kasus Banyugeni-001 dan *pad* Sukowati yang sudah ada",
     "Δha, ΔtCO_{2}, ΔRp terhadap lokasi aktual", "4"],
    ["1. Pilot Zona 11 darat (Apr–Des 2027)", "Lapangan Sukowati (Bojonegoro) dan Cepu/Nglobo; 60 plot, drone, 5–10 sumur baru; uji Footprint Watch",
     "Laporan validasi model dan KPI operasi", "5–6"],
    ["2. Integrasi PHE (2028)", "Hubungkan ke perencanaan pengeboran; ajukan lewat jalur CIP dan UIIA; replikasi ke regional berhutan seperti Kalimantan",
     "SOP dan dasbor operasional", "7"],
    ["3. Kesiapan *offset* (2029+)", "Registrasi restorasi sukarela dan verifikasi lembaga terakreditasi",
     "Unit karbon terverifikasi", "8"],
], [3.8, 6.4, 4.4, 1.2], "**Tabel 5.** Rencana dan jadwal implementasi")

# ---------------- 7. RISIKO ----------------
H1("7. RISIKO DAN MITIGASI")
table([
    ["Risiko", "Tingkat", "Mitigasi"],
    ["Akses data koordinat sumur, poligon izin, dan lahan sawah dilindungi terbatas",
     "Tinggi", "Fase 0 memakai data publik; permintaan data resmi ke PHE, SKK Migas, ATR/BPN"],
    ["Model bias karena tipe vegetasi Taman Kehati berbeda dari lanskap wilayah kerja",
     "Sedang", "Plot di kedua domain, validasi blok spasial, cadangan nilai FRL"],
    ["Lokasi optimum permukaan tidak cocok dengan target bawah permukaan",
     "Sedang", "Kendala radius pengeboran berarah; validasi bersama *drilling engineer*"],
    ["Regulasi berubah (tarif PNBP, aturan *offset*)", "Sedang", "Parameter regulasi berversi; kasus dasar tidak bergantung pada kredit"],
    ["Tuduhan *greenwashing* karena restorasi wajib diklaim sebagai kredit",
     "Sedang", "Rekening wajib dan sukarela dipisah; kredit dari batas bawah selang prediksi"],
    ["Keputusan AI sulit diaudit", "Rendah", "AI hanya memberi rekomendasi; keputusan tetap di tangan manusia dengan jejak versi model"],
], [6.6, 1.8, 7.6], "**Tabel 6.** Matriks risiko utama, tingkat risiko (kemungkinan × dampak), dan mitigasinya")

# ---------------- 8. KESIMPULAN ----------------
H1("8. KESIMPULAN DAN REKOMENDASI")
para("KehatiCarbon GeoMRV memindahkan dekarbonisasi pengeboran ke keputusan paling awal, yaitu pemilihan lokasi sebelum *spud*. Pada sumur di lahan bervegetasi, karbon lahan yang dapat dihindari melampaui seluruh emisi solar rig, dan permukaan biaya multikriteria dalam Rupiah mendamaikan optimum karbon, biodiversitas, dan perizinan. Platform layak pada skala replikasi PHE dengan titik impas ±33 sumur per tahun, sementara beberapa hari *standby* rig yang dihindari sudah menutup biaya pilot. Sejalan dengan semangat *One Alliance*, nilainya terbesar ketika fungsi pengeboran, HSSE, pertanahan, dan keberlanjutan bekerja pada satu basis data spasial. Kami merekomendasikan Fase 0 retrospektif dalam tiga bulan, verifikasi tarif PNBP resmi dan data jejak sumur aktual, lalu pilot Sukowati sebagai dasar replikasi.")

# ---------------- DAFTAR PUSTAKA ----------------
H1("DAFTAR PUSTAKA")
REFS = [
    "2025 NOV rig census shows global drilling industry shift toward efficiency, consolidation. (2025). *Drilling Contractor*. https://drillingcontractor.org/2025-nov-rig-census-shows-global-drilling-industry-shift-toward-efficiency-consolidation-75701",
    "American Geosciences Institute. (2018). *Land use in the oil and gas industry*. https://profession.americangeosciences.org/collections/publications/petroleum-environment-2018/land-use-oil-gas-industry/",
    "Badan Standardisasi Nasional. (2011). *SNI 7724:2011 Pengukuran dan penghitungan cadangan karbon – Pengukuran lapangan untuk penaksiran cadangan karbon hutan*. BSN.",
    "Bursa Efek Indonesia. (2026). *IDXCarbon monthly report: October 2026*. https://www.idxcarbon.co.id/document/share/189/23b9fd34-8cdc-4097-ae90-67bcee1cd65a",
    "Chave, J., Réjou-Méchain, M., Búrquez, A., Chidumayo, E., Colgan, M. S., Delitti, W. B. C., Duque, A., Eid, T., Fearnside, P. M., Goodman, R. C., Henry, M., Martínez-Yrízar, A., Mugasha, W. A., Muller-Landau, H. C., Mencuccini, M., Nelson, B. W., Ngomanda, A., Nogueira, E. M., Ortiz-Malavassi, E., . . . Vieilledent, G. (2014). Improved allometric models to estimate the aboveground biomass of tropical trees. *Global Change Biology, 20*(10), 3177–3190. https://doi.org/10.1111/gcb.12629",
    "Durmaz, A. İ., Ünal, E. Ö., & Aydın, C. C. (2019). Automatic pipeline route design with multi-criteria evaluation based on least-cost path analysis and line-based cartographic simplification: A case study of the Mus project in Turkey. *ISPRS International Journal of Geo-Information, 8*(4), 173. https://doi.org/10.3390/ijgi8040173",
    "Intergovernmental Panel on Climate Change. (2019). *2019 refinement to the 2006 IPCC guidelines for national greenhouse gas inventories: Vol. 4, Chapter 4 Forest land*. IGES. https://www.ipcc-nggip.iges.or.jp/public/2019rf/pdf/4_Volume4/19R_V4_Ch04_Forest%20Land.pdf",
    "IPIECA, API, & IOGP. (2020). *Sustainability reporting guidance for the oil and gas industry* (4th ed.). https://iogpeurope.org/wp-content/uploads/2021/09/ipieca_sustainability-guide-2020.pdf",
    "Kementerian Energi dan Sumber Daya Mineral. (n.d.). *Faktor emisi bahan bakar minyak (BBM) dan batubara*. https://www.esdm.go.id/assets/media/content/content-faktor-emisi-bahan-bakar-minyak-bbm-dan-batubara.pdf",
    "Kementerian Energi dan Sumber Daya Mineral. (2018). *Peraturan Menteri ESDM Nomor 15 Tahun 2018 tentang Kegiatan Pascaoperasi pada Kegiatan Usaha Hulu Minyak dan Gas Bumi*. https://jdih.esdm.go.id/storage/document/Permen%20ESDM%20Nomor%2015%20Tahun%202018.pdf",
    "Kementerian Kehutanan. (2025). *Peraturan Menteri Kehutanan Nomor 14 Tahun 2025 tentang tata cara pengenaan, penentuan, dan pembayaran PNBP bidang penggunaan kawasan hutan*. https://peraturan.go.id/files/permenhut-no-14-tahun-2025.pdf",
    "Kementerian Lingkungan Hidup dan Kehutanan. (2021). *Peraturan Menteri LHK Nomor 23 Tahun 2021 tentang Pelaksanaan Rehabilitasi Hutan dan Lahan*. https://peraturan.go.id/files/bn1314-2021.pdf",
    "Kementerian Lingkungan Hidup dan Kehutanan. (2022). *Indonesia's second forest reference level (FRL) for REDD+*. UNFCCC. https://redd.unfccc.int/files/modified_2nd_frl_indonesia_20220529_clean.pdf",
    "Pemerintah Republik Indonesia. (2024). *Peraturan Pemerintah Nomor 36 Tahun 2024 tentang Jenis dan Tarif atas Jenis PNBP yang Berlaku pada Kementerian Lingkungan Hidup dan Kehutanan*. https://peraturan.go.id/files/pp-no-36-tahun-2024.pdf",
    "Pemerintah Republik Indonesia. (2025). *Peraturan Presiden Nomor 110 Tahun 2025 tentang Penyelenggaraan Instrumen Nilai Ekonomi Karbon dan Pengendalian Emisi Gas Rumah Kaca Nasional*. https://peraturan.bpk.go.id/Details/334733/perpres-no-110-tahun-2025",
    "Pertamina Drilling perkuat langkah menuju zero emission dengan inovasi dekarbonisasi. (2025). *Mediatama News*. https://www.mediatamanews.com/pertamina-drilling-perkuat-langkah-menuju-zero-emission-dengan-inovasi-dekarbonisasi/",
    "Pertamina Hulu Energi. (n.d.-a). *Continuous Improvement Program*. https://phe.pertamina.com/inovasi-bisnis/cip-program",
    "Pertamina Hulu Energi. (n.d.-b). *Kehati: PEP Asset 4 Field Sukowati*. https://phe.pertamina.com/en/kehati/pep-asset-4-field-sukowati",
    "Pertamina tegaskan komitmen net zero emission 2060 atau lebih cepat di COP30 Brasil. (2025, November). *Investortrust*. https://investortrust.id/business/85317/pertamina-tegaskan-komitmen-net-zero-emission-2060-atau-lebih-cepat-di-cop30-brasil",
    "PHE target lakukan eksploitasi 800-an sumur minyak di tahun ini. (2026, Mei 26). *CNBC Indonesia*. https://www.cnbcindonesia.com/news/20260526135031-4-738130/phe-target-lakukan-eksploitasi-800-an-sumur-minyak-di-tahun-ini",
    "Ploton, P., Mortier, F., Réjou-Méchain, M., Barbier, N., Picard, N., Rossi, V., Dormann, C., Cornu, G., Viennois, G., Bayol, N., Lyapustin, A., Gourlet-Fleury, S., & Pélissier, R. (2020). Spatial validation reveals poor predictive performance of large-scale ecological mapping models. *Nature Communications, 11*, 4540. https://doi.org/10.1038/s41467-020-18321-y",
    "Rig electrification drives down emissions, bolsters efficiency while improving onshore drilling economics. (2023, Oktober). *World Oil*. https://www.worldoil.com/magazine/2023/october-2023/special-focus-advances-in-drilling/rig-electrification-drives-down-emissions-bolsters-efficiency-while-improving-onshore-drilling-economics/",
    "SKK Migas kawal perizinan ratusan sumur baru siap dibor. (2026, Juni 30). *Listrik Indonesia*. https://listrikindonesia.com/detail/20494/skk-migas-kawal-perizinan-ratusan-sumur-baru-siap-dibor",
    "SKK Migas keluhkan izin lahan, ratusan sumur belum bisa dibor. (2026, Juni 4). *KabarBursa*. https://www.kabarbursa.com/makro/skk-migas-keluhkan-izin-lahan-ratusan-sumur-belum-bisa-dibor",
    "SKK Migas: Pengeboran sumur migas di Limau sukses hasilkan 777 barel per hari. (n.d.). *Dunia Energi*. https://www.dunia-energi.com/skk-migas-pengeboran-sumur-migas-di-limau-sukses-hasilkan-777-barel-per-hari/",
    "SKK Migas targetkan pengeboran 1.000 sumur di 2025, fokus di Kalimantan hingga Sulawesi. (2024, November 17). *Bisnis.com*. https://kalimantan.bisnis.com/read/20241117/408/1816687/skk-migas-targetkan-pengeboran-1000-sumur-di-2025-fokus-di-kalimantan-hingga-sulawesi",
    "Tiga sumur migas terhambat pembebasan lahan, KSP turun tangan. (2026, Juli 8). *detikFinance*. https://finance.detik.com/energi/d-8564791/3-sumur-migas-terhambat-pembebasan-lahan-ksp-turun-tangan",
]
for ref in REFS:
    p = doc.add_paragraph()
    add_runs(p, ref, size=12)
    fmt(p, align=WD_ALIGN_PARAGRAPH.LEFT, after=2, indent=False, line=1.0)
    p.paragraph_format.left_indent = Cm(1)
    p.paragraph_format.first_line_indent = Cm(-1)

# Keep body text clear of the letterhead art printed at the page bottom (header image).
# Page margins stay 2.5 cm as required; a tall footer makes Word stop body text above the logos.
sec = doc.sections[0]
for ft in (sec.footer, sec.first_page_footer, sec.even_page_footer):
    fp = ft.paragraphs[0] if ft.paragraphs else ft.add_paragraph()
    fp.paragraph_format.space_before = Cm(2.2)
    fp.paragraph_format.space_after = Pt(0)

doc.save(OUT)
print("saved", OUT)
