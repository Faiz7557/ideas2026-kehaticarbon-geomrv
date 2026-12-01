"""Lampiran A: business model and full economic analysis. Every number is computed by economics.py.

Imported by content.py (APPENDIX); rendered by build.py after the reference list.
Tables here are numbered "TABEL A.n" in order of appearance and cited in the text as "Tabel A.n" (checks.py).
Order: A.1 BMC, A.2 VPC, A.3 TAM, A.4 biaya, A.5-A.6 arus kas, A.7 kelayakan, A.8 ambang, A.9 tornado,
A.10 Monte Carlo, A.11 standby, A.12 unit, A.13 lisensi, A.14 SWOT, A.15 gerbang.
"""
import economics as E

num, M = E.num, E.M


def rj(x, d=0):
    """Rp juta in Indonesian format."""
    return num(x, d)


def pct(x, d=0):
    return num(x * 100, d) + "%"


def irr_txt(x):
    if x is None:
        return "–"
    return ">1.000%" if x > 10 else pct(x)


def yrs(x, positive=False):
    """Payback text; None means not recovered within the horizon (>5 if annual flow is positive, else never)."""
    if x is None:
        return f">{E.H}" if positive else "–"
    return "<1" if x < 0.5 else num(x, 1)


# ----------------------------------------------------------------------------- precomputed results
S = {(s, lv): E.scenario(s, lv) for s in ("pilot", "phe") for lv in range(3)}
PB, PH = S[("pilot", 1)], S[("phe", 1)]
I0_PI, O_PI, _ = E.SCALE["pilot"]
I0_PH, O_PH, _ = E.SCALE["phe"]
V = PH["v"]
UE = E.unit_economics()
MC, MC1 = E.monte_carlo(), E.monte_carlo(tau_max=E.P["tau"][1])
RAMP = E.ramp_up()
LIC = E.licensing()
SW = {k: E.switch(k, lo, hi) for k, lo, hi in [("a", 0.01, 1.5), ("n", 1, 80), ("tau", 1e-4, 6.6),
                                                ("L", 0.01, 10), ("O", 2500, 20000), ("I0", 3000, 100000)]}
assert E.phe_npv(rho=0) > 0          # the rho row of Tabel A.8 says NPV stays positive at rho = 0
TOR = {k: (lo, hi) for k, lo, hi in E.tornado()}


# ----------------------------------------------------------------------------- tables
def cost_table():
    rows = [["Kelompok", "Komponen", "Rp juta", "Porsi"]]
    for grp, items in (("CAPEX pilot", E.CAPEX_PILOT_ITEMS), ("OPEX pilot/th", E.OPEX_PILOT_ITEMS),
                       ("CAPEX PHE", E.CAPEX_PHE_ITEMS), ("OPEX PHE/th", E.OPEX_PHE_ITEMS)):
        tot = sum(v for _, v in items)
        for i, (lab, v) in enumerate(items):
            rows.append([grp if i == 0 else "", lab, rj(v), pct(v / tot)])
        rows.append(["", "**Jumlah**", f"**{rj(tot)}**", "**100%**"])
    return rows


def cashflow_table(sc, wells):
    I0, O, _ = E.SCALE[sc]
    ws = [wells] * E.H
    vc = E.P["dE"][1] * E.P["pc"][1]
    df = [1 / (1 + E.R) ** t for t in range(E.H + 1)]
    cf = E.cashflows(I0, O, ws, V)
    pv = [c * d for c, d in zip(cf, df)]
    cum = [sum(pv[:t + 1]) for t in range(E.H + 1)]

    def line(lab, xs, tot=True):
        return [lab] + [rj(x) for x in xs] + ([rj(sum(xs))] if tot else [""])
    return [["Komponen (Rp juta)"] + [f"Th {t}" for t in range(E.H + 1)] + ["Jumlah"],
            ["Sumur ter-siting", "–"] + [str(n) for n in ws] + [str(sum(ws))],
            line("Nilai kas yang dihindari", [0] + [n * V for n in ws]),
            line("OPEX", [0] + [-O] * E.H),
            line("CAPEX", [-I0] + [0] * E.H),
            line("**Arus kas bersih**", cf),
            ["Faktor diskonto 10%"] + [num(d, 3) for d in df] + [""],
            line("Nilai kini", pv),
            line("**Nilai kini kumulatif**", cum, tot=False),
            line("Nilai bayangan karbon (di luar kas)", [0] + [n * vc for n in ws])]


def feasibility_table():
    rows = [["Skenario", "V (Rp jt)", "N/th", "Arus kas/th (Rp M)", "NPV kas (Rp M)", "NPV kas + karbon",
             "IRR kas", "Payback (th)", "Payback diskonto (th)", "BCR"]]
    names = {("pilot", 0): "Pilot, rendah", ("pilot", 1): "Pilot, dasar", ("pilot", 2): "Pilot, tinggi",
             ("phe", 0): "PHE, rendah", ("phe", 1): "PHE, dasar", ("phe", 2): "PHE, tinggi"}
    for key, nm in names.items():
        x = S[key]
        pos = x["net"] > 0
        rows.append([nm, num(x["v"], 1), str(x["n"]), M(x["net"]), M(x["npv"]), M(x["npv_c"]),
                     irr_txt(x["irr"]), yrs(x["pb"], pos), yrs(x["dpb"], pos), num(x["bcr"], 2)])
    r = RAMP
    rows.append(["PHE, *ramp-up*", num(V, 1), "20→80", f"{M(min(r['cf'][1:]), 1)}…{M(max(r['cf']), 1)}",
                 M(r["npv"]), "–", irr_txt(r["irr"]), yrs(E.payback(r["cf"]), True), yrs(r["dpb"], True), "–"])
    return rows


def switch_table():
    return [["Parameter", "Nilai dasar", "Nilai ambang (NPV = 0)", "Ruang aman terhadap nilai dasar"],
            ["Luas hutan dihindari, a", "1,5 ha/sumur", f"{num(SW['a'], 2)} ha/sumur",
             f"boleh turun {pct(1 - SW['a'] / 1.5)}"],
            ["Sumur ter-siting per tahun, N", "80", num(SW["n"], 1), f"boleh turun {pct(1 - SW['n'] / 80)}"],
            ["Tarif PNBP, τ", "Rp6,6 juta/ha/th", f"Rp{num(SW['tau'], 2)} juta/ha/th",
             f"boleh turun {pct(1 - SW['tau'] / 6.6)}"],
            ["Sisa umur izin dihemat, L", "10 tahun", f"{num(SW['L'], 1)} tahun",
             f"boleh turun {pct(1 - SW['L'] / 10)}"],
            ["Biaya rehabilitasi, ρ", "Rp25 juta/ha", "Tidak ada (NPV > 0 pada ρ = 0)", "–"],
            ["OPEX tahunan, O", f"Rp{M(O_PH, 1)} M", f"Rp{M(SW['O'], 2)} M", f"boleh naik {pct(SW['O'] / O_PH - 1)}"],
            ["CAPEX, I_{0}", f"Rp{M(I0_PH, 1)} M", f"Rp{M(SW['I0'], 1)} M", f"boleh naik {pct(SW['I0'] / I0_PH - 1)}"]]


def tornado_table():
    lab = {"tau": ("Tarif PNBP (Rp juta/ha/th)", "2,2", "26,4"),
           "a": ("Luas hutan dihindari (ha/sumur)", "0,5", "3,0"),
           "n": ("Sumur ter-siting per tahun", "40", "160"),
           "rho": ("Biaya rehabilitasi (Rp juta/ha)", "10", "50"),
           "L": ("Sisa umur izin (tahun)", "5", "20"),
           "O": ("OPEX (Rp miliar/th)", "4,0", "1,5")}
    rows = [["Parameter", "Nilai pesimis", "NPV pesimis (Rp M)", "Nilai optimis", "NPV optimis (Rp M)",
             "Ayunan (Rp M)"]]
    for k, (lo, hi) in TOR.items():
        nm, vlo, vhi = lab[k]
        rows.append([nm, vlo, num(lo, 1), vhi, num(hi, 1), num(hi - lo, 1)])
    return rows


def mc_table():
    rows = [["Statistik NPV 5 tahun (kas)", "Rentang penuh Tabel V", "Tarif dibatasi kelas L1"],
            ["Peluang NPV > 0", pct(MC["p_pos"], 1), pct(MC1["p_pos"], 1)]]
    for k, nm in (("p10", "Persentil 10 (P10)"), ("p50", "Median (P50)"), ("mean", "Rata-rata"),
                  ("p90", "Persentil 90 (P90)")):
        rows.append([nm, f"Rp{num(MC[k], 1)} M", f"Rp{num(MC1[k], 1)} M"])
    return rows


def upside_table():
    rows = [["*Standby* rig dihindari per sumur", "Tambahan nilai per sumur (Rp juta)",
             "NPV 5 th PHE dasar (Rp M)", "Kenaikan terhadap kasus dasar"]]
    base = E.standby_upside((0,))[0][2]
    for h, add, n in E.standby_upside():
        rows.append([f"{h} jam", num(add, 1), num(n, 1), "–" if h == 0 else f"+{pct(n / base - 1)}"])
    return rows


def unit_table():
    p, h = UE["pilot"], UE["phe"]
    return [["Indikator", "Pilot (10 sumur/th)", "Skala PHE (80 sumur/th)"],
            ["Biaya platform teranualisasi, O + I_{0}/AF", f"Rp{M(p['ann'])} M/th", f"Rp{M(h['ann'])} M/th"],
            ["Biaya per sumur ter-siting", f"Rp{num(p['per_well'], 1)} juta", f"Rp{num(h['per_well'], 1)} juta"],
            ["Setara jam tarif harian rig per sumur", f"{num(p['per_well_hours'], 1)} jam",
             f"{num(h['per_well_hours'], 1)} jam"],
            ["Rasio nilai kas terhadap biaya per sumur", f"{num(p['value_ratio'], 2)} : 1",
             f"{num(h['value_ratio'], 2)} : 1"],
            ["Emisi dihindari per tahun", f"{num(p['abated'], 0)} tCO_{{2}}", f"{num(h['abated'], 0)} tCO_{{2}}"],
            ["Biaya platform per tCO_{2} dihindari", f"Rp{num(p['cost_per_t'], 0)}", f"Rp{num(h['cost_per_t'], 0)}"],
            ["Biaya abatemen bersih (setelah arus kas)", f"Rp{num(p['mac'], 0)}/t", f"Rp{num(h['mac'], 0)}/t"],
            ["Setara hari *standby* rig per tahun", f"{num(p['standby_days'], 1)} hari",
             f"{num(h['standby_days'], 1)} hari"]]


def tam_table():
    rows = [["Lapisan", "Definisi", "Sumur/th", "Nilai kas dihindari/th"]]
    for nm, d, n in (("TAM", "Sumur eksploitasi rencana kerja nasional 2026", 832),
                     ("SAM", "Sumur yang tertahan kendala nonteknis, terutama lahan", 617),
                     ("SOM pilot", "Sumur hutan ter-siting pada pilot (Tabel V)", 10),
                     ("SOM PHE", "±10% dari ±800 sumur PHE per tahun (Tabel V)", 80)):
        rows.append([nm, d, str(n), f"Rp{M(n * V, 1)} M"])
    return rows


def licence_table():
    L = E.LIC
    ws = list(L["wells"])
    cf = LIC["cf"][1:]

    def line(lab, xs):
        return [lab] + [rj(x) for x in xs] + [rj(sum(xs))]
    return [["Komponen (Rp juta)"] + [f"Th {t}" for t in range(1, E.H + 1)] + ["Jumlah"],
            ["Sumur KKKS lain"] + [str(w) for w in ws] + [str(sum(ws))],
            line("Pendapatan lisensi", [w * L["price"] for w in ws]),
            line("Biaya variabel", [-w * L["var_cost"] for w in ws]),
            line("Biaya tetap layanan", [-(L["fixed"] if w else 0) for w in ws]),
            line("**Arus kas bersih**", cf),
            line("Nilai kini (10%)", [c / (1 + E.R) ** (t + 1) for t, c in enumerate(cf)])]


# ----------------------------------------------------------------------------- text and blocks
OPEX_ANALYST = dict(E.OPEX_PHE_ITEMS)["6 analis GIS/data (3 tim × 2 orang)"]
OPEX_PLOTS = dict(E.OPEX_PHE_ITEMS)["Pengukuran ulang 60 plot per tahun"]

APPENDIX = [
    ("pagebreak",),
    ("h1", "LAMPIRAN A. MODEL BISNIS DAN ANALISIS KEEKONOMIAN LENGKAP"),
    ("p", "Lampiran ini merinci model bisnis dan perhitungan di balik Subbab 3.4. Seluruh angka dihasilkan oleh satu "
          "skrip model (Persamaan 5–6) yang memeriksa dirinya terhadap angka di badan paper, sehingga Tabel V, Tabel "
          "VI, Gambar 2, dan tabel lampiran ini selalu konsisten. Satuan Rp juta kecuali disebut lain; M = miliar "
          "Rupiah; diskonto 10% per tahun, horizon lima tahun, arus kas di akhir tahun, dan nilai kas per sumur "
          "sudah berupa nilai kini selama sisa umur izin."),

    ("h2", "A.1 Business Model Canvas"),
    ("p", "Tabel A.1 menyusun model bisnis dalam sembilan blok *Business Model Canvas*. KehatiCarbon GeoMRV "
          "dirancang pertama-tama sebagai inovasi internal yang nilainya berupa biaya yang dihindari, lalu sebagai "
          "layanan yang dapat dilisensikan ke kontraktor kontrak kerja sama (KKKS) darat lain setelah terbukti."),
    ("table", dict(
        title="Business Model Canvas KehatiCarbon GeoMRV",
        widths=[3.4, 12.6],
        rows=[
            ["Blok", "Isi"],
            ["Segmen pelanggan", "(1) Internal PHE: perencanaan dan pengeboran sumur, pertanahan dan perizinan, HSSE, "
             "keberlanjutan; (2) Pertamina Drilling sebagai pengguna buku karbon per rig; (3) setelah TRL 7: KKKS "
             "darat lain di bawah koordinasi SKK Migas; (4) jangka panjang: pembeli kredit karbon berbasis alam."],
            ["Proposisi nilai", f"Lokasi sumur bebas kendala lahan sejak awal; PNBP dan rehabilitasi yang dihindari "
             f"±Rp{num(V, 1)} juta per sumur; utang karbon per sumur yang dapat diaudit; peringatan pembukaan di luar "
             "batas izin ≤12 hari; restorasi siap *offset* tanpa risiko *greenwashing*."],
            ["Saluran", "CIP lalu UIIA; integrasi ke alur persetujuan lokasi sumur dan dasbor perencanaan; forum teknis "
             "SKK Migas; publikasi ilmiah dan forum IATMI."],
            ["Hubungan pelanggan", "Layanan bersama (*shared service*) dengan analis per regional; pelatihan pengguna; "
             "laporan KPI kuartalan; pendampingan saat evaluasi lokasi."],
            ["Arus pendapatan / nilai", f"Tahap internal: biaya yang dihindari dan *charge-back* "
             f"±Rp{num(UE['phe']['per_well'], 0)} juta per sumur ke anggaran sumur. Tahap eksternal: lisensi "
             f"Rp{E.LIC['price']} juta per sumur ter-siting. Opsi: jasa MRV restorasi dan kredit karbon sukarela."],
            ["Sumber daya utama", "Model GeoAI dan data plot terkalibrasi (aset yang sulit ditiru); jaringan plot Taman "
             "Kehati; tim analis GIS/data; akses data izin; infrastruktur awan."],
            ["Aktivitas utama", "Kalibrasi dan validasi model; penapisan lokasi dan LCP; pemantauan batas izin; "
             "akuntansi karbon per sumur; MRV restorasi; pemeliharaan perangkat lunak."],
            ["Mitra utama", "Pertamina Drilling; SKK Migas, Kemenhut, ATR/BPN; BRIN, BIG, perguruan tinggi; Perhutani "
             "dan pemda; lembaga validasi dan verifikasi terakreditasi; penyedia citra terbuka (Copernicus, NASA)."],
            ["Struktur biaya", f"CAPEX pilot Rp{M(I0_PI)} M dan skala PHE Rp{M(I0_PH, 1)} M; OPEX Rp{M(O_PI)} M dan "
             f"Rp{M(O_PH, 1)} M per tahun. Biaya terbesar adalah analis ({pct(OPEX_ANALYST / O_PH)} OPEX PHE) dan "
             f"pengukuran ulang plot ({pct(OPEX_PLOTS / O_PH)})."],
        ])),

    ("h2", "A.2 Value Proposition Canvas"),
    ("p", "Tabel A.2 memetakan pekerjaan, masalah, dan manfaat yang dicari setiap segmen terhadap fitur yang "
          "meredakannya. Setiap baris berujung pada fitur yang terukur, sehingga kecocokan produk dan pengguna dapat "
          "diuji dengan KPI pilot pada Subbab 3.2."),
    ("table", dict(
        title="Value Proposition Canvas per Segmen Pengguna",
        widths=[2.6, 3.0, 3.5, 2.9, 4.0],
        rows=[
            ["Segmen", "Pekerjaan", "Masalah (*pains*)", "Manfaat dicari (*gains*)",
             "Pereda masalah dan pencipta manfaat"],
            ["Perencanaan dan pengeboran sumur", "Memilih *pad* yang dapat dibor tepat waktu",
             "Lokasi tertahan status lahan; rig *standby*; NPT", "Jadwal pasti; sedikit relokasi",
             "Penapisan hutan, LSD, biodiversitas sebelum akuisisi; tiga alternatif dengan ΔRp"],
            ["Pertanahan dan perizinan", "Membebaskan lahan; mengurus PPKH dan KKPR",
             "Proses panjang; PNBP tahunan; kompensasi", "Luas kawasan hutan minimum",
             "Permukaan biaya Rupiah; Δha hutan dan LSD per alternatif"],
            ["HSSE", "Menjaga kepatuhan dan keselamatan survei",
             "Pembukaan di luar batas (sanksi 10× PNBP); survei medan berbahaya", "Bukti PROPER; insiden nol",
             "Footprint Watch ≤12 hari; survei hanya di lokasi terpilih"],
            ["Keberlanjutan (NZE)", "Melaporkan dan menurunkan emisi",
             "Karbon lahan tak terhitung; klaim *offset* berisiko", "Angka per sumur yang dapat diaudit",
             "Well Carbon Ledger; rekening wajib vs sukarela; batas bawah selang"],
            ["KKKS darat lain", "Sama dengan PHE", "Tidak punya model terkalibrasi", "Layanan siap pakai",
             "Lisensi per sumur; data plot lintas wilayah"],
        ])),

    ("h2", "A.3 Ukuran Peluang"),
    ("p", f"Tabel A.3 menaksir nilai kas yang dapat dihindari per tahun dengan nilai kasus dasar ±Rp{num(V, 1)} juta "
          "per sumur. TAM dan SAM adalah batas atas karena tidak semua sumur berada di kawasan hutan dan sebagian "
          f"berada di lepas pantai; SOM memakai jumlah sumur Tabel V. SOM skala PHE (Rp{M(80 * V, 1)} M per tahun) "
          f"sudah {num(80 * V / UE['phe']['ann'], 1)} kali biaya platform teranualisasi."),
    ("table", dict(
        title="Ukuran Peluang (TAM, SAM, SOM) dalam Nilai Kas yang Dihindari",
        widths=[2.2, 8.0, 2.0, 3.8],
        rows=tam_table(), center_cols=[2, 3])),

    ("h2", "A.4 Rincian Biaya Investasi dan Operasi"),
    ("p", "Tabel A.4 merinci CAPEX dan OPEX. Rincian skala PHE adalah asumsi penulis untuk tiga tim regional dengan "
          "harga satuan yang sama dengan pilot (plot Rp10 juta, analis Rp175 juta per orang per tahun). Pada skala "
          "PHE, biaya didominasi SDM dan pengukuran lapangan, bukan perangkat lunak, sehingga efisiensi terbesar datang "
          "dari berbagi plot antarregional."),
    ("table", dict(
        title="Rincian CAPEX dan OPEX Platform",
        widths=[2.6, 9.4, 2.0, 2.0],
        rows=cost_table(), center_cols=[2, 3])),

    ("h2", "A.5 Proyeksi Arus Kas Tahunan"),
    ("p", f"Tabel A.5 menyajikan arus kas skala PHE kasus dasar. Investasi Rp{M(I0_PH, 1)} M di tahun 0 tertutup "
          f"pada tahun pertama karena nilai kas yang dihindari (Rp{M(80 * V)} M per tahun) jauh di atas OPEX. Tabel "
          f"A.6 menunjukkan bahwa skala pilot menghasilkan arus kas positif kecil (Rp{num(PB['net'], 0)} juta per "
          "tahun) yang belum cukup menutup investasi dalam lima tahun; pilot dibenarkan sebagai biaya validasi, bukan "
          "sebagai proyek yang berdiri sendiri."),
    ("table", dict(
        title="Arus Kas Tahunan Skala PHE, Kasus Dasar (80 Sumur per Tahun)",
        widths=[4.1] + [1.7] * 7,
        rows=cashflow_table("phe", 80), center_cols=list(range(1, 8)))),
    ("table", dict(
        title="Arus Kas Tahunan Skala Pilot, Kasus Dasar (10 Sumur Hutan per Tahun)",
        widths=[4.1] + [1.7] * 7,
        rows=cashflow_table("pilot", 10), center_cols=list(range(1, 8)),
        note="Nilai bayangan karbon dilaporkan terpisah dan tidak masuk arus kas. Dengan nilai itu, NPV pilot "
             f"menjadi Rp{M(PB['npv_c'])} M.")),

    ("h2", "A.6 Indikator Kelayakan Seluruh Skenario"),
    ("p", "Tabel A.7 merangkum NPV, IRR, *payback* sederhana dan terdiskonto, serta rasio manfaat-biaya (BCR) untuk "
          "enam skenario dan satu skenario *ramp-up*. Skenario *ramp-up* menganggap adopsi bertahap 20, 40, 60, lalu "
          f"80 sumur per tahun; NPV-nya tetap positif (Rp{M(RAMP['npv'], 1)} M) dengan *payback* terdiskonto "
          f"±{num(RAMP['dpb'], 1)} tahun, sehingga kelayakan tidak bergantung pada adopsi penuh sejak tahun pertama. "
          "IRR skala PHE sangat tinggi karena investasinya kecil dibanding arus kas tahunan; indikator yang lebih "
          "bermakna adalah NPV dan titik impas."),
    ("table", dict(
        title="Indikator Kelayakan Finansial per Skenario",
        widths=[2.6, 1.3, 1.1, 2.0, 1.4, 1.5, 1.4, 1.4, 1.6, 1.7],
        rows=feasibility_table(), center_cols=list(range(1, 10)), bold_rows=[5],
        note="BCR = nilai kini manfaat kas / nilai kini (CAPEX + OPEX). Skenario tinggi memakai tarif L1. Tanda – "
             "berarti tidak terdefinisi karena arus kas tahunan negatif; >5 berarti belum kembali dalam horizon lima "
             "tahun.")),

    ("h2", "A.7 Titik Impas dan Nilai Ambang"),
    ("p", f"Titik impas jumlah sumur diturunkan dari Persamaan (6): N^{{*}} = (O + I_{{0}}/AF) / V = "
          f"({rj(O_PH)} + {rj(I0_PH)}/{num(E.af(E.R, E.H), 3)}) / {num(V, 1)} = {num(SW['n'], 1)} sumur per tahun "
          f"untuk skala PHE dan {num(E.breakeven(I0_PI, O_PI, V), 1)} sumur untuk pilot. Tabel A.8 memperluas logika "
          "yang sama ke setiap parameter: nilai ambang adalah nilai yang membuat NPV tepat nol bila parameter lain "
          "tetap pada kasus dasar. Ruang aman terbesar ada pada biaya (OPEX boleh naik hampir tiga kali), sedangkan "
          "ruang aman terkecil ada pada luas hutan yang dihindari dan jumlah sumur; keduanya menjadi kriteria gerbang "
          "keputusan pada Tabel A.15."),
    ("table", dict(
        title="Nilai Ambang Parameter pada Skala PHE",
        widths=[4.6, 3.0, 4.6, 3.8],
        rows=switch_table(), center_cols=[1, 2, 3])),

    ("h2", "A.8 Sensitivitas Satu per Satu"),
    ("p", "Tabel A.9 adalah angka di balik Gambar 2. Ayunan terbesar berasal dari tarif PNBP karena kelas L2 bernilai "
          "empat kali L1; karena itu verifikasi kelas kawasan di lokasi pilot adalah langkah dengan nilai informasi "
          "tertinggi."),
    ("table", dict(
        title="Sensitivitas NPV Lima Tahun (Kas) Skala PHE",
        widths=[4.8, 2.0, 2.4, 2.0, 2.4, 2.4],
        rows=tornado_table(), center_cols=[1, 2, 3, 4, 5])),

    ("h2", "A.9 Simulasi Monte Carlo"),
    ("p", f"Simulasi mengambil {num(MC['n_iter'], 0)} sampel acak dari distribusi segitiga (rendah, dasar, tinggi) "
          "untuk luas hutan, tarif PNBP, sisa umur izin, biaya rehabilitasi, jumlah sumur, dan OPEX secara "
          "independen. Tabel A.10 memuat dua varian: rentang penuh Tabel V dan rentang tarif yang dibatasi kelas L1 "
          f"(Rp2,2–6,6 juta). Varian konservatif tetap memberi peluang NPV positif {pct(MC1['p_pos'])} dengan median "
          f"Rp{num(MC1['p50'], 1)} M, dekat kasus dasar. Asumsi independensi adalah keterbatasan; luas hutan dan tarif "
          "dapat berkorelasi di wilayah berhutan lebat."),
    ("table", dict(
        title="Hasil Simulasi Monte Carlo NPV Skala PHE",
        widths=[6.0, 5.0, 5.0],
        rows=mc_table(), center_cols=[1, 2])),

    ("h2", "A.10 Peluang Kenaikan dari Standby Rig yang Dihindari"),
    ("p", f"Tarif harian rig darat 750 HP diestimasi USD 20/HP/hari × 750 HP = USD 15.000 (±Rp{num(E.RIG_DAY, 1)} "
          "juta). Tabel A.11 menambahkan *standby* yang dihindari per sumur ke kasus dasar. Dua jam saja sudah "
          "menaikkan NPV lebih dari sepertiga, dan satu hari penuh melipatgandakannya lebih dari lima kali. Nilai ini "
          "sengaja tidak dimasukkan ke kasus dasar sampai KPI hari *waiting on location* terukur di pilot."),
    ("table", dict(
        title="Dampak Standby Rig yang Dihindari terhadap NPV Skala PHE",
        widths=[4.2, 4.0, 4.0, 3.8],
        rows=upside_table(), center_cols=[0, 1, 2, 3])),

    ("h2", "A.11 Ekonomi per Unit dan Biaya Abatemen"),
    ("p", "Tabel A.12 menyajikan ekonomi per sumur dan per ton CO_{2}. Pada skala PHE, setiap Rupiah biaya platform "
          f"menghindarkan Rp{num(UE['phe']['value_ratio'], 2)} biaya kas, dan biaya abatemen bersihnya negatif: "
          "penurunan emisi dari siting menghasilkan penghematan, bukan biaya. Pada skala pilot, biaya abatemen bersih "
          "mendekati nol, yang kembali menunjukkan bahwa nilai platform adalah nilai skala."),
    ("table", dict(
        title="Ekonomi per Unit dan Biaya Abatemen",
        widths=[7.0, 4.5, 4.5],
        rows=unit_table(), center_cols=[1, 2])),

    ("h2", "A.12 Skenario Komersialisasi melalui Lisensi"),
    ("p", f"Setelah TRL 7, platform dapat dilisensikan ke KKKS darat lain. Harga Rp{E.LIC['price']} juta per sumur "
          f"dipilih di atas biaya per sumur PHE (±Rp{num(UE['phe']['per_well'], 0)} juta) dan di bawah nilai kas klien "
          f"(±Rp{num(V, 1)} juta), sehingga klien tetap memperoleh ±Rp{num(V - E.LIC['price'], 1)} juta per sumur dan "
          f"PHE menangkap {pct(E.LIC['price'] / V)} nilai. Biaya variabel Rp{E.LIC['var_cost']} juta per sumur "
          f"menutup analis dan plot tambahan, dan biaya tetap layanan Rp{E.LIC['fixed']} juta per tahun berlaku sejak "
          "klien pertama. Dengan adopsi 20, 40, dan 60 sumur pada tahun ketiga sampai kelima, Tabel A.13 memberi NPV "
          f"tambahan ±Rp{M(LIC['npv'], 2)} M. Skenario ini ilustratif dan tidak dipakai dalam kasus dasar."),
    ("table", dict(
        title="Arus Kas Skenario Lisensi ke KKKS Darat Lain",
        widths=[4.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0],
        rows=licence_table(), center_cols=list(range(1, 7)))),

    ("h2", "A.13 Analisis SWOT"),
    ("p", "Tabel A.14 menunjukkan bahwa kekuatan platform ada pada integrasi dan satuan Rupiah, sedangkan "
          "kelemahannya pada ketergantungan data izin. Strategi yang diturunkan adalah memakai kekuatan untuk "
          "merebut peluang 617 sumur tertahan, sambil menutup kelemahan data lewat Fase 0 dan kemitraan regulator."),
    ("table", dict(
        title="Analisis SWOT",
        widths=[8.0, 8.0],
        rows=[
            ["Kekuatan (S)", "Kelemahan (W)"],
            ["Satu-satunya yang menyatukan siting, batas izin, utang karbon, dan MRV restorasi (Tabel I); semua suku "
             "dalam Rupiah; data citra terbuka; biaya per sumur <0,1% biaya sumur; gerbang validasi mencegah salah "
             "hitung seperti Tabel II.",
             "Bergantung pada data koordinat sumur, poligon izin, dan LSD yang terbatas; nilai kas kuat hanya di "
             "kawasan hutan; tarif PNBP dan biaya rehabilitasi belum dari tabel resmi; TRL masih 3–4."],
            ["**Peluang (O)**", "**Ancaman (T)**"],
            ["617 sumur tertahan kendala lahan; target NZE 2060; Perpres 110/2025 membuka nilai ekonomi karbon; jalur "
             "CIP dan UIIA; replikasi ke KKKS lain dan ke Taman Kehati di seluruh wilayah kerja.",
             "Perubahan tarif atau aturan *offset*; harga karbon rendah dan pasar tipis; resistensi perubahan alur kerja "
             "perencanaan; sengketa sosial di luar jangkauan platform; keamanan data lokasi sumur."],
        ])),

    ("h2", "A.14 Gerbang Keputusan dan Pendanaan"),
    ("p", "Pendanaan mengikuti tahapan risiko. Fase 0 hampir tanpa biaya karena memakai data publik dan tenaga tim. "
          f"Pilot (CAPEX Rp{M(I0_PI)} M dan OPEX Rp{M(O_PI)} M per tahun) diajukan sebagai proyek CIP, lalu skala "
          "PHE dibiayai lewat *charge-back* per sumur sehingga biaya mengikuti jumlah sumur yang benar-benar dilayani. "
          "Tabel A.15 menetapkan kriteria lanjut atau berhenti di setiap gerbang, diturunkan langsung dari nilai "
          "ambang Tabel A.8."),
    ("table", dict(
        title="Gerbang Keputusan (Stage-Gate) dan Kriteria Lanjut",
        widths=[2.6, 2.4, 6.8, 4.2],
        rows=[
            ["Gerbang", "Waktu", "Kriteria lanjut", "Bila tidak terpenuhi"],
            ["G1: akhir Fase 0", "Maret 2027",
             f"Retrospektif menunjukkan Δhutan ≥{num(SW['a'], 2)} ha per sumur; data izin resmi tersedia; tarif "
             "PNBP terverifikasi", "Batasi ke modul Ledger dan MRV; tunda pilot"],
            ["G2: akhir pilot", "Desember 2027",
             "R^{2} ≥ 0,6 dan cakupan ≥90%; ≥90% lokasi terpilih tidak tertahan; waktu penapisan turun ≥50%",
             "Perbaiki model dengan plot tambahan; ulangi pilot terbatas"],
            ["G3: sebelum skala PHE", "Akhir 2028",
             f"Rencana ≥{num(SW['n'] + 0.5, 0)} sumur ter-siting per tahun di wilayah berhutan; integrasi TI lulus "
             "uji keamanan", "Operasikan di regional berhutan saja"],
            ["G4: kesiapan *offset*", "2029",
             "Rekening sukarela terpisah dan terverifikasi; pasar karbon berbasis alam aktif",
             "Tetap sebagai alat kepatuhan tanpa kredit"],
        ])),
]
