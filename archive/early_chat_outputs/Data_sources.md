# Data sources

Every external file or page that the analysis or the paper rests on. The same list is in `data_sources.csv`.

The regulator's files were read through a web reader on 17 December 2026 and saved as CSV; they were not downloaded as original files. The copies under `data/raw/` are those transcriptions. Before submission, download the originals and run `python src/00_compare_with_download.py <folder>` to compare them with these copies.

## Clean Energy Regulator (Australia)

- **CER-QCMR-Q3-2026**: [Quarterly Carbon Market Report, September quarter 2026: consumer energy resources (report page)](https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-september-quarter-2026/consumer-energy-resources)
  - Publisher: Clean Energy Regulator. Used for: Parent page of Figures 3.1, 3.2 and 3.6 (paper reference CER 2026a).
  - Last checked: earlier, not re-checked 2026-12-17.
- **CER-FIG-3-1**: [Figure 3.1 data: cumulative battery capacity by state, monthly, July 2025 to September 2026](https://cer.gov.au/document/qcmr-q3-2026-figure-3-1)
  - Publisher: Clean Energy Regulator. Used for: Monthly national and Western Australian capacity (step 1, step 2).
  - Local copy: `data/raw/qcmr-q3-2026-figure-3-1.csv`.
  - Last checked: 2026-12-17. Read through a web reader and saved as CSV. The file states no unit; megawatt-hours is inferred because the state columns sum to 15,288 against the published 15.3 GWh.
- **CER-FIG-3-2**: [Figure 3.2 data: share of installations by size band and average size, monthly](https://cer.gov.au/document/qcmr-q3-2026-figure-3-2)
  - Publisher: Clean Energy Regulator. Used for: Average battery size and size-band shares (step 1, step 3).
  - Local copy: `data/raw/cer_size_bands_transcribed.csv`.
  - Last checked: not re-read on 2026-12-17 (two failed reads). Transcribed by hand from an earlier read, with our own column names. Compare with a fresh download before submission (src/00_compare_with_download.py).
- **CER-FIG-3-6**: [Figure 3.6 data: retrofit and concurrent-installation shares, monthly](https://cer.gov.au/document/qcmr-q3-2026-figure-3-6)
  - Publisher: Clean Energy Regulator. Used for: Retrofit share in April and May 2026 (step 3).
  - Local copy: `data/raw/qcmr-q3-2026-figure-3-6.csv`.
  - Last checked: 2026-12-17.
- **CER-NEWS-1-MAY**: [Changes to rebate for solar batteries from 1 May](https://cer.gov.au/news-and-media/news/2026/february/changes-to-rebate-solar-batteries-1-may)
  - Publisher: Clean Energy Regulator. Used for: Rebate rules from 1 May 2026 (paper reference CER 2026b).
  - Last checked: earlier, not re-checked 2026-12-17.
- **CER-POSTCODE-PAGE**: [Small-scale installation postcode data (landing page)](https://cer.gov.au/markets/reports-and-data/small-scale-installation-postcode-data)
  - Publisher: Clean Energy Regulator. Used for: Parent page of the postcode files (paper reference CER 2026c).
  - Last checked: 2026-12-17. Page states data current at 31 October 2026 (page updated 30 November 2026). No reuse licence is stated on the page; it links to a Copyright notice.
- **CER-POSTCODE-CAPACITY-CSV**: [SGU-Battery capacity by postcode, 2011 to present and totals (usable kWh by month)](https://cer.gov.au/document/sgu-battery-capacity-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: Western Australian postcode concentration (step 2).
  - Local copy: `data/raw/cer_wa_postcode_battery_capacity_kWh.csv`.
  - Last checked: listing seen 2026-12-17. Our local copy holds the 310 Western Australian postcodes only, total 1,424.5 MWh, from a version current to 31 October 2026. The file is revised over time, so shares can change on a later download.
- **CER-POSTCODE-CAPACITY-XLSX**: [Same data as workbook (capacity, 2011 to present and totals)](https://cer.gov.au/document/sres-postcode-data-capacity-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: Alternative format of the file above.
  - Last checked: listing seen 2026-12-17.
- **CER-POSTCODE-INSTALLATIONS-CSV**: [SGU-Battery installations by postcode, 2011 to present and totals](https://cer.gov.au/document/sgu-battery-installations-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: Not used in the analysis. Likely source of the 65,733 Western Australian program installations in the exploratory input file (unverified).
  - Last checked: listing seen 2026-12-17.
- **CER-POSTCODE-INSTALLATIONS-XLSX**: [Same data as workbook (installations, 2011 to present and totals)](https://cer.gov.au/document/sres-postcode-data-installations-2011-to-present-and-totals)
  - Publisher: Clean Energy Regulator. Used for: Alternative format of the file above.
  - Last checked: listing seen 2026-12-17.
- **CER-HIST-VOLUNTARY-CSV**: [Historical voluntary state data: battery installations, small-scale systems, 1 September 2014 to 30 June 2025](https://cer.gov.au/document/historical-voluntary-state-data-battery-installation-small-scale-systems)
  - Publisher: Clean Energy Regulator. Used for: Voluntary battery reports 2014-2025, Western Australia and national (exploratory figure).
  - Local copy: `data/raw/cer_historical_voluntary_batteries_wa_and_national.csv`.
  - Last checked: 2026-12-17. No longer updated by the regulator. Our copy keeps the WA and Total columns only.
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
  - Publisher: ESS News. Used for: German home battery additions in 2023, manuscript Table 2 (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_manuscript_table2.csv`.
  - Last checked: 2026-12-17. Article gives about 594,000 for 2023 and 580,000 for 2024 (preliminary), citing German Solar Association figures.
- **BSW-2022**: [Fact sheet: solar storage (German), 2022](https://www.solarwirtschaft.de/datawall/uploads/2022/08/bsw_faktenblatt_stromspeicher.pdf)
  - Publisher: German Solar Association (BSW-Solar). Used for: German home battery additions and average size in 2022, manuscript Table 2 (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_manuscript_table2.csv`.
  - Last checked: 2026-12-17. Gives 214,000 new home storage systems and 9 kWh average capacity for 2022, rounded. The sheet does not say whether capacity is usable or nominal.
- **BSW-2024**: [Fact sheet: solar storage and e-mobility, 2024 edition](https://www.solarwirtschaft.de/datawall/uploads/2020/08/2025_BSW_Solar_Fact_Sheet_solar_storage_and_e_mobility_25_03_03.pdf)
  - Publisher: German Solar Association (BSW-Solar). Used for: German home battery additions and average size in 2024, manuscript Table 2 (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_manuscript_table2.csv`.
  - Last checked: 2026-12-17. Gives 580,000 new home storage systems and 8.5 kWh average capacity for 2024 (BSW-Solar estimate); no figure for 2023. Usable or nominal capacity is not stated.
- **BSW-2025**: [Fact sheet: solar storage and e-mobility, 2025 edition](https://www.solarwirtschaft.de/datawall/uploads/2025/10/BSW-Solar_Fact_Sheet_solar_storage_and_e_mobility.pdf)
  - Publisher: German Solar Association (BSW-Solar). Used for: German home battery additions and average size in 2025, manuscript Table 2 (also exploratory).
  - Local copy: `data/raw/germany_home_batteries_manuscript_table2.csv`.
  - Last checked: 2026-12-17. Gives 560,000 new residential systems and 7.9 kWh average capacity for 2025, preliminary BSW-Solar estimates, rounded. Usable or nominal capacity is not stated.
- **PV-MAG-2022**: [Germany introduces tax breaks for rooftop PV](https://www.pv-magazine.com/2022/09/16/germany-introduces-tax-breaks-for-rooftop-pv/)
  - Publisher: pv magazine. Used for: Date of the German sales-tax removal on home storage, manuscript Results text and exploratory figure.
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
