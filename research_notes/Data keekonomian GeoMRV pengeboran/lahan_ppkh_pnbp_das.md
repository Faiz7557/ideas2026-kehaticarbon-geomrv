# Land footprint and forestry-permit costs of onshore oil & gas drilling in Indonesia (PPKH, PNBP PKH, rehabilitasi DAS, ASR)

Research date: 30 Nov 2026. Regulatory PDFs were pulled from peraturan.go.id and run through text extraction (pdftotext/OCR layer). Where the OCR was garbled, that is flagged. Rupiah values are written exactly as they appear in the source (Indonesian notation: "." is the thousands separator, "," is the decimal mark).

---

## Q1. Typical land footprint of an onshore well pad and access road (Indonesia and international)

### Takeaway
Recent Indonesian cases put the land needed per onshore well or pad project at **under 1 ha up to 4.4 ha** (2026 SKK Migas/KSP cases in East and Central Java). International single-well pads are typically **1.5–5 acres (≈0.6–2.0 ha)**, and full sites with roads and impoundments run **5–8 acres (≈2.0–3.2 ha)**. No standardized "luas tapak sumur" figure from Pertamina/PHE AMDAL documents was found online.

### Cited Findings
- **Indonesia, July 2026, three stalled projects and the land each needs:** Kedung Keris West (EMCL, Bojonegoro) **under 1 hectare**; Pertamina EP exploration well **Banyugeni-001** (Bojonegoro) **3.5 hectares**; **RBG Blok I gas field** (TIS Petroleum E&P Blora, Grobogan/Demak border) **4.4 hectares**. All three are stalled because the sites sit on Lahan Sawah Dilindungi (LSD) / LP2B. — [detikFinance, 8 Jul 2026](https://finance.detik.com/energi/d-8564791/3-sumur-migas-terhambat-pembebasan-lahan-ksp-turun-tangan)
- Same article: SKK Migas head Djoko Siswanto proposed converting LSD land for oil and gas with **replacement land 3 times the area converted** (3 ha replacement : 1 ha converted). Demak regency's **LP2B status covers 90%** of its area. A **minimum 87% Lahan Baku Sawah** must be kept at regional level before LSD/LP2B can be converted. Kedung Keris West potential is ~**15,000 bopd (~Rp 25 billion/day)**. — [detikFinance](https://finance.detik.com/energi/d-8564791/3-sumur-migas-terhambat-pembebasan-lahan-ksp-turun-tangan)
- **Worked example in PP 36/2024 (Penjelasan) for oil and gas in protection forest:** a PPKH of **20 Ha** valid **20 years**, of which **10 Ha** is used in year 1 (office facilities **L1 = 7,60 Ha**; pipeline network **L1 = 3,00 Ha**, as OCR'd; the subtotals are partly garbled). This is an illustrative example in the regulation, not a real project, but it shows the scale regulators assume for a migas PPKH. — [PP 36/2024, peraturan.go.id PDF](https://peraturan.go.id/files/pp-no-36-tahun-2024.pdf)
- Comparison example in the same Penjelasan, a telecom PPKH in production forest: **0,8 Ha** total = access road (L1) **0,76 Ha** + tower footprint (L1) **0,04 Ha**. This shows how access roads dominate small linear-infrastructure footprints. — [PP 36/2024](https://peraturan.go.id/files/pp-no-36-tahun-2024.pdf)
- **International:** a typical Pennsylvania Marcellus well site has a total land footprint of **"five to eight acres"**, including water impoundments, access roads and equipment. Multiple wells per site reduce per-well land use. — [American Geosciences Institute, *Petroleum and the Environment* (2018), "Land use in the oil and gas industry"](https://profession.americangeosciences.org/collections/publications/petroleum-environment-2018/land-use-oil-gas-industry/)
- International ranges per search summaries (not each verified on full text): about **3 acres per active pad** (US DOE footprint-reduction document); single-well pads generally **1.5–5 acres**; a pad for **4–8 horizontal wells ≈ 7.4 acres**; a low-impact example (Vermejo Park) of **0.6 acre** pads. — [US DOE, Footprint Reduction (PDF)](https://www.energy.gov/sites/prod/files/2016/08/f33/Footprint%20Reduction.pdf); [AGI Land Use factsheet](https://www.americangeosciences.org/static/files/profession/petroleum-environment/AGI_PE_LandUse_web_final.pdf); [Penn State EARTH 109](https://www.e-education.psu.edu/earth109/node/941)
- **Access road example (US, New Mexico permit):** maximum driving width **14 ft (≈4,3 m)**; maximum construction surface disturbance **25 ft (≈7,6 m)**. This is a single site-specific permit, not a general standard. — [NM OCD well file (search-result summary)](https://ocdimage.emnrd.nm.gov/imaging/filestore/hobbs/WF/260341/30025426240000_4_WF.pdf)
- **Unverified (search snippet only):** a PHE project document (2024) lists early civil works for wellpad preparation, access roads and pipeline ROW, plus forest-land compensation of **~165 ha (Blitar)** and **~125 ha (Cianjur)** for the whole project. These figures are project-level, not per well. Verify in the PDF before citing. — [PHE PDF](https://phe.pertamina.com/uploads/2024/10/c2d4f069-2e4d-4bff-8bd8-c27011718c15.pdf)

### Inferences
- **Road footprint rule of thumb:** ha per km = disturbance width (m) / 10. A 7,6 m disturbance corridor is therefore ≈ **0,76 ha/km**, and a 10–12 m corridor (road plus drainage plus cut/fill, common in hilly tropical terrain) is ≈ 1,0–1,2 ha/km. This is arithmetic, not a sourced Indonesian standard.
- For economic modelling, a defensible Indonesian per-well-pad land range is **~1–4,4 ha per pad** excluding long access roads (detik 2026 cases), with road length the main swing variable. This is exactly the variable a GeoAI siting tool can optimize.

### Gaps
- No public Pertamina EP/PHE AMDAL or UKL-UPL text with a "luas tapak sumur" or "lokasi sumur" figure was found (amdalnet documents are not indexed by search). Typical Indonesian practice is often quoted informally at ~1–2 ha per single-well pad, but **no citable source** was found for this.
- No Indonesian standard for access-road width in oil and gas (e.g., SKK Migas PTK) was found.

---

## Q2. PPKH rules and PNBP Penggunaan Kawasan Hutan (PNBP PKH) tariffs; PSDH/DR

### Takeaway
PNBP PKH is now governed by **PP 36/2024**, which revoked PP 33/2014, together with the procedure regulation **Permenhut 14/2025** (23 July 2025). The formula is **(L1×1×tarif) + (L2×4×tarif) + (L3×7×tarif) Rp/tahun**, charged every year for the life of the PPKH, with a one-time **PNBP Kompensasi = luas areal PPKH × tarif** in provinces short of forest-area adequacy. PP 36/2024's own worked example uses **Rp 6.600.000/ha/tahun** for oil and gas in hutan lindung. The official Lampiran tariff table could not be machine-read, so this value must be verified against the Lampiran.

### Cited Findings
- **PP 36/2024** (Jenis dan Tarif atas Jenis PNBP yang berlaku pada KLHK) was set 30 Sep 2024 and took effect 30 Oct 2024. It lists PNBP types including "penggunaan kawasan hutan" and "pelepasan kawasan hutan", and **revokes PP 33/2014**. — [BPK JDIH: PP 36/2024](https://peraturan.bpk.go.id/Details/302948/pp-no-36-tahun-2024)
- PP 36/2024 Pasal 2(1): "Tarif PKH = (L1 x 1 x tarif) + (L2 x 4 x tarif) + (L3 x 7 x tarif) Rp/tahun". Pasal 2(2): the tariff values are in the Lampiran. Pasal 2(3): L1/L2/L3 are detailed by Ministerial regulation. — [PP 36/2024 PDF](https://peraturan.go.id/files/pp-no-36-tahun-2024.pdf)
- **Definitions (PP 36/2024 Penjelasan):**
  - **L1** covers permanent supporting facilities (roads, offices, processing, etc.) and development/buffer areas.
  - **L2** covers temporary areas and/or areas with significant environmental impact that are technically reclaimable.
  - **L3** covers permanently damaged areas that cannot be optimally reclaimed.
  - The multipliers 1/4/7 reflect the level of ecological-damage risk.
  — [PP 36/2024 PDF](https://peraturan.go.id/files/pp-no-36-tahun-2024.pdf)
- **Worked examples in PP 36/2024 Penjelasan (OCR text). These are illustrative tariffs; the binding values are in the Lampiran:**
  - Oil and gas plus supporting facilities in **hutan lindung**: **1 x 6.600.000,00** per ha (L1), e.g. 10 ha → **66.000.000,00**/year.
  - Open-pit mining in hutan produksi: bukaan tambang **4.700.000,00**/ha; areal pengembangan **2.500.000,00**/ha (L1); L2 at 4 x 4.700.000,00.
  - Telecom in hutan produksi: **2.200.000,00**/ha.
  - Toll road in hutan produksi: **4.350.000**/ha.
  - Oil palm: **1.600.000** and **2.000.000**/ha.
  - Sugarcane: **550.000,00**/ha.
  — [PP 36/2024 PDF](https://peraturan.go.id/files/pp-no-36-tahun-2024.pdf)
- **Predecessor PP 33/2014** used PNBP = {(L1 x 1 x tarif) + (L2 x 4 x tarif)} Rp/tahun, with + (L3 x 7 x tarif) where L3 exists. Non-commercial use was Rp0,00. It revoked PP 2/2008 and took effect 90 days after promulgation. Its per-ha tariffs are in a separate Lampiran that was not retrieved. — [JDIH Kemenkeu, PP 33/2014 full text](https://jdih.kemenkeu.go.id/api/download/fulltext/2014/33TAHUN2014PP.htm)
- **Permenhut 14/2025** (Tata Cara Pengenaan, Penentuan, dan Pembayaran PNBP bidang Penggunaan Kawasan Hutan), set **23 July 2025** by Menteri Kehutanan Raja Juli Antoni. It implements PP 36/2024 Pasal 2(3) and Pasal 15. — [Permenhut 14/2025 PDF](https://peraturan.go.id/files/permenhut-no-14-tahun-2025.pdf). Key provisions:
  - Pasal 2: **PNBP PKH is charged every year for the validity of the PPKH**.
  - Pasal 3: **PNBP Kompensasi is charged once (1 kali)**.
  - Pasal 4: L1, L2 and L3 apply over the whole PPKH area. For non-mining uses, the "area tapak" categories explicitly include **"minyak dan gas bumi"**, panas bumi and EBT.
  - Pasal 15: PNBP PKH = (L1 x 1 x tarif) + (L2 x 4 x tarif) + (L3 x 7 x tarif). PNBP Kompensasi = luas areal PPKH x tarif, based on the area after boundary demarcation (penataan batas).
  - **Sanction (Pasal 23):** if the holder carries out prohibited activities before the PPKH work-area boundary is set, it pays **10 (sepuluh) kali tarif PNBP PKH** on the disturbed area per year since the PPKH was issued.
  - It revokes, among others, P.56/MENHUT-II/2008 on determining disturbed and reclamation areas.
- **Legal basis for PNBP Kompensasi:** Permenhut 14/2025 (consideration b) cites **PP 23/2021 Pasal 94 (5)–(6)**. PPKH holders in provinces whose forest-area adequacy is exceeded pay PNBP PKH. Holders in provinces **lacking** adequate forest area pay **PNBP PKH and PNBP Kompensasi**. — [Permenhut 14/2025](https://peraturan.go.id/files/permenhut-no-14-tahun-2025.pdf)
- **Proxy ecosystem-service values in PP 36/2024 (Penjelasan, example for geothermal environmental services; OCR):**
  - biodiversity value (A) = **Rp8.874.300 per hektar**
  - water-regulation value (B1) = **Rp49.790,50 per hektar**
  - carbon-degradation value (B2) = **Rp295.810,00 per hektar**
  - carbon-release value (B3) = **Rp295.810,00 per hektar**
  - The worked total for 200 ha in year 2 onward is **Rp1.843.980.100,00**.
  - These are not oil and gas tariffs, but they are an official government per-ha valuation of forest biodiversity and carbon.
  — [PP 36/2024 PDF](https://peraturan.go.id/files/pp-no-36-tahun-2024.pdf)

### Inferences
- Illustrative annual cost: a 3,5 ha well pad in hutan lindung, all classed L1 at the PP 36/2024 example rate of Rp 6.600.000/ha, costs ≈ **Rp 23,1 juta/tahun**. The same area classed L2 (×4) costs ≈ Rp 92,4 juta/tahun, and L3 (×7) ≈ Rp 161,7 juta/tahun.
- Because the charge applies every year over the PPKH term (20 years in the PP example), each hectare avoided or returned early saves roughly Rp 6,6 juta × years remaining (L1, hutan lindung). Successful reclamation that moves area out of L2/L3 also lowers the bill. This is the direct economic hook for a GeoAI siting and restoration-monitoring tool.
- The PP 36/2024 biodiversity value (Rp 8.874.300/ha) is a citable official shadow price for "biodiversity disturbance avoided".

### Gaps
- **The binding Lampiran tariff table of PP 36/2024 (Rp/ha/tahun by activity and forest function) was not machine-readable** in the peraturan.go.id file. The Rp 6.600.000 value is from the regulation's illustrative example and must be confirmed against the Lampiran.
- PP 33/2014 Lampiran values were not retrieved.
- The PNBP Kompensasi tariff (Rp/ha) was not found.
- PSDH and Dana Reboisasi (DR) on timber cleared during land clearing: Permenhut 14/2025 confirms PSDH/DR payment records are checked during PPKH verification. Rates (PSDH as a % of benchmark price; DR in USD/m³ by region and species group) were not extracted from PP 36/2024 or the Permendag/PermenLHK benchmark-price rules, so no numbers are given.
- Whether PP 23/2021 has been amended in 2024–2026 was not verified.

---

## Q3. Rehabilitasi DAS obligation, kompensasi, revegetation standards and cost per ha

### Takeaway
PPKH holders must carry out planting for rehabilitasi DAS, governed historically by PermenLHK P.59/2019 and now by PP 23/2021, PP 26/2020 and PermenLHK 23/2021. In provinces short of forest area they instead pay or provide compensation. The technical standards in PermenLHK 23/2021 are **625–1.100 batang/ha** (reboisasi) and a **≥75% growth-success threshold**, with three years of maintenance. No official Rp/ha unit cost was found.

### Cited Findings
- **PermenLHK No. 23/2021**, Pelaksanaan Rehabilitasi Hutan dan Lahan (BN 2021 No. 1314), was set **26 Nov 2021** and promulgated 1 Dec 2021. It implements **PP 26/2020** (Rehabilitasi dan Reklamasi Hutan) and revokes P.105/MENLHK/2018 as amended by P.2/MENLHK/2020. — [BN 1314/2021 PDF](https://peraturan.go.id/files/bn1314-2021.pdf)
  - **Density:** reboisasi is **"625 (enam ratus dua puluh lima) batang/hektare sampai dengan 1.100 (seribu seratus) batang/hektare"** (Pasal 7(4)). The agroforestry pattern requires main trees **≥400 batang/ha** plus intercrop/fence/firebreak plants ≥25% of main trees, or main trees ≥200 batang/ha where ≥500 batang/ha of intercrops already exist (Pasal 8(4)).
  - **Maintenance and replanting caps:** current-year maintenance allows replanting of up to **10%** of seedlings planted. Pemeliharaan I (year 2) allows up to **20%**. Pemeliharaan II (year 3) allows up to **10%**.
  - **Success criterion:** "Keberhasilan tumbuh tanaman … ditentukan paling sedikit **75%** (tujuh puluh lima persen) dari tanaman awal pada saat penanaman", assessed at the end of planting, Pemeliharaan I and Pemeliharaan II (Pasal 22). The same 75% threshold applies to Hutan Rakyat and Penghijauan (Pasal 47).
- **P.59/2019** on Penanaman dalam rangka Rehabilitasi DAS defines Penanaman Rehabilitasi DAS as planting inside and outside forest areas and makes it an obligation of borrow-use (pinjam pakai) permit holders. — [P.59/2019 (BPK)](https://peraturan.bpk.go.id/Download/356593/P.59-2019%20PENANAMAN%20REHABILITASI%20DAS.pdf) (search-result summary)
- **Permenhut P.87/2014** required IPPKH holders to complete rehabilitasi DAS planting before the IPPKH expires. — [pasal.id](https://pasal.id/peraturan/permen/permenhut-no-p-87-menhut-ii-2014-tahun-2014) (search-result summary)
- A UGM thesis identifies IPPKH/PPKH holders as the main subject of the rehab DAS obligation. It notes inconsistencies, including the lack of transitional rules when IPPKH became PPKH under the Cipta Kerja framework. — [UGM ETD](https://etd.repository.ugm.ac.id/home/detail_pencarian_downloadfiles/1676609) (search-result summary)
- **Cost basis:** an older Permenhut (2012, on compensation for rehabilitation plantings) says investment cost is calculated from the **standard RHL cost issued by central or regional government for the year concerned**. Regional DBH-DR-funded RHL follows regional standard costs (Perpres 33/2020). No fixed national Rp/ha figure exists in these rules. — [BN 410/2012](https://www.peraturan.go.id/files/bn410-2012.pdf); [PMK 216/2021](https://jdih.kemenkeu.go.id/download/b36fac1f-1d14-4343-855b-822d3a3490a6/216~PMK.07~2021Per.pdf) (search-result summaries)
- **Reclamation success assessment:** reclamation of forest used under borrow-use permits is assessed under **P.60/Menhut-II/2009**, using planted area, **persentase tumbuh** (healthy plants / target plants × 100%), plants per ha, species composition and plant health. One Kalimantan mining case scored **76,07%** using 4×4 m spacing (**625 trees/ha**). — [Promine journal (UBB)](https://journal.ubb.ac.id/index.php/promine/article/download/1793/1236); [BN 317/2009](https://peraturan.go.id/files/bn317-2009.pdf) (search-result summaries)
- **Other benchmark:** PermenLHK 39/2016 sets a minimum of **625 seedlings/ha** for enrichment planting and requires **≥90% survival at the end of year 3**. This is a forest-management rule, not a PPKH rule. — [PermenLHK 39/2016](https://peraturan.bpk.go.id/Download/156269/Permen%20LHK%20Nomor%2039%20Tahun%202016.pdf) (search-result summary)

### Inferences
- An MRV platform can directly operationalize the **75% growth-success threshold** in PermenLHK 23/2021 and the P.60/2009 indicators (area, persen tumbuh, density 625–1.100/ha, species composition, health) as satellite and drone KPIs.
- The ratio of rehab DAS planting area to PPKH area is widely described as **at least 1:1**, but this ratio **was not confirmed** in the primary text retrieved here (see Gaps).

### Gaps
- **Rehab DAS ratio (e.g., 1:1)** and the exact PP 23/2021 article: not verified in the primary text.
- **Rp/ha cost of rehab DAS / RHL planting:** no official KLHK unit cost or company-reported figure was found. Search for "Standar Biaya RHL" per BPDAS, or SBM (Standar Biaya Masukan) of KLHK/Kemenhut. Many practitioners cite tens of millions Rp per ha including 3 years' maintenance, but **no citable source was found; do not use without one**.
- The P.60/2009 scoring matrix and minimum pass score were not extracted, and whether P.60/2009 has been superseded under the PP 26/2020 regime was not confirmed.

---

## Q4. Time to obtain PPKH and AMDAL/UKL-UPL; drilling delays from land and permit issues

### Takeaway
Land and permit problems remain the leading non-technical cause of unexecuted drilling. In June 2026 SKK Migas reported **617 of 832 planned exploitation wells (≈74%) not yet drilled**, mainly because of land-acquisition permits. The same problem was quantified as **33% of plan shortfalls in 2013** and **41 drilling activities delayed in 2015**. No official PPKH processing time was found.

### Cited Findings
- **4 June 2026, DPR Komisi XII hearing (SKK Migas head Djoko Siswanto):**
  - **832** exploitation wells were planned in the WP&B; **215 (25%)** were drilled; **617** were stalled by non-technical obstacles, chiefly land-acquisition permits; **34** exploration wells were still pending.
  - Quote: "perizinan hampir selesai, namun ada beberapa perizinan yang belum selesai terutama menyangkut pembebasan lahan".
  - He requested a permit exemption for **at least 4 years** and estimated **~61,700 barrels** (≈30,000 bopd) of potential from the 617 wells, at a minimum of 100 bopd per well.
  — [KabarBursa, 4 Jun 2026](https://www.kabarbursa.com/makro/skk-migas-keluhkan-izin-lahan-ratusan-sumur-belum-bisa-dibor)
- **July 2026:** the Presidential Staff Office (KSP) intervened in **3 wells/projects** blocked by LSD/LP2B land status (Kedung Keris West, Banyugeni-001, RBG Blok I). The KSP head called upstream permit obstacles a matter of national strategic sovereignty. — [detikFinance, 8 Jul 2026](https://finance.detik.com/energi/d-8564791/3-sumur-migas-terhambat-pembebasan-lahan-ksp-turun-tangan)
- **2013:** SKK Migas said non-technical obstacles such as permits and land acquisition caused **33%** of the previous year's plan not being met. — [Republika, 20 Mar 2013](https://ekonomi.republika.co.id/berita/mjy8e3/lahan-kendala-terbesar-industri-migas) (search-result summary)
- **2015:** **41** drilling activities were held up by long permit and land-procurement times. — [search-result summary; see Katadata](https://katadata.co.id/telaah/2017/10/03/formula-baru-mengatasi-masalah-373-perizinan-hulu-migas)
- **Permit count:** Katadata (2017) reported **373** permits in upstream oil and gas, later streamlined. ESDM announced upstream permits condensed to **"9 pintu"**. — [Katadata](https://katadata.co.id/telaah/2017/10/03/formula-baru-mengatasi-masalah-373-perizinan-hulu-migas); [Ditjen Migas](https://migas.esdm.go.id/post/Perizinan-Hulu-Migas-Diringkas-Jadi-9-Pintu)
- SKK Migas has called for a lex specialis to simplify permitting bureaucracy. — [detikFinance](https://finance.detik.com/energi/d-8207582/perizinan-di-hulu-migas-masih-berbelit-skk-migas-minta-dpr-bikin-aturan-ini/amp) (search-result summary)
- A BPK audit (2018) of permit and land-acquisition management in upstream oil and gas found inadequate staffing and unclear budgets for SKK Migas support. — [DPR PA3KN brief](https://berkas.dpr.go.id/pa3kn//analisis-tematik-akuntabilitas/public-file/analisis-ringkas-cepat-public-45.pdf) (search-result summary)

### Inferences
- Each stalled development well represents roughly ≥100 bopd of foregone production (SKK Migas's own assumption). Tools that pre-screen pad sites against kawasan hutan, LSD/LP2B and land-tenure layers before acquisition can reduce this non-technical attrition. The 617-well backlog is the strongest current motivating statistic.

### Gaps
- **No official or average processing time** for PPKH or AMDAL/UKL-UPL for a drilling location was found. The statutory service-level timelines in PermenLHK 7/2021 (now under the Ministry of Forestry) and in PP 22/2021 for AMDAL were not retrieved.
- No breakdown of the 617 wells by permit type (PPKH vs private land vs LSD/LP2B) was found.

---

## Q5. ASR (Abandonment and Site Restoration) in Indonesian PSCs

### Takeaway
**Permen ESDM 15/2018** (Kegiatan Pascaoperasi pada Kegiatan Usaha Hulu Migas) requires contractors to plan and fund post-operation activities. These cover dismantling facilities, permanent well plugging and **site restoration (pemulihan lokasi)**. Contractors must build an escrow-style reserve gradually through the WP&B, and the reserve is cost-recoverable under cost-recovery PSCs.

### Cited Findings
- Permen ESDM 15/2018 covers dismantling equipment and installations, permanent well plugging and abandonment, **site restoration** and equipment disposal, carried out before or at the end of the contract. It was signed **21 Feb 2018**, took effect **23 Feb 2018**, and is listed as in force. — [Ditjen Migas](https://migas.esdm.go.id/post/permen-esdm-tentang-kegiatan-pasca-operasi-pada-kegiatan-usaha-hulu-minyak-dan-gas-bumi); [JDIH ESDM PDF](https://jdih.esdm.go.id/storage/document/Permen%20ESDM%20Nomor%2015%20Tahun%202018.pdf); [BPK](https://peraturan.bpk.go.id/Details/142603/permen-esdm-no-15-tahun-2018)
- **Funding (Pasal 11):** the contractor must reserve funds equal to the estimated post-operation cost, deposited gradually per the WP&B. Interest on the reserve counts toward the required amount.
  - Under **cost recovery**, the reserve is a recoverable operating cost.
  - Under **gross split**, the contractor bears it, and it is deductible for income tax.
  - Pasal 15–16 govern shortfalls and surpluses at contract end; under gross split, leftover funds return to the contractor.
  — [pasal.id summary of Permen ESDM 15/2018](https://pasal.id/peraturan/permen/permen-esdm-no-15-tahun-2018) (search-result summary; verify article numbers in the JDIH PDF)
- Industry press reports friction in implementing the ASR reserve mechanism. — [Dunia Energi](https://www.dunia-energi.com/?p=17068) (search-result summary)

### Inferences
- In forest areas, ASR site restoration overlaps with PPKH reclamation and revegetation duties: PNBP PKH stays at L2/L3 multipliers until reclamation is certified. ASR funds and PNBP savings therefore both depend on verifiable revegetation success, which a GeoMRV layer can provide.

### Gaps
- The specific site-restoration technical criteria in Permen ESDM 15/2018 (e.g., revegetation standards, return-to-original-condition tests) were not extracted.
- ASR cost per onshore well (USD/well) was not found in this pass.
- Whether Permen ESDM 15/2018 was amended in 2024–2026 was not verified.
