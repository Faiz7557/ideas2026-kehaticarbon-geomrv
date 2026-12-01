# GIS siting for oil and gas (LCP/MCDA), competitor benchmarks, and Pertamina/PHE context for KehatiCarbon GeoMRV

Scope note: these notes come from about 15 web searches (snippet level, few full-text fetches). Treat every number as "reported by the cited source". Numbers that come only from search snippets are marked [snippet]. Check them against the full paper before using them as headline figures in the paper.

## Q1. LCP / MCDA / AHP siting of well pads, access roads and pipelines; mitigation hierarchy; NNL/NPI commitments

### Takeaway
Least-cost path (LCP) over an AHP-weighted cost surface is an established method for routing pipelines and access roads. Reported construction-cost savings against a straight-line or existing route are about 14-29%, even when the route is longer. However, almost all published oil and gas applications use engineering, social and land-use cost criteria. Only a few add forest or biodiversity layers, and we found none that puts a carbon-stock term (tC/ha) into the cost surface for onshore well pads. That gap is KehatiCarbon's originality angle. The mitigation hierarchy (avoid, minimize, restore, offset) is the accepted governance frame: IFC PS6 asks for no net loss (NNL) in natural habitat and net gain in critical habitat, and IPIECA/IOGP promote the hierarchy for the oil and gas sector. KehatiCarbon's "smart siting" module is in effect the "avoid/minimize" step of the hierarchy, made quantitative and spatial.

### Cited Findings
**Quantitative LCP/MCDA results (pipelines)**
- Muş, Turkey natural gas pipeline (ISPRS Int. J. Geo-Inf. 2019, vol. 8(4):173): LCP plus multi-criteria evaluation plus line simplification gave a reported **20% cost reduction** against the built BOTAŞ line [snippet]. — [MDPI IJGI 8(4):173](https://www.mdpi.com/2220-9964/8/4/173)
- Caspian-region prototype, "Planning a Least Cost Gas Pipeline Route: A GIS & SDSS Integration Approach": the LCP route was 51 km against a 42 km straight line, but **14% cheaper** to build, mainly because it avoids urban/industrial cells [snippet]. The publication year may be earlier than 2015, so check it. — [ResearchGate](https://www.researchgate.net/publication/224057291_Planning_a_Least_Cost_Gas_Pipeline_Route_A_GIS_SDSS_Integration_Approach)
- An Ahvaz-Marun (Iran) example reports an existing line of 34 km against an LCP route of 35 km, with the LCP route **29% cheaper** [snippet]. The attribution is UNCLEAR: the snippet appeared under a page titled for the Isiolo-Nakuru (Kenya) study. Do not cite it without checking. — [ResearchGate (Isiolo-Nakuru page)](https://www.researchgate.net/publication/262261896_GIS_Analysis_and_Spatial_Modelling_for_Optimal_Oil_Pipeline_Route_Location_A_Case_Study_of_Proposed_Isiolo_Nakuru_Pipeline_Route)
- LCP uses Dijkstra-type algorithms, which guarantee an optimal least-cost path on the cost raster. AHP is the usual way to weight the criteria (one Senegal study weighted 16 criteria to get one optimal route and two alternatives) [snippet]. — [Academia.edu: MCDA + GIS LCP petroleum pipeline](https://www.academia.edu/43548775/Selection_of_Optimum_Petroleum_Pipeline_Routes_Using_A_Multi_Criteria_Decision_Analysis_and_GIS_Least_Cost_Path_Approach); [AHP in oil and gas pipeline route selection](https://www.researchgate.net/publication/252026994_The_application_of_AHP_in_oil_and_gas_pipeline_route_selection)
- Open-source tooling exists for building cost surfaces (CostMAP, 2019). — [arXiv 1906.08872](https://arxiv.org/pdf/1906.08872)

**Well pads, access roads, forest/biodiversity criteria**
- Delaware River Basin shale-gas assessment (2015): LCP over a cost surface was used to estimate the gathering pipelines and access roads needed for projected well pads, and the new forest edge from pads and rights-of-way was counted to measure **core-forest loss**. This is the closest template for KehatiCarbon's disturbance metrics. — [IRM-2015-U-011300 PDF](https://www.catskillcitizens.org/files/learnmore/irm-2015-u-011300.pdf)
- South-East Sulawesi, Indonesia (MDPI Resources 2017, 6(1):7): a "socio-ecological" GIS least-cost model for regional mining infrastructure. It used least-cost corridors to find routes with the least impact on social and environmental values, including biodiversity conservation areas. This is the closest Indonesian precedent (mining, not oil and gas). — [MDPI Resources 6(1):7](https://www.mdpi.com/2079-9276/6/1/7)
- Pinedale gas field, Wyoming: directional/pad drilling with up to **50 wells per pad**, so surface disturbance per well is **less than 1 acre** on some multiwell pads. The development areas were designated away from streams. A figure of "about 92% of the area left undeveloped" under the 2008 RMP appears in a garbled excerpt and is UNVERIFIED. — [AGI, The Pinedale Gas Field](https://www.americangeosciences.org/static/files/profession/petroleum-environment/AGI_PE_Pinedale_web_final.pdf)
- TNC "Development by Design" (Kiesecker): landscape-scale, predictive siting that steers development toward already-converted land. Its case studies include wind (Kansas) and mining (Western Australia). — [MDPI Land 3(1):167](https://www.mdpi.com/2073-445X/3/1/167); [TNC perspective](https://www.nature.org/en-us/what-we-do/our-insights/perspectives/our-clean-energy-future-is-not-just-about-how-its-also-where/)
- Indonesian student and university work uses AHP + cost-path analysis mostly for water pipelines. ITS Geoid used 7 criteria (slope, aspect, land cover, roads, rivers, flood-prone zones, soil) weighted by an expert questionnaire. UGM (2015) combined LCP and AHP with ALOS imagery. These show the method is locally established but not applied to carbon or biodiversity in oil and gas. — [ITS Geoid](https://journal.its.ac.id/index.php/geoid/article/download/1201/1488/8245); [Purwanto, UGM 2015 (Neliti)](https://media.neliti.com/media/publications/222956-penentuan-lokasi-optimum-jalur-pipa-pdam.pdf); [Wiharja & Purwanto (Neliti)](https://media.neliti.com/media/publications/238178-analisis-perbandingan-jalur-pipa-transmi-49087224.pdf)
- An ITS undergraduate thesis on a Pertamina EP gas processing facility location used pipeline-network cost minimization, not LCP. — [ITS repository](https://repository.its.ac.id/75889/1/2511100122-Undergraduate_Thesis.pdf)

**Mitigation hierarchy and NNL/NPI**
- IFC PS6 Guidance Note: dated 1 Jan 2012, updated 27 Jun 2019. — [IFC 2012 GN (PNNL mirror)](https://curie.pnnl.gov/system/files/2012-ifc-performance-standards-guidance-note-en.pdf)
- PS6 requirements: no net loss in natural habitat where feasible (with an alternatives analysis). — [CMS/IFC presentation](https://www.cms.int/dugong/sites/default/files/document/Conrad%20Savy%20-%20International%20Finance%20Corporation.pdf)
- Critical habitat requires net gain. — [FFI 2015, The Mitigation Hierarchy](https://www.fauna-flora.org/wp-content/uploads/2023/05/FFI_2015_The-Mitigation-Hierarchy.pdf)
- Critical habitat also requires no measurable adverse impact, no net reduction in CR/EN species populations, and long-term monitoring. — [IAIA PS6 training](https://www.iaia.org/downloads/WAB-PS6-training.pdf)
- Offsets are only for residual impact after avoid, minimize and restore. NNL is often measured against a counterfactual, which critics argue can still leave absolute biodiversity lower (orangutan case study). — [LJMU research online](https://researchonline.ljmu.ac.uk/id/eprint/29186/7/Financier%20performance%20standard%20misaligned%20with%20emerging%20nature%20positive%20requirements%20an%20orangutan%20case%20study.pdf)
- Critical habitat values can occur in modified habitat as well as natural habitat. — [CEPF workshop](https://www.cepf.net/sites/default/files/workshop_-_ifc_ps6_cepf_moon.pdf)
- A cross-sector guide to implementing the hierarchy (CSBI / The Biodiversity Consultancy). — [TBC PDF](https://www.thebiodiversityconsultancy.com/fileadmin/user_upload/A_cross-sector_guide_for_implementing_the_Mitigation_Hierarchy.pdf)
- IPIECA and IOGP have worked jointly on biodiversity and ecosystem services for about 20 years. They published a joint 2018 briefing on applying the mitigation hierarchy in oil and gas. IPIECA notes that recent work goes beyond the hierarchy toward NNL and net gain. — [IPIECA 2021 news](https://www.ipieca.org/insights/news/2021-a-big-year-for-biodiversity); [IPIECA SDG roadmap: Nature](https://www.ipieca.org/resources/sdg-roadmap/impact-opportunities/nature)
- IPIECA/IOGP/API sustainability reporting guidance (2020) asks companies to disclose NNL/net-gain commitments and how they apply the hierarchy "from early concept through to decommissioning". — [IPIECA Sustainability Reporting Guidance 2020](https://iogpeurope.org/wp-content/uploads/2021/09/ipieca_sustainability-guide-2020.pdf)
- Shell: new projects in critical habitat with FID from 2021 are to have a net positive impact (NPI), and Shell commits to net-zero deforestation from new activities from 2022. In FY2024, 62 such projects were in critical habitat and 61 had a Biodiversity Action Plan. In FY2025 there were 45, all with a BAP [snippet]. — [Shell Sustainability Report 2023](https://reports.shell.com/sustainability-report/2023/respecting-nature/biodiversity-and-ecosystems.html); [Shell 20-F FY2024](https://www.sec.gov/Archives/edgar/data/1306965/000130696525000007/shel-20241231.htm); [Shell 20-F FY2025](https://www.sec.gov/Archives/edgar/data/1306965/000162828026017024/shel-20251231.htm)

### Inferences
- The method (AHP + LCP) is mature and defensible, which supports feasibility. The novelty sits in the cost-surface content (carbon stock + biodiversity + KLHK forest status) and in linking the siting result to a per-well carbon ledger and post-construction monitoring. The literature does not cover that link.
- A defensible claim for the paper: published LCP pipeline studies report about 14-20% construction-cost savings. Present any carbon or disturbed-area saving for KehatiCarbon as a pilot hypothesis to be tested, not as an established result.
- Pad consolidation (Pinedale) and corridor co-location are "minimize" levers that KehatiCarbon could score.

### Gaps
- We found no peer-reviewed study that reports a % reduction in forest/carbon loss from optimized onshore well-pad siting. Candidates to search manually: Alberta ABMI/COSIA footprint work, Marcellus forest fragmentation work (Drohan, Slonecker), and OnePetro SPE HSE papers.
- BP, Equinor, Chevron, Eni and TotalEnergies biodiversity commitments were not retrieved. From memory, TotalEnergies has a no-exploration-in-UNESCO-natural-WHS commitment, but that is not verified here.
- No Pertamina/PHE NNL/NPI commitment was found.
- The full text of IPIECA/IOGP 2018 and of the IFC PS6 paragraph numbers was not fetched.

## Q2. Existing solutions and competitors: what they lack compared with an integrated drilling-lifecycle tool

### Takeaway
The market splits into four groups: (a) forest-carbon dMRV and ratings vendors (Sylvera, Kanop, Chloris, Pachama/Carbon Direct) aimed at carbon-credit projects; (b) deforestation and supply-chain monitors (GFW/GFW Pro) aimed at agricultural commodities; (c) biodiversity screening tools (IBAT, RepRisk Geospatial) aimed at early risk flags; and (d) Indonesian government systems (SIMONTANA land cover, SRN PPI registry) aimed at national reporting. None of them combines pre-FID siting optimization, permit-polygon compliance monitoring, and a per-well carbon-debt ledger for drilling operations.

### Cited Findings
- **Verra VM0047 (ARR) vetted data service providers:** Sylvera, Kanop and Chloris Geospatial were the first three. Treefera, CYCLOPS and Lobelia Earth were added later. Pachama is not on that list. — [ccarbon.info](https://www.ccarbon.info/news/verra-announces-vetted-data-service-providers-for-arr-methodology/)
- **Chloris Geospatial:** above-ground biomass stock and change at 10-30 m resolution, annual since 2000 (about 25 years), with dynamic baselines for VM0047. Pricing reportedly starts at USD 5,000/yr (vendor-adjacent source). — [ForestSource](https://forestsource.io/software/chloris-geospatial); [RestorationScope 2026](https://restorationscope.com/blog/arr-carbon-monitoring-software)
- **Sylvera:** rates the credibility of carbon-credit projects; it is not an operational planning tool. — [RestorationScope](https://restorationscope.com/blog/arr-carbon-monitoring-software)
- **Pachama:** reportedly acquired by Carbon Direct (dated Nov 2025 in the source). This is a secondary blog source, so verify it. — [Carbon Market Network](https://carbonmarketnetwork.com/blog/top-ai-mrv-companies-tranforming-carbon-markets/)
- **Global Forest Watch Pro (WRI, 2019):** deforestation and fire alerts and risk analysis for commodity supply chains and portfolios (palm oil, cocoa, soy; users include Cargill and Olam). It is not designed for oil and gas facility footprints. — [WRI release](https://www.wri.org/news/release-companies-can-now-quickly-and-accurately-monitor-deforestation-around-world); [GFW blog](https://www.globalforestwatch.org/blog/data-and-tools/a-new-tool-can-help-root-out-deforestation-from-complex-supply-chains/)
- **IBAT:** early-stage screening against the IUCN Red List, the WDPA and Key Biodiversity Areas. Its guidance uses a 10 km buffer for terrestrial oil and gas and 20 km for marine. — [IAIA webinar](https://iaia.org/biodiversity-screening-information-webinar/); [CMS: IBAT](https://www.cms.int/es/node/25116)
- **RepRisk Geospatial (built with IBAT, 2022):** about 73% of oil and gas projects are near environmentally sensitive sites, and about 81% of oil and gas pipelines are within 10 km of at least one. — [BusinessWire 2022](https://www.businesswire.com/news/home/20221025005126/en/RepRisk-Launches-First-of-its-kind-Biodiversity-Risk-Tool-Finds-73-of-Oil-and-Gas-Projects-Are-Near-Environmentally-Sensitive-Sites)
- **SIMONTANA (KLHK national forest monitoring system):** provides periodic, continuous land-cover data since 1990 in 23 land-cover classes, combines remote sensing with terrestrial plots, is publicly accessible, and was presented at FAO COFO. The "92% accuracy" figure comes from popular media and is UNVERIFIED. — [MenPAN-RB](https://menpan.go.id/site/berita-terkini/pantau-sumber-daya-hutan-dan-cegah-deforestasi-dengan-inovasi-simontana); [RM.id 2024](https://rm.id/baca-berita/government-action/229277/soifo-2024-simontana-pantau-hutan-indonesia-secara-akuratakuntabel); [IDN Times](https://www.idntimes.com/tech/trend/situs-perubahan-tutupan-lahan-dan-peringatan-deforestasi-c1c2-01-7cxy7-v99pnv)
- **SRN PPI:** KLH launched Beta V.1 on 25 Aug 2025. Under Perpres 110/2025, SRN PPI is used only for reporting mitigation and adaptation actions, and trading moves to a new Carbon Unit Registry System (SRUK), giving a dual registry under a 2026 regulation (reported as MoF Reg 6/2026; check the issuing ministry). — [Ecobiz Asia](https://ecobiz.asia/robust-srn-ppi-becomes-indonesias-key-asset-to-accelerate-a-high-integrity-inclusive-carbon-market/); [ICAP](https://icapcarbonaction.com/en/ets/indonesian-economic-value-carbon-nilai-ekonomi-karbon-trading-scheme); [Fastmarkets](https://www.fastmarkets.com/insights/indonesia-clears-forestry-projects-to-issue-carbon-credits-after-three-year-freeze/)

### Inferences
Possible comparison table for the paper (our assessment, not taken from a source):

| Capability | dMRV vendors | GFW/GFW Pro | IBAT/RepRisk | SIMONTANA/SRN | KehatiCarbon |
|---|---|---|---|---|---|
| Carbon baseline | Yes | Partial (tree loss) | No | Land cover only | Yes |
| Biodiversity layer | Limited | Limited | Yes (screening) | Limited | Yes |
| Pre-FID siting optimization (LCP) | No | No | No (buffers only) | No | Yes |
| Permit-polygon compliance monitoring | No | Alerts only, not by permit | No | No | Yes |
| Per-well carbon debt / payback | No | No | No | No | Yes |
| Offset readiness (SRN/SRUK, VM0047) | Yes (credits) | No | No | Registry only | Bridge |

- KehatiCarbon should present itself as an integrator built on these tools, not a replacement for them: SIMONTANA land cover, Chloris-type biomass, IBAT/KBA layers, and SRN/SRUK reporting all serve as inputs or outputs.

### Gaps
- SIGN-SMART was not found; it may be the BRIN/KLHK GHG inventory system "SIGN SMART", but this is unconfirmed.
- NCX, Planet Forest Carbon Diligence and Shell/BP/Chevron in-house biodiversity tools were not retrieved.
- Vendor pricing is from secondary blogs.

## Q3. Pertamina/PHE digital and innovation context, Taman Kehati and partners

### Takeaway
Pertamina's upstream digital push is real and documented: PHR digital twin and DICE dashboards, the Pertamina-Halliburton agentic-AI alliance (May 2026), and PGE G-Bionic. There is also a large internal innovation pipeline (the CIP leads to the Upstream Improvement & Innovation Awards, UIIA). The East Java fields already publish biodiversity (Kehati) programs and PROPER-linked surveys. We found no evidence of a PHE tool that couples GIS siting with a carbon/biodiversity ledger.

### Cited Findings
- PHR won an Upstream Energy Transformation Award at Dataiku Summit 2026. Its stack includes a Digital Twin Pipeline, predictive maintenance, and DICE dashboards covering drilling, lifting and production. PHR has drilled more than 1,300 new wells since August 2021. Integrating legacy systems is cited as a challenge. — [Ecobiz Asia](https://ecobiz.asia/phr-raih-upstream-energy-transformation-award-perkuat-operasi-migas-dengan-digital-twin-dan-ai/); [Teknogav 2024](https://www.teknogav.com/2024/11/transformasi-digital-pertamina-hulu.html)
- Pertamina and Halliburton (May 2026) are working together on agentic AI for subsurface interpretation, multilateral drilling and completion, and mature-field asset management, including pilots and technology transfer. — [CNBC Indonesia](https://www.cnbcindonesia.com/news/20260507141432-4-733122/pertamina-perkuat-aliansi-strategis-dorong-inovasi-digital-di-hulu); [Bisnis](https://market.bisnis.com/read/20260507/192/1972061/pertamina-dorong-inovasi-digital-di-sektor-hulu-migas)
- PGE G-Bionic (geothermal): 52 digital initiatives, drilling cost reduced by up to 6%, up to 100,000 productive hours optimized. — [ThinkGeoEnergy](https://www.thinkgeoenergy.com/pertamina-improves-geothermal-operations-efficiency-through-digital-transformation/)
- The innovation pipeline runs from CIP to UIIA. UIIA 2024 (Yogyakarta, 11-13 Dec 2024) reported Rp2.57 trillion in value creation. At Regional Jawa 2026, 108 teams took part (80 Gold, 28 Silver) and 15 advanced to UIIA 2026. Regional 4 had 84 teams competing for 21 UIIA slots, with UIIA 2026 on 14-17 Dec 2026. The HSSE category exists. UIIA 2022 included GIS-tagged entries (e.g., vessel tracking). — [PHE CIP page](https://phe.pertamina.com/inovasi-bisnis/cip-program); [ANTARA](https://www.antaranews.com/berita/4532158/pertamina-hulu-energi-jadikan-inovasi-landasan-ketahanan-energi); [RuangEnergi](https://www.ruangenergi.com/84-gugus-inovasi-unjuk-gigi-regional-4-bidik-prestasi-di-uiia-2026/); [PHE innovation list PDF](https://phe.pertamina.com/assets/files/innovation-lists.pdf)
- PEPC Regional 4 reported US$53 million in cost optimization in 2025, 170% of target. — [RuangEnergi](https://www.ruangenergi.com/pertamina-ep-cepu-regional-4-catat-optimasi-biaya-us53-juta-lampaui-target-170-persen-di-2025/)
- **Kehati, Sukowati Field:** planting of 5,000 mangrove seedlings at Pantai Sedayu Lawas (Brondong, Lamongan), a target of 4.4 ha of conservation-area expansion through reforestation, and Kehati reports for 2022-2024. — [PHE Kehati: Sukowati](https://phe.pertamina.com/en/kehati/pep-asset-4-field-sukowati); [PEPC Kehati](https://pepc.pertamina.com/en/kehati/pep-asset-4-field-sukowati)
- **Kehati, Cepu Field:** a 2023 biodiversity survey was a PROPER requirement. The GERBANG BLORA program added 4 ha of green open space, and the biodiversity index reached 1.10 in 2024. The 2026 monitoring report for Distrik II Nglobo recorded 58 flora species and 9 mammal species (46 individuals). — [PHE Kehati: Cepu](https://phe.pertamina.com/en/kehati/pep-aset-4-field-cepu); [Nglobo monitoring report 2026 PDF](https://phe.pertamina.com/uploads/2026/10/e3838e1e-2dba-4b17-a5d4-dc5596f0af1e.pdf)

### Inferences
- KehatiCarbon fits naturally into the CIP to UIIA path (HSSE/environment category). Existing Kehati monitoring (species lists, Shannon-type indices, reforestation hectares) can serve as ground truth for the biodiversity layer.
- Plausible partners (none confirmed as existing collaborations with PHE): BRIN for remote sensing/biomass, BIG for base maps (InaGeoportal), KLHK/KLH for SIMONTANA, PROPER and SRN, and local universities (ITS, UGM, Unair, UPN Veteran Jatim) for AHP expert panels.

### Gaps
- "iDROPS" and a PHE drilling digital twin were NOT found. Do not cite them without a primary source.
- No source was found on Pertamina using GIS or remote sensing specifically for HSSE or land-disturbance monitoring.
- No formal "Taman Kehati" (gazetted under PermenLH 3/2012) was confirmed at Sukowati, Poleng or Cepu; the pages describe Kehati programs.
- No PHE-BRIN or PHE-BIG MoU on geospatial work was found.

## Q4. Onshore Pertamina/PHE working areas in East Java for a pilot

### Takeaway
Zona 11 (Regional 4 Indonesia Timur, consolidated by PT Pertamina EP Cepu) is the East Java onshore cluster: Alas Dara Kemuning, Cepu, WMO, Randugunting, Sukowati, Poleng and Tuban East Java. Sukowati Field (Bojonegoro, onshore) is the strongest pilot candidate. It has active onshore wells, published Kehati programs, emission-reduction communications, and a CCUS pilot (600 t CO2 injected into well SKW-18 over 5 days).

### Cited Findings
- PEPC is the consolidator of Regional 4 Indonesia Timur (East Java through Sulawesi and Maluku to Papua). — [PHE news: 9 years of PEPC Regional Indonesia Timur](https://phe.pertamina.com/id/media/9-tahun-mengabdi-pepc-regional-indonesia-timur-perkuat-kolaborasi-untuk-wujudkan-kinerja-keberlanjutan-hulu-migas)
- Zona 11 covers Alas Dara Kemuning, Cepu, WMO, Randugunting, Sukowati, Poleng and Tuban East Java. Note that Poleng and WMO are offshore (Madura Strait/West Madura) and only some of the others are onshore; this split is from domain knowledge, not from the source. — [Kabar5News](https://kabar5news.id/memperingati-21-tahun-pertamina-ep-cepu-perjalanan-panjang-menjaga-ketahanan-energi-indonesia/); [blokTuban 2021](https://bloktuban.com/public/2021/11/25/tingkatkan-efisiensi-dan-koordinasi-wilayah-operasi-pertamina-lakukan-transformasi)
- Sukowati Field is in Bojonegoro (Zona 11), with an emissions-down, production-up story and a CCUS pilot (600 t CO2 into SKW-18 over 5 days). — [PHE: Sukowati turunkan emisi](https://phe.pertamina.com/id/media/sukowati-sukses-turunkan-emisi-dan-naikkan-produksi); [PHE: Gayatri Bojonegoro](https://phe.pertamina.com/media/gayatri-wujud-komitmen-pemberdayaan-masyarakat-bojonegoro-oleh-pep-sukowati-field)
- Cepu Block (Banyu Urip, operated by ExxonMobil Cepu Ltd; PEPC holds 45% PI): 129,915 BOPD at end-May 2026. Because the operator is not Pertamina, it is a less direct pilot. — [Banggairaya](https://banggairaya.id/21-tahun-pt-pertamina-ep-cepu-menjaga-ketahanan-energi-nasional-usung-tema-energizing-together-growing-beyond/)
- The Cepu Field (PEP Asset 4, the legacy Blora/Bojonegoro area including Distrik II Nglobo) has published Kehati monitoring. — [PHE Kehati: Cepu](https://phe.pertamina.com/en/kehati/pep-aset-4-field-cepu)

### Inferences
- Suggested pilot order: (1) Sukowati Field (Bojonegoro), with onshore wells, Kehati data and a decarbonization narrative; (2) Cepu Field/Nglobo (Blora), with teak-forest (Perhutani) interfaces that give a strong forest-carbon case; (3) the Jambaran-Tiung Biru gas field (Bojonegoro) as a stretch case, if it falls in scope.
- The Bojonegoro/Blora landscape is dominated by Perhutani teak forest and agriculture. The carbon-biodiversity cost surface would weigh state production forest, community land and riparian zones, which is a realistic setting for AHP-LCP.

### Gaps
- Exact operator names after the 2021 regionalization (PT Pertamina EP still holds the Sukowati and Cepu fields under PEPC Regional 4 coordination) and the onshore/offshore status of each Zona 11 asset need confirmation in a primary source.
- No public well-pad coordinates or permit (IPPKH/PPKH) polygons were found. A pilot would need a data request to PHE/SKK Migas, or KLHK PPKH maps.
- Jambaran-Tiung Biru operator and status were not researched here.
