# Data sources

Every external file or page that the analysis or the paper rests on. The same list is in `data_sources.csv`.

The copies under `data/raw/` were first read through a web reader on 17 December 2026. On **20 December 2026** the original files were downloaded from the regulator's website (zip kept in `../official_downloads/`) and compared with these copies using `python src/00_compare_with_download.py <folder>`. **Every file matches**: Figure 3.1 (120 values), Figure 3.2 (all five columns, 15 months), Figure 3.6 (45 values), the Western Australian postcode capacity file (310 postcodes, 1,424.5 MWh) and the historical voluntary file (12 years). The two national postcode files were also used to build `data/raw/cer_national_monthly_from_postcode_files.csv` (step 7). The regulator states the postcode data is current to 31 October 2026. The SHA-256 checksum of each original file is in `data/regulator_files_manifest.csv`; copies of the same files attached to the author's chat on 27 December 2026 are byte-identical to the originals in the zip, so the comparison holds at the level of the bytes, not only of the values.

## Clean Energy Regulator (Australia)

- **CER-QCMR-Q3-2026**: [Quarterly Carbon Market Report, September quarter 2026: consumer energy resources (report page)](https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-september-quarter-2026/consumer-energy-resources)
  - Publisher: Clean Energy Regulator. Used for: Parent page of Figures 3.1, 3.2 and 3.6 (paper reference CER 2026a).
  - Last checked: earlier, not re-checked 2026-12-17.
- **CER-FIG-3-1**: [Figure 3.1 data: cumulative battery capacity by state, monthly, July 2025 to September 2026](https://cer.gov.au/document/qcmr-q3-2026-figure-3-1)
  - Publisher: Clean Energy Regulator. Used for: Monthly national and Western Australian capacity (step 1, step 2).
  - Local copy: `data/raw/qcmr-q3-2026-figure-3-1.csv`.
  - Last checked: 2026-12-20. Matches the official download in all 120 values. The file states no unit; megawatt-hours is supported because the state columns sum to 15,288 against the published 15.3 GWh and because the postcode capacity file (usable kWh) agrees within 0.3% to March 2026.
- **CER-FIG-3-2**: [Figure 3.2 data: share of installations by size band and average size, monthly](https://cer.gov.au/document/qcmr-q3-2026-figure-3-2)
  - Publisher: Clean Energy Regulator. Used for: Average battery size and size-band shares (step 1, step 3).
  - Local copy: `data/raw/cer_size_bands_transcribed.csv`.
  - Last checked: 2026-12-20. Our file was typed in by hand with our own column names; it matches the official download in every column and month.
- **CER-FIG-3-6**: [Figure 3.6 data: retrofit and concurrent-installation shares, monthly](https://cer.gov.au/document/qcmr-q3-2026-figure-3-6)
  - Publisher: Clean Energy Regulator. Used for: Retrofit share in April and May 2026 (step 3).
  - Local copy: `data/raw/qcmr-q3-2026-figure-3-6.csv`.
  - Last checked: 2026-12-20. Matches the official download in all 45 values.
- **CER-NEWS-1-MAY**: [Changes to rebate for solar batteries from 1 May](https://cer.gov.au/news-and-media/news/2026/february/changes-to-rebate-solar-batteries-1-may)
  - Publisher: Clean Energy Regulator. Used for: Rebate rules from 1 May 2026 (paper reference CER 2026b).
  - Last checked: 2026-12-20. Published 17 February 2026. Confirms the 1 May 2026 start and the tiers (100% to 14 kWh, 60% to 28 kWh, 15% to 50 kWh). It does not state the certificate factor values, which are not yet re-checked.
- **CER-POSTCODE-PAGE**: [Small-scale installation postcode data (landing page)](https://cer.gov.au/markets/reports-and-data/small-scale-installation-postcode-data)
  - Publisher: Clean Energy Regulator. Used for: Parent page of the postcode files (paper reference CER 2026c).
  - Last checked: 2026-12-20. Page states data current at 31 October 2026 (page updated 30 November 2026). No reuse licence is stated on the page; it links to a Copyright notice.
- **CER-POSTCODE-CAPACITY-CSV**: [SGU-Battery capacity by postcode, 2011 to present and totals (usable kWh by month)](https://cer.gov.au/document/sgu-battery-capacity-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: Western Australian postcode concentration (step 2).
  - Local copy: `data/raw/cer_wa_postcode_battery_capacity_kWh.csv`.
  - Last checked: 2026-12-20. Our local copy holds the 310 Western Australian postcodes only, total 1,424.5 MWh, and matches the official download. The national file (all 2,501 postcodes) was used in step 7. The file is revised over time, so shares can change on a later download.
- **CER-POSTCODE-CAPACITY-XLSX**: [Same data as workbook (capacity, 2011 to present and totals)](https://cer.gov.au/document/sres-postcode-data-capacity-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: the later version of the postcode capacity data, as at **30 November 2026** (step 15, manuscript Table 9).
  - Local copy: `data/raw/cer_national_monthly_capacity_later_version.csv` (national and Western Australian monthly capacity, July 2025 to November 2026, built by `src/15_derive_later_postcode_capacity.py <workbook>`).
  - Last checked: workbook supplied 2026-12-27 (sheet `SGU-Battery`, 2,512 postcodes, states "Data as at 30/11/2026"; file properties give a creation date of 2026-12-19; the download date was not recorded). Its SHA-256 checksum is in the manifest. The workbook holds capacity only, so installations for this version stay at the 31 October counts. Postcodes 0800 to 0899 lose their leading zero in the workbook; step 15 restores it. Total to September 2026: 15,963 MWh, 4.4% above the report; the 31 October files give 15,827 MWh, 3.5% above.
- **CER-POSTCODE-INSTALLATIONS-CSV**: [SGU-Battery installations by postcode, 2011 to present and totals](https://cer.gov.au/document/sgu-battery-installations-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: Real monthly installation counts, national and Western Australian (steps 7 to 9). Confirmed source of the 65,733 Western Australian program installations in the exploratory input file (22,793 in July to December 2025 and 42,940 in January to October 2026).
  - Last checked: 2026-12-20. Downloaded and summed.
- **CER-POSTCODE-INSTALLATIONS-XLSX**: [Same data as workbook (installations, 2011 to present and totals)](https://cer.gov.au/document/sres-postcode-data-installations-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: Alternative format of the file above.
  - Last checked: listing seen 2026-12-17.
- **CER-HIST-VOLUNTARY-CSV**: [Historical voluntary state data: battery installations, small-scale systems, 1 September 2014 to 30 June 2025](https://cer.gov.au/document/historical-voluntary-state-data-battery-installation-small-scale-systems)
  - Publisher: Clean Energy Regulator. Used for: Voluntary battery reports 2014-2025, Western Australia and national (exploratory figure).
  - Local copy: `data/raw/cer_historical_voluntary_batteries_wa_and_national.csv`.
  - Last checked: 2026-12-20. No longer updated by the regulator. Our copy keeps the WA and Total columns only and matches the official download.
- **CER-HIST-VOLUNTARY-XLSX**: [Same data as workbook](https://cer.gov.au/document/historical-voluntary-state-data-battery-installation-small-scale-systems-0)
  - Publisher: Clean Energy Regulator. Used for: Alternative format of the file above.
  - Last checked: listing seen 2026-12-17.
- **CER-STC-CALCULATOR**: [Solar battery STC calculator](https://cer.gov.au/schemes/renewable-energy-target/small-scale-renewable-energy-scheme/small-scale-renewable-energy-systems/solar-batteries/solar-battery-stc-calculator)
  - Publisher: Clean Energy Regulator. Used for: Certificate factors and size tiers (paper reference CER 2026d).
  - Last checked: earlier, not re-checked 2026-12-17.
- **CER-NEWS-DEC-2026**: [Changes announced to Cheaper Home Batteries Program (11 December 2026, subject to regulations)](https://cer.gov.au/news-and-media/news/2026/december/changes-announced-to-cheaper-home-batteries-program)
  - Publisher: Clean Energy Regulator. Used for: Announced 2027 changes (paper reference CER 2026e).
  - Last checked: earlier, not re-checked 2026-12-17.

## Germany and battery specification

- **ESS-NEWS-2025**: [Germany's battery storage fleet surges to 19 GWh](https://www.ess-news.com/2025/01/31/germanys-battery-storage-fleet-surges-to-19-gwh/)
  - Publisher: ESS News. Used for: German home battery additions in 2023, the German annual sales comparison planned for the Supplementary Information, not yet prepared (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_annual.csv`.
  - Last checked: 2026-12-17. Article gives about 594,000 for 2023 and 580,000 for 2024 (preliminary), citing German Solar Association figures.
- **BSW-2022**: [Fact sheet: solar storage (German), 2022](https://www.solarwirtschaft.de/datawall/uploads/2022/08/bsw_faktenblatt_stromspeicher.pdf)
  - Publisher: German Solar Association (BSW-Solar). Used for: German home battery additions and average size in 2022, the German annual sales comparison planned for the Supplementary Information, not yet prepared (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_annual.csv`.
  - Last checked: 2026-12-17. Gives 214,000 new home storage systems and 9 kWh average capacity for 2022, rounded. The sheet does not say whether capacity is usable or nominal.
- **BSW-2024**: [Fact sheet: solar storage and e-mobility, 2024 edition](https://www.solarwirtschaft.de/datawall/uploads/2020/08/2025_BSW_Solar_Fact_Sheet_solar_storage_and_e_mobility_25_03_03.pdf)
  - Publisher: German Solar Association (BSW-Solar). Used for: German home battery additions and average size in 2024, the German annual sales comparison planned for the Supplementary Information, not yet prepared (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_annual.csv`.
  - Last checked: 2026-12-17. Gives 580,000 new home storage systems and 8.5 kWh average capacity for 2024 (BSW-Solar estimate); no figure for 2023. Usable or nominal capacity is not stated.
- **BSW-2025**: [Fact sheet: solar storage and e-mobility, 2025 edition](https://www.solarwirtschaft.de/datawall/uploads/2025/10/BSW-Solar_Fact_Sheet_solar_storage_and_e_mobility.pdf)
  - Publisher: German Solar Association (BSW-Solar). Used for: German home battery additions and average size in 2025, the German annual sales comparison planned for the Supplementary Information, not yet prepared (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_annual.csv`.
  - Last checked: 2026-12-17. Gives 560,000 new residential systems and 7.9 kWh average capacity for 2025, preliminary BSW-Solar estimates, rounded. Usable or nominal capacity is not stated.
- **PV-MAG-2022**: [Germany introduces tax breaks for rooftop PV](https://www.pv-magazine.com/2022/09/16/germany-introduces-tax-breaks-for-rooftop-pv/)
  - Publisher: pv magazine. Used for: Date of the German sales-tax removal on home storage, the planned Supplementary Information comparison (not yet prepared; not cited in the paper's references) and the exploratory figure.
  - Last checked: earlier, not re-checked 2026-12-17.
- **SUNGROW-SBR**: [SBR064-SBR256 battery datasheet](https://uk.sungrowpower.com/upload/file/20240827/EN_DS_SBR064_SBR096_SBR128_SBR160_SBR192_SBR224_SBR256_Datasheet.pdf)
  - Publisher: Sungrow. Used for: Battery mass per kWh range used in the Monte Carlo (paper reference Sungrow 2024).
  - Last checked: earlier, not re-checked 2026-12-17.
- **RWTH-MARKET-REVIEW**: [Battery Charts market review of home storage systems in Germany (status 2022 and 2023)](https://arxiv.org/abs/2203.06762)
  - Publisher: RWTH Aachen University, Institute for Power Electronics and Electrical Drives. Used for: German home battery additions 2017-2022 (exploratory).
  - Local copy: `exploratory/inputs_wa_vs_germany.csv`.
  - Last checked: earlier, not re-checked 2026-12-17. The 2017-2020 values were taken from the review's statement that they came via a market-research firm; the original link for those values was not recorded.
- **RWTH-BATTERY-CHARTS**: [Battery Charts web site](https://battery-charts.rwth-aachen.de/)
  - Publisher: RWTH Aachen University. Used for: Companion site of the review above.
  - Last checked: earlier, not re-checked 2026-12-17.
- **MASTR-DOCS**: [Documentation of the German market master data register (MaStR) open data](https://openenergyplatform.github.io/mastr-docs/schema/)
  - Publisher: Open Energy Platform. Used for: Not used. Register download hosts could not be reached, so annual German counts came from the sources above.
  - Last checked: earlier, not re-checked 2026-12-17. Register licence recorded earlier as DL-DE-BY-2.0; confirm before any use.

## Inputs with no recorded source

- **NO-URL-POPULATIONS**: Population of Western Australia (3.0 million) and Germany (83.5 million)
  - Publisher: none recorded. Used for: Per-person rates in the exploratory figure.
  - Local copy: `exploratory/wa_vs_germany.py`.
  - Last checked: n/a. Rounded values entered by hand with no source recorded. Replace with Australian Bureau of Statistics and Destatis figures before relying on them.
- **NO-URL-WA-SOLAR**: New rooftop solar systems per year in Western Australia (column WA_new_solar_systems)
  - Publisher: none recorded. Used for: Context column in the exploratory input file, not used in any calculation.
  - Local copy: `exploratory/inputs_wa_vs_germany.csv`.
  - Last checked: n/a. Source not recorded. Remove or source before any use.

## Added on 20 December 2026 (policy and licence sources)

See `docs/OFFICIAL_MAPPING.md` for how each is used.

- **DCCEEW-PROGRAM**: [Cheaper Home Batteries Program (policy owner page)](https://www.dcceew.gov.au/energy/programs/cheaper-home-batteries)
  - Publisher: Department of Climate Change, Energy, the Environment and Water (DCCEEW). Used for: Program scope (households, businesses, community organisations; 5-100 kWh), discount about 30%, installation-date rule, 2027 changes.
  - Last checked: 2026-12-20. Page updated 15 Dec 2026. Read in the built-in browser; automated fetches are blocked.
- **DCCEEW-STC-PAGE**: [Small-scale technology certificates (STCs) for batteries](https://www.dcceew.gov.au/energy/programs/cheaper-home-batteries/small-scale-technology-certificates)
  - Publisher: DCCEEW. Used for: Usable capacity definition, 50 kWh cap, tiers 100/60/15%, inclusive borders.
  - Last checked: 2026-12-20. Page updated 15 Dec 2026. Gives no 2025 factor.
- **DCCEEW-NEWS-2025-12**: [Six months of the Cheaper Home Batteries Program (news, 15 December 2025)](https://www.dcceew.gov.au/about/news/six-months-cheaper-home-batteries-program)
  - Publisher: DCCEEW. Used for: First public signal of the 1 May 2026 changes; stated aim (right-sized batteries, sustainability); over 160,000 installations and 3.6 GWh by mid-December 2025.
  - Last checked: 2026-12-20. Used in step 10 as an independent check on our totals.
- **CER-SOLAR-BATTERIES**: [Solar batteries (eligibility and STC calculation)](https://cer.gov.au/schemes/renewable-energy-target/small-scale-renewable-energy-scheme/small-scale-renewable-energy-systems/solar-batteries)
  - Publisher: Clean Energy Regulator. Used for: STC factor table (8.4 for Jan-Apr 2026, 6.8 from May 2026), tiers, 50 kWh cap, usable vs nominal capacity.
  - Last checked: 2026-12-20. Page updated 18 Dec 2026. The table starts in 2026, so the 2025 factor of 9.3 is not on this page; it is confirmed in the 2026 Explanatory Statement (LEG-F2026L00093-ES).
- **CER-COPYRIGHT**: [Copyright statement](https://cer.gov.au/about-us/our-policies/copyright)
  - Publisher: Clean Energy Regulator. Used for: Reuse licence for the regulator's content.
  - Last checked: 2026-12-20. CC BY 4.0 unless marked otherwise (page updated 28 Jan 2026). Does not name data files. Attribution: 'Based on Clean Energy Regulator material licensed under a Creative Commons Attribution 4.0 licence.'
- **SUNGROW-SBR** (updated): read on 2026-12-20; weights and usable energy confirm 10.90 to 13.91 kg per usable kWh. One brand, LFP only.
- **LEG-F2026L00093-ES**: [Explanatory Statement, Renewable Energy Legislation Amendment (2026 Measures No. 1) Regulations 2026](https://www.legislation.gov.au/F2026L00093/asmade/2026-02-09/es/original/pdf)
  - Publisher: Commonwealth of Australia (Federal Register of Legislation). Used for: the STC factor values 9.3 (2025), 8.4 (to 30 April 2026) and 6.8 (from 1 May 2026) (paper reference Commonwealth of Australia 2026).
  - Last checked: 2026-12-27, read through the fetch tool's summary, not in full. Page 2 states the 2025 factor of 9.3 and the 8.4 factor before 1 May 2026; Table 1 starts at 6.8 from 1 May 2026. Check against the table in subregulation 20(7) of the Renewable Energy (Electricity) Regulations 2001 as in force.
- **LEG-F2025L00765-ES**: [Explanatory Statement, Renewable Energy (Electricity) Amendment (Cheaper Home Batteries Program) Regulations 2025](https://www.legislation.gov.au/F2025L00765/asmade/2025-06-27/es/original/epub/OEBPS/document_1/document_1.html)
  - Publisher: Commonwealth of Australia (Federal Register of Legislation). Used for: worked examples with 9.3 (2025) and 8.4 (2026); the 50 kWh cap (paper reference Commonwealth of Australia 2025).
  - Last checked: 2026-12-27, read through the fetch tool's summary, not in full. The factors appear only as worked examples (10 x 9.3 = 93 certificates). The instrument is shown as no longer in force because it was folded into the principal regulations.

## Added on 30 December 2026 (outside evidence for cause, lifetime and carbon)

Figures from these sources are in `data/raw/field_anchors_published.csv` (field ageing, German averages, SunWiz sizes) or are inputs to steps 20 and 21. All were read through summaries, abstracts or search extracts, not in full; check each figure against its text before submission.

- **FIGGENER-2024**: [Multi-year field measurements of home storage systems and their use in capacity estimation (Nature Energy 9, 1438-1447)](https://doi.org/10.1038/s41560-024-01620-9)
  - Publisher: Figgener et al. (RWTH Aachen). Used for: Field capacity loss of about 2-3 percentage points a year (21 German home systems, up to 8 years); lifetime scenario in step 21 (paper reference Figgener et al. 2024).
  - Last checked: 2026-12-30. The journal page could not be opened; values come from the abstract and press reports (ESS News, 18 September 2024). DOI resolves to this paper. Time to 80% of capacity is not retirement.
- **FIGGENER-2022-MARKET**: [The development of battery storage systems in Germany: a market review (status 2023), arXiv 2203.06762](https://arxiv.org/abs/2203.06762)
  - Publisher: Figgener et al.. Used for: German average new home battery, 8.8 kWh in 2022 (step 21; paper reference Figgener et al. 2022).
  - Last checked: 2026-12-30. Read through an automatic summary of the PDF. Home storage defined as 30 kWh or less. The review has no decommissioning counts.
- **JASPER-2022**: [Life cycle assessment (LCA) of a battery home storage system based on primary data (J. Cleaner Production 366, 132899)](https://doi.org/10.1016/j.jclepro.2022.132899)
  - Publisher: Jasper et al.. Used for: Full-system footprint cross-check: 31 g CO2e per delivered kWh excluding use, 7,300 cycles over 20 years, converted to 226 kg CO2e per kWh of capacity in step 20 (paper reference Jasper et al. 2022).
  - Last checked: 2026-12-30. Read through a summary. The conversion to kg per kWh of capacity is ours and treats each cycle as the full capacity. DOI resolves to this paper.
- **DEGEN-2025**: [Comparative life cycle assessment of lithium-ion, sodium-ion, and solid-state battery cells for electric vehicles (J. Industrial Ecology 29, 113-128)](https://doi.org/10.1111/jiec.13594)
  - Publisher: Degen, Mitterfellner and Kampker. Used for: Cell-level footprint range of 58-92 kg CO2e per kWh used in step 20 (paper reference Degen et al. 2025).
  - Last checked: 2026-12-30. Read through a summary. DOI resolves to this paper (online 2024, issue 2025).
- **PVMAG-AU-2026A**: [Home battery uptake continues to climb (pv magazine Australia, 7 January 2026)](https://www.pv-magazine-australia.com/2026/01/07/home-battery-uptake-continues-to-climb/)
  - Publisher: pv magazine Australia. Used for: SunWiz average size, November and December 2025 (step 21; paper reference pv magazine Australia 2026a).
  - Last checked: 2026-12-30. Seen as a search extract; the page redirected between http and https and could not be fetched. Title taken from the address.
- **PVMAG-AU-2026B**: [Home battery install volumes ease as market shifts toward right-sized systems (pv magazine Australia, 13 July 2026)](https://www.pv-magazine-australia.com/2026/07/13/home-battery-install-volumes-ease-as-market-shifts-toward-right-sized-systems/)
  - Publisher: pv magazine Australia. Used for: SunWiz average size, April to June 2026 (step 21; paper reference pv magazine Australia 2026b).
  - Last checked: 2026-12-30. Seen as a search extract; could not be fetched. Title taken from the address. Month basis of SunWiz's figures not confirmed.
- **PVMAG-DE-2026**: [Strukturwandel im Heimspeichermarkt 2025: Marktanteile der Hersteller zeigen hohe Dynamik (pv magazine Germany, 26 June 2026)](https://www.pv-magazine.de/2026/06/26/strukturwandel-im-heimspeichermarkt-2025-marktanteile-der-hersteller-zeigen-hohe-dynamik/)
  - Publisher: pv magazine Germany. Used for: German home storage 2025: 4.57 GWh over about 550,000 systems, giving 8.31 kWh (step 21; paper reference pv magazine Germany 2026).
  - Last checked: 2026-12-30. Seen as a search extract; could not be fetched. The count of systems is given as 'about'. Title taken from the address.
- **ENERGYMATTERS-2026**: [Home Batteries Are Getting Bigger, but Is a 25 kWh System Right for You? (Energy Matters, 12-13 November 2026)](https://www.energymatters.com.au/renewable-news/home-battery-size-guide-25kwh/)
  - Publisher: Energy Matters. Used for: SunWiz average size for October 2026 (26.74 kWh), kept in the data file; not used in the manuscript.
  - Last checked: 2026-12-30. Read through the fetch tool's summary. It calls the October figure batteries 'installed' in October, which is one reason the month basis of SunWiz's series is left open.

## Added on 30 December 2026 (the 2027 test and the public cost)

Figures from these sources are in `data/raw/carbon_price_reference.csv` and `data/raw/field_throughput_published.csv`. All were read through search extracts, not in full; check each figure against its text before submission.

- **ARGUS-ACCU-2026**: [Australia's ACCU CAC deliveries near 400,000 in Dec (Argus Media, 23 January 2026)](https://www.argusmedia.com/en/news-and-insights/latest-market-news/2779533-australia-s-accu-cac-deliveries-near-400-000-in-dec)
  - Publisher: Argus Media. Used for: ACCU generic spot A$37.50 (step 24; paper reference Argus Media 2026).
  - Last checked: 2026-12-30, search extract only.
- **CER-QCMR-Q3-2026-ENVMARKETS**: [Quarterly Carbon Market Report, September quarter 2026: Australian environmental markets](https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-september-quarter-2026/australian-environmental-markets)
  - Publisher: Clean Energy Regulator. Used for: cost containment price of A$87.72 for 2026-27 (step 24; paper reference CER 2026d).
  - Last checked: 2026-12-30, search extract only.
- **AEMO-QED-Q3-2026**: [Quarterly Energy Dynamics, September quarter 2026: media release](https://www.aemo.com.au/newsroom/media-release/qed-q3-2026)
  - Publisher: AEMO. Used for: homes with a battery imported 74% less in the evening peak (step 24 plausibility check; paper reference AEMO 2026).
  - Last checked: 2026-12-30, search extract only. The report itself was not opened.
- **ESN-AEMO-Q2-2026**: [NEM battery price spreads fall 85% in a year as Australia's grid-scale BESS fleet passes 9000MW (Energy-Storage.news)](https://www.energy-storage.news/nem-battery-price-spreads-fall-85-in-a-year-as-australias-grid-scale-bess-fleet-passes-9000mw/)
  - Publisher: Energy-Storage.news. Used for: 0.7 kW less evening-peak import with a battery, June quarter 2026, samples of 10,000 homes each (step 24; paper reference Energy-Storage.news 2026). The evening peak of 1600 to 2100 comes from a RenewEconomy report on AEMO's first-quarter figures, also read as a search extract.
  - Last checked: 2026-12-30, search extract only. Average battery size in the sample is not stated.
- **Cycle count of German home storage**: 200 to 250 equivalent full cycles a year, quoted in the manuscript's methods from Fett et al. 2023 (J. Industrial Ecology 27, 182-195, https://doi.org/10.1111/jiec.13344). Not opened here. A check of Figgener et al. 2024 (FIGGENER-2024 above) found the 21 systems and the capacity loss but not this figure.

