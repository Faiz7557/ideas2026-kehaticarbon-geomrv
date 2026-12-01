# GeoAI for Above-Ground Biomass (AGB) Estimation and Technology-Stack Costs (Tropical / Indonesian Context)

Research notes for the IDEAS 2026 (Pertamina Hulu Energi) paper on a GeoAI Digital MRV platform. Compiled 30 Nov 2026. Every number below has a source. Where a number came only from a search-engine summary of the source and the page itself was not opened, it is marked [snippet] and should be checked against the original before it goes into the paper. Assumptions are labelled ASSUMPTION.

## Q1. Published accuracy of AGB models (Sentinel-1, Sentinel-2, GEDI, fusion; RF/XGBoost/DL), tropical and Indonesian focus

### Takeaway
Multi-sensor fusion (S1+S2±L-band±GEDI) with RF/boosting/deep learning usually reaches R² around 0.6–0.78 and RMSE around 20–65 Mg/ha. Models built from Sentinel-2 alone do poorly in dense or regenerating Indonesian forest: one Sumatran peat/plantation study got R² 0.18 and RMSE about 143 Mg/ha. I found no peer-reviewed Indonesia-specific S1+S2+GEDI+RF study with reported metrics. The paper should therefore present its accuracy targets as ranges taken from international studies, not as Indonesian benchmarks.

### Cited Findings
- **Sumatra (Indonesia), Sentinel-2 + ML, timber plantation to peat forest:** random forest R² = 0.177, RMSE ≈ 143 Mg/ha. The most important predictors were NDVI2, B7, B8 and NDI45. Authors: Cahyaningtyas, Setiawan, Putra, Triantomo, Mulyadi, Setiadi, Vernimmen (SSRN preprint, not peer-reviewed) [snippet] — [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7234688)
- **Central Java (Indonesia), private forest, Sentinel-2:** stepwise linear regression on vegetation indices, R² = 0.81, RMSE 19–27 Mg/ha, with only about 15–30 plots (Askar et al. 2018, *Journal of Sensors*). This is a low-biomass private forest, not natural tropical forest [snippet] — [Wiley](https://onlinelibrary.wiley.com/doi/10.1155/2018/6745629)
- **Attention U-Net vs RF with GEDI as reference (S1 + S2 + ALOS-2 PALSAR-2):** attention U-Net R² 0.66 / RMSE 43.66 Mg/ha; RF R² 0.62 / RMSE 45.87 Mg/ha. A later version reports AU R² 0.65 / RMSE 44.02 and UNet 0.64 / 44.81 Mg/ha [snippet] — [arXiv 2311.03067](https://arxiv.org/pdf/2311.03067)
- **Fusing GEDI with EO data for large-area AGB mapping (JAG 2022):** adding Sentinel-1 and elevation predictors raised R² by 0.03–0.05 and lowered RMSE by 4–6 Mg/ha. The best models reached R² 0.66–0.74 and RMSE 55–81 Mg/ha [snippet] — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1569843222002965)
- **S1, S2, ALOS PALSAR-2 and GEDI across forest types (*Forests* 2024, 15(1):215):** S1+S2 was the best combination, with R² 0.72 and relative RMSE 17.65%. With GEDI L4A as the reference, R² was only 0.36–0.47 and RMSE 31.41–37.50 Mg/ha, and the GEDI L4A predictions underperformed across forest types [snippet] — [MDPI](https://www.mdpi.com/1999-4907/15/1/215); [ResearchGate](https://www.researchgate.net/publication/377624225)
- **Transferable multi-sensor CNN (S1/S2/ALOS-2/DEM), trained on GEDI, arXiv 2608.11638 (2026 preprint):** global model R² ≈ 0.78, RMSE ≈ 22.86 Mg/ha on held-out validation. Fine-tuning with a random forest on sparse field calibration plots brought local RMSE to about 15 Mg/ha, measured against field data, so the two figures are not directly comparable [snippet] — [arXiv](https://arxiv.org/abs/2608.11638)
- **S2 + PALSAR-2 time series, GEDI-trained vs field-trained (ISPRS J. 2026):** multi-temporal features raised R² from 0.41 to 0.47 and lowered RMSE from 64.94 to 61.90 Mg/ha with GEDI as the training reference. Field-inventory-trained models did better [snippet] — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0924271626001942)
- **Fragmented high-elevation forest, multi-sensor ML:** Sentinel-2 beat Sentinel-1, and fusing both was best (R² > 0.7). RF reached R² 0.74 and RMSE 39.93 Mg/ha. Gradient boosting beat RF overall [snippet] — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S2352938524001551)
- **"CarbonCred AI: An Artificial Intelligence-Driven Digital ..."**: I found no paper, product or company by this name. Results only covered generic AI-for-MRV commentary — [Carbon Pulse comment](https://carbon-pulse.com/566858/)

### Inferences
- Sensible accuracy targets for the paper's methodology: R² ≥ 0.6–0.7 and RMSE ≤ about 40–60 Mg/ha (or rRMSE about 20–35%) under spatial cross-validation, for S1+S2+GEDI fusion with RF/XGBoost. ASSUMPTION: these are derived from the international range above and have not been validated in Indonesia.
- GEDI-trained models seem to inherit GEDI L4A error, and field-calibrated models do better. This supports the paper's "field-plot calibration" step.
- Gradient boosting (XGBoost/LightGBM) and attention CNNs tend to beat RF by a small margin (ΔR² about 0.03–0.05 in the studies above), so RF/XGBoost is a defensible prototype choice.

### Gaps
- No peer-reviewed Kalimantan, Sumatra or Papua study with S1+S2+GEDI+RF/XGBoost metrics was found in this pass. Next step: search Google Scholar for "GEDI Kalimantan biomass" or "Sentinel-1 Sentinel-2 biomass Riau/Jambi".
- The "CarbonCred AI" paper could not be found. Ask the team for the DOI or venue, or drop the citation.
- Most metrics above come from search summaries. Check the figures against each paper's abstract before citing.

## Q2. Best practices: spatial CV, uncertainty (QRF), saturation, cloud cover/SAR, priors (ESA CCI, GEDI), change detection (Hansen/GFW), sensor specs

### Takeaway
Use spatial (block or buffered) cross-validation: random CV can badly overstate accuracy. Use quantile regression forests for per-pixel prediction intervals. Expect optical and C-band saturation in high-biomass forest, which is why GEDI and L-band help. Use ESA CCI Biomass and GEDI L4B as priors or benchmarks (both include per-pixel uncertainty). Use Hansen/GFW tree-cover loss for change detection. Sentinel-1A+1C restore a 6-day SAR revisit, and Sentinel-2 gives a 5-day revisit at the equator at 10 m.

### Cited Findings
**Spatial cross-validation**
- Ploton et al. 2020 (*Nature Communications*), using 11.8 million trees from central Africa: standard non-spatial validation suggested the model explained more than half of the AGB variation, but spatial validation that accounts for spatial autocorrelation showed "quasi-null predictive power" — [DOAJ/Nat. Commun.](https://doaj.org/article/628f13be6ee34becb88ef385ebe283e3); [HAL](https://hal.inrae.fr/hal-02936567v1/document)
- Counterpoint from Wageningen-led work (de Bruin et al.): spatial CV can be too pessimistic when many prediction points lie close to calibration points. They recommend inverse sampling-intensity weighting for clustered samples — [WUR edepot](https://edepot.wur.nl/569552)

**Uncertainty quantification**
- Freeman & Moisen (USDA Forest Service, 2015): QRF estimates the median and prediction quantiles without parametric assumptions. The 5th, 50th and 95th percentiles give per-pixel prediction intervals for biomass and canopy cover [snippet] — [USDA Treesearch](https://research.fs.usda.gov/treesearch/50423)
- Durante et al. 2019 (*Remote Sensing*), Mediterranean forest: QRF used for AGB mapping with uncertainty; independent validation R² 0.70, RMSE 10.25 t/ha [snippet] — [DOAJ](https://doaj.org/article/7e9561b7976d4e4091a127f4f2b941e7)
- QRF with Sentinel-1 + Sentinel-2 and spatial CV, producing an uncertainty map (desert shrub, China, PeerJ 2025) [snippet] — [PeerJ](https://peerj.com/articles/19099)
- A preprint argues that RF/XGBoost ensemble variance often gives poorly calibrated intervals, and proposes Neural Processes for calibrated GEDI interpolation (not peer-reviewed) — [arXiv 2601.16834](https://arxiv.org/html/2601.16834)

**Saturation and cloud cover**
- In dense forest, Sentinel-2 NDVI-type signals saturate, which "makes it impossible to differentiate" a forest of 150 t/ha from one of 500 t/ha (Indonesian study, Yogyakarta, UII AUTOMATA journal) [snippet] — [UII journal](https://journal.uii.ac.id/AUTOMATA/article/view/45198)
- C-band SAR typically saturates at about 100–150 t/ha, while L-band stays sensitive to higher biomass (Malaysian mangrove study, *Remote Sensing* 2018, 10:831) [snippet] — [MDPI](https://mdpi.com/2072-4292/10/6/831)
- Indonesian findings vary. L-band saturation in Indonesian tropical forest has been reported at about 50–200 t/ha, and one Kalimantan study found ENVISAT ASAR C-band backscatter correlated with AGB up to 250 t/ha [snippet] — [Univ. Munich thesis/papers via search](https://epub.ub.uni-muenchen.de/67704/1/remotesensing-10-00831-v2.pdf)
- In Kalimantan, optical data are limited by clouds, smoke and lack of illumination, while SAR works day and night and is almost weather-independent. A Riau study notes that frequent clouds and haze limit optical sensing in Asian tropical forests [snippet] — [Univ. Munich](https://edoc.ub.uni-muenchen.de/27363/1/Berninger_Anna_Luisa.pdf)

**Priors and benchmarks**
- ESA CCI Biomass v5 (2024): AGB in Mg/ha for 2010 and 2015–2021, with per-pixel standard deviation, at 100 m (1 ha) pixels. Uncertainty is propagated from the SAR measurements, the retrieval model and the merging procedure — [CCI Biomass fact sheet v5](https://admin.climate.esa.int/documents/2791/CCI_Biomass_product_fact_sheet_V5.0_20240319.pdf)
- ESA's data page now lists v7.0 (2005–2012 and 2015–2024, annual, with per-pixel uncertainty) — [ESA CCI Biomass data](https://climate.esa.int/en/projects/biomass/data)
- CEOS cautions against using single full-resolution CCI pixels because their uncertainty is very high, and notes the maps are not forest-masked, so users should apply their own forest mask — [CEOS](https://ceos.org/gst/cci-biomass.html)
- GEDI L4B: mean AGBD on a 1 km × 1 km grid built from L4A footprint predictions using hybrid model-based inference (Patterson et al. 2019). Its standard error combines the sampling and modelling components. Dubayah et al. 2022, DOI 10.3334/ORNLDAAC/2017 — [ORNL DAAC user guide](https://daac.ornl.gov/GEDI/guides/GEDI_L4B_Gridded_Biomass.html); [GEE catalog](https://developers.google.com/earth-engine/datasets/catalog/LARSE_GEDI_GEDI04_B_002)
- GEDI L4A footprint models: parametric OLS on simulated RH metrics, stratified by world region and plant functional type (e.g., evergreen broadleaf trees); Duncanson et al. 2022, *Remote Sensing of Environment* 270:112845. L4A Version 3 documentation revised 2026-06-05 — [ORNL DAAC L4A V3](https://data.ornldaac.earthdata.nasa.gov/public/gedi/GEDI_L4A_AGB_Density_V3/comp/GEDI_L4A_AGB_Density_V3.pdf); [DukeSpace](https://dukespace.lib.duke.edu/items/1ffcfd36-7079-452d-b918-7273ce06d376/full)

**Change detection (Indonesia context)**
- WRI/GFW: Indonesia lost about 258,000 ha of primary forest in 2024, down from about 290,000 ha in 2023 (Jakarta Post); another outlet reports about 260,000 ha, −11% — [Jakarta Post](https://www.thejakartapost.com/indonesia/2025/05/23/indonesia-lost-less-forest-in-2024-with-caveat)
- Other 2024 estimates use different methods and are not comparable: Ministry net deforestation 175,400 ha (gross 216,200 − reforestation 40,800) — [Jakarta Post](https://www.thejakartapost.com/indonesia/2025/03/25/deforestation-climbed-to-175000-ha-in-2024-ministry-admits.html); Auriga Nusantara 261,575 ha of primary plus secondary forest — [Mongabay](https://news.mongabay.com/2025/08/who-is-clearing-indonesias-forests-and-why/); TheTreeMap 242,000 ha of primary forest — [Nusantara Atlas](https://nusantara-atlas.org/indonesias-primary-forest-loss-slows-in-2024/)

**Sensor specs**
- Sentinel-2 MSI: 13 bands (4 at 10 m, 6 at 20 m, 3 at 60 m), 290 km swath. Two satellites phased 180° give a 5-day revisit at the equator (10 days with one satellite). S2A launched 2015, S2B 2017, S2C 2024 — [ESA Sentinel-2 overview](https://sentinel.esa.int/web/sentinel/missions/sentinel-2/overview); [SentiWiki](https://sentiwiki.copernicus.eu/web/s2-mission)
- Sentinel-1C launched 5 Dec 2024 on Vega-C. Together with S1A it restores the 6-day constellation revisit lost when S1B failed in 2022 — [ESA/Copernicus](https://sentinels.copernicus.eu/web/success-stories/interactive/from-launch-to-images-the-roadmap-to-sentinel-1c-operations); [ESA](https://www.esa.int/ESA_Multimedia/Images/2024/12/Vega-C_lofts_Sentinel-1C_into_orbit)

### Inferences
- Recommended protocol for the paper: spatial block CV (or buffered leave-location-out), plus QRF 5–95% prediction intervals per pixel, plus a calibration check (the share of plots falling inside the 90% interval).
- Sentinel-1 is the cloud-robust backbone. Sentinel-2 adds species and structure detail when cloud-free composites exist. GEDI addresses saturation in high-biomass stands. CCI and GEDI L4B are benchmarks or priors, not ground truth.

### Gaps
- Hansen GFC version and spatial resolution (30 m Landsat) were not confirmed from a primary source in this pass. Cite Hansen et al. 2013 *Science* and the GFW/UMD dataset page directly.
- No quantitative cloud-cover statistic for Indonesia was found (e.g., % of cloud-free Sentinel-2 scenes per year).
- No GEDI L4A tropical %RMSE numbers were extracted. They are in Duncanson et al. 2022, Table 4/5.

## Q3. Digital MRV (dMRV): definition, Verra/Gold Standard positions, cost-reduction claims

### Takeaway
Both Verra and Gold Standard are actively piloting dMRV. Gold Standard has draft VVB requirements under which validated dMRV solutions allow remote verification, with on-site visits only every 3 years. Verra has vetted third-party dMRV data providers for VM0047 and piloted remote-sensing forest-carbon dMRV with Pachama. I found no rigorous, peer-reviewed % cost reduction. The most-cited figure, 75%, is a vendor estimate.

### Cited Findings
- Gold Standard "DMRV Programme VVB Requirements v0.1" (pilot, Feb 2025) complement GS4GG validation and verification rules. Once a dMRV solution is validated, periodic remote verifications replace frequent on-site inspections, and on-site visits are needed only every three years — [Gold Standard PDF](https://globalgoals.goldstandard.org/standards/DMRV-Programme-VVB-Requirements-v.0.1.pdf)
- Gold Standard's 2022 dMRV pilot report compared dMRV with conventional MRV (waste projects); the summary showed no quantified cost figure — [Gold Standard report](https://goldstandard.org/sites/default/files/digitalmrv_climate_check_report.pdf)
- Verra and Pachama piloted digital measurement of forest carbon. Pachama's CEO said it delivers standardised digital carbon accounting "at a fraction of the time and cost" (no % given) — [Verra](https://verra.org/worlds-largest-carbon-program-pilots-digital-measuring-of-forest-carbon/)
- Verra vetted third-party DMRV providers to supply stocking-index data (satellite imagery, AI models, field-calibrated data) for VM0047 ARR projects. Each project is still reviewed by Verra and a VVB — [Verra VM0047/DMRV](https://verra.org/?p=80610)
- VM0048 (REDD) v1.0 is ICVCM CCP-approved, with conditions; a clarification was issued 31 July 2024 — [Verra VM0048](https://verra.org/methodology/vm0048/)
- Cost and time claim: digitising MRV "could reduce time and costs by 75%" (estimate by a Tymlez executive, quoted by Cointelegraph; vendor estimate, not measured) — [Cointelegraph](https://cointelegraph.com/magazine/dmrv-blockchain-carbon-trading)
- Throughput claim (SustainCERT): manual verification lets one officer verify 100–150 projects per year, while with dMRV one officer can verify 10 projects per day — [SustainCERT](https://sustain-cert.com/news/digital-verification-solutions-for-carbon-markets-could-fast-track-climate-action)
- Governance caution: AI models in carbon markets are often not disclosed or auditable, so AI should support rather than decide issuance, and human oversight must stay mandatory — [Carbon Pulse](https://carbon-pulse.com/566858/)
- EBRD has published a "Digitalised MRV Protocol" (not read in detail) — [EBRD PDF](https://intranet.ebrd.com/content/dam/ebrd_dxp/assets/pdfs/green/knowledge-hub/Digitalised%20MRV%20Protocol%20.pdf)

### Inferences
- Describe dMRV as "digital, largely automated data capture (satellite, sensors) + algorithmic quantification + digital reporting/verification workflows, with field calibration". Present cost savings as a claim, citing the 75% vendor estimate and the SustainCERT throughput figure, rather than as proven fact.

### Gaps
- No standard-body definition of dMRV was quoted verbatim. Check the Gold Standard dMRV pilot page or the EBRD protocol.
- No independent % cost reduction for forest dMRV versus manual MRV was found.

## Q4. Costs of the technology stack

### Takeaway
Satellite inputs (Sentinel-1/2, GEDI, CCI, Hansen) cost nothing. The main cost drivers are field plots (thousands of USD per ha of plot measured), commercial Earth Engine (from USD 500/month), cloud database hosting (about USD 64–128/month for managed Postgres in Jakarta), optional drone or LiDAR surveys, and high-resolution imagery (SkySat about USD 10–25/km² with 25 km² minimums). I found no Indonesian per-hectare drone survey price list, only component costs.

### Cited Findings
**Google Earth Engine (commercial)** [snippet from the official pricing page; check column alignment on the live page]
- Basic: USD 500/month platform fee, including 100 batch and 33 online EECU-hours per month — [GEE pricing](https://cloud.google.com/earth-engine/pricing?authuser=9)
- Professional: USD 2,000/month, including 500 batch and 166 online EECU-hours — [GEE pricing](https://cloud.google.com/earth-engine/pricing?authuser=9)
- Premium: "Contact us" — [GEE pricing](https://cloud.google.com/earth-engine/pricing)
- Usage beyond credits: USD 0.40/EECU-hour (0–10k h), 0.28 (10k–500k h), 0.16 (>500k h). Storage USD 0.000035616 per GiB-hour (≈ USD 0.026 per GiB-month, calculated) — [GEE pricing](https://cloud.google.com/earth-engine/pricing)
- Noncommercial/research use being free was **not confirmed** in this pass (the page fetch was truncated).

**Cloud hosting (Jakarta region, asia-southeast2)** [third-party aggregator; verify with the GCP calculator]
- Cloud SQL for PostgreSQL, Enterprise: db-standard-1 ≈ USD 64/month, db-standard-2 (2 vCPU, 7.5 GiB) ≈ USD 128/month, db-standard-4 ≈ USD 256/month, compute only (storage, backups and egress extra) — [Bytebase dbcost](https://www.bytebase.com/dbcost/cloudsql/instance/db-standard-2.md)
- Compute Engine VM price in Jakarta: not found.

**Field inventory, LiDAR, drones**
- Field plots: USD 2,000–5,000 per hectare for basic plot setup and measurement (Carnegie figure cited in Asner et al. 2013, Panama national carbon mapping) — [PMC3717137](https://pmc.ncbi.nlm.nih.gov/articles/PMC3717137/)
- Airborne LiDAR at national scale: about USD 1.00/ha over roughly 600,000 ha in Panama, and about USD 0.15/ha for a Colombian Amazon project (2013-era figures) — [PMC3717137](https://pmc.ncbi.nlm.nih.gov/articles/PMC3717137/)
- Drone LiDAR forest carbon inventory (France, 2026 guide): €30–80/ha for tens to hundreds of ha, plus €300–800 per ground calibration plot — [c-drone.fr](https://c-drone.fr/en/guides/forest-carbon-inventory-drone-lidar-price/)
- Drone vs plot inventory (Peruvian Amazon palms, *Nature Communications* 2025): USD 5/ha by drone versus USD 411/ha by plot-based methods (palm inventory, not carbon) — [Nature Comms](https://www.nature.com/articles/s41467-025-58358-5)
- Low-cost drone photogrammetry of tropical forest: about USD 10/ha (consumer quadcopter, one operator) [snippet; source attribution uncertain] — [arXiv 1912.07850](https://arxiv.org/pdf/1912.07850)
- Satellite SAR vendor claim of USD 1–15/ha for drone LiDAR (promotional, no primary source) — [Kumi Analytics](https://www.kumianalytics.com/blog/sar-vs-lidar)
- **Indonesia drone-mapping cost components (doran.id, article dated 23 Sep 2026):**
  - Pilot salaries: Rp5–8 million/month (junior), Rp8–15 million (experienced), Rp15–22 million (mining/energy sector)
  - Data processor: Rp4–8 million/month
  - Mapping software: about Rp26 million
  - Drone hardware: Rp50–100 million
  - Initial investment: about Rp60–120 million+
  - Operations per project: Rp1–3 million
  - Pilot certification: Rp1.5–6 million
  - No per-ha rate is given.
  - Source — [doran.id](https://doran.id/rincian-biaya-drone-mapping/)
- Indonesian productivity example: 1,306 ha of oil-palm estate mapped with DJI Zenmuse L3 LiDAR in 138 minutes of effective flight over two working days (no price given) — [Halo Robotics](https://halorobotics.com/studi-kasus-drone-pemetaan-perkebunan-sawit-lidar-dji-zenmuse-l3/)
- Indonesia NFI: about 3,000 permanent sample plots spread systematically nationwide. The UN-REDD Central Sulawesi NFI report has a section "6.4 Biaya per plot contoh" (cost per sample plot), but the PDF returned HTTP 403 and the figures were not extracted — [UN-REDD NFI Sulteng](https://un-redd.org/sites/default/files/2021-10/Laporan_Pelaksanaan_NFI_di_Sulteng___Ruslandi4_opt.pdf); [UN-REDD NFI doc](https://un-redd.org/sites/default/files/2021-10/Dokumen_NFI_no_2_Penyempurnaan_NFI_untuk_inventarisasi_karbon_hutan.pdf)

**High-resolution imagery (Planet)** [reseller and contract documents; indicative]
- SkySat 50 cm: USD 10–12/km², 25 km² minimum (SkyWatch, dated June 2026); example high-resolution archive rate USD 25/km² with a 5 km² minimum — [SkyWatch](https://skywatch.com/geospatial-data-providers/planet/); [SkyWatch help](https://intercom.help/skywatch-ab92e82e1a0a/en/articles/9151497-aoi-size-and-cost-requirements)
- UK G-Cloud 14: SkySat archive access £29,250 for 5,000 km²/yr; tasking minimum 25 km² — [G-Cloud pricing PDF](https://assets.applytosupply.digitalmarketplace.service.gov.uk/g-cloud-14/documents/93283/624361565153865-pricing-document-2024-05-06-2002.pdf)
- Older Apollo Mapping notice: SkySat order minimums of USD 15,000 (tasking) and USD 5,000 (archive) — [Apollo Mapping](https://apollomapping.com/blog/an-update-on-skysat-tasking-pricing-and-video-capabilities)
- No current PlanetScope per-km² list price was found (sales quote only).

### Inferences
- The figures above show why remote sensing plus sparse plots is cheap. At about USD 2,000–5,000 per ha of plot measured, a 30-plot calibration campaign is the largest variable cost. Satellite data are free and GEE Basic is about USD 6,000/yr. ASSUMPTION: plot count and costs must be scaled to the actual drilling-site area.
- Example annual stack for a prototype (ASSUMPTION, built from the cited unit prices):
  - GEE Basic: USD 500 × 12 = USD 6,000
  - Cloud SQL db-standard-2: USD 128 × 12 ≈ USD 1,536
  - Sentinel-1/2, GEDI, CCI and Hansen data: USD 0
  - Total excluding fieldwork and staff: about USD 7,500/yr
  - Free GEE noncommercial access would cut this further for academic prototyping, but that is unconfirmed (see Gaps).

### Gaps
- No Indonesian field inventory day rate or cost per plot or ha. Try the UN-REDD Sulteng PDF (403 here), KLHK/BRIN reports, or Indonesian forestry theses.
- No Indonesian drone mapping price per ha. Vendors quote per project, so request quotes.
- GEE noncommercial terms and quota tiers, and the Compute Engine VM price in Jakarta, were not verified.
- Indonesian airborne LiDAR cost per ha was not found.

## Q5. Technology Readiness Level (TRL) definitions

### Takeaway
Use the NASA 9-level TRL scale, or Indonesia's TKT (Tingkat Kesiapterapan Teknologi, the national equivalent). I found no SKK Migas or Pertamina-specific TRL guideline. A working GeoAI prototype tested on real site data fits about TRL 4–5, or TRL 6 if run as a full prototype in a representative operational environment.

### Cited Findings
- NASA TRL definitions:
  - TRL 1: basic research begins translating into R&D
  - TRL 2: application formulated, still speculative
  - TRL 3: analytical and lab studies, proof-of-concept model
  - TRL 4: component pieces tested together
  - TRL 5: breadboard tested in an environment as close to realistic as possible
  - TRL 6: fully functional prototype or representational model
  - TRL 7: prototype demonstrated in the operational (space) environment
  - TRL 8: qualified and ready for integration
  - TRL 9: proven in a successful mission
  - Source — [NASA SCaN TRL](https://www.nasa.gov/directorates/somd/space-communications-navigation-program/technology-readiness-levels/)
- Indonesia: TKT (Tingkat Kesiapterapan Teknologi) is defined in national regulation BN 1010/2016 as the maturity or readiness level of a technology, measured using a general guideline (pedoman umum) — [peraturan.go.id BN1010-2016](https://peraturan.go.id/files/bn1010-2016.pdf)
- Oil and gas: the 9-level DOE/NASA scale "lacks practical definition for E&P". RPSEA adapted a 7-level scale for petroleum technologies — [Hart Energy / E&P Mag](https://www.epmag.com/ep/exclusives/trls-serve-metric-gauging-progress-20361)
- British Council Indonesia annex with a TRL scale (not read in detail) — [British Council](https://www.britishcouncil.id/sites/default/files/annex_2_technology_readiness_level_trl.pdf)

### Inferences
- Suggested wording: "TRL 4 (TKT 4): validated in the laboratory or on historical data", rising to "TRL 5–6 after a pilot at a PHE drilling site with field plots". ASSUMPTION: this mapping is the authors' self-assessment.

### Gaps
- No SKK Migas PTK or Pertamina internal TRL/TKT guideline was found. Ask PHE mentors, or cite the BRIN/Kemenristek TKT measurement tool instead.
