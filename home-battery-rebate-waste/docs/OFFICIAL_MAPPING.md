# Mapping our assumptions to official sources

Checked on 20 December 2026 against government and company pages. Each row says what the source states, where, and whether it supports what we do.

**Result codes**
- **Confirmed:** the source states the same thing.
- **Confirmed, with a note:** it matches, but something about it needs saying in the paper.
- **Not found:** we could not locate it in any official source we could read.
- **Different:** the source differs from what we assumed. We have corrected our text.

The numeric comparisons are in `results/official_benchmarks.csv` (step 10). All 14 agree.

**Sources**
- **DCCEEW:** Department of Climate Change, Energy, the Environment and Water, the policy owner.
  - Program: <https://www.dcceew.gov.au/energy/programs/cheaper-home-batteries>
  - STC page: <https://www.dcceew.gov.au/energy/programs/cheaper-home-batteries/small-scale-technology-certificates>
  - News, 15 Dec 2025: <https://www.dcceew.gov.au/about/news/six-months-cheaper-home-batteries-program>
- **CER:** Clean Energy Regulator, the administrator.
  - Solar batteries: <https://cer.gov.au/schemes/renewable-energy-target/small-scale-renewable-energy-scheme/small-scale-renewable-energy-systems/solar-batteries>
  - STC calculator: <https://cer.gov.au/schemes/renewable-energy-target/small-scale-renewable-energy-scheme/small-scale-renewable-energy-systems/solar-batteries/solar-battery-stc-calculator>
  - Report, Sept quarter 2026: <https://cer.gov.au/markets/reports-and-data/quarterly-carbon-market-reports/quarterly-carbon-market-report-september-quarter-2026/consumer-energy-resources>
  - Postcode data: <https://cer.gov.au/markets/reports-and-data/small-scale-installation-postcode-data>
  - Copyright: <https://cer.gov.au/about-us/our-policies/copyright>
  - Rebate-change notice, 17 Feb 2026: <https://cer.gov.au/news-and-media/news/2026/february/changes-to-rebate-solar-batteries-1-may>
  - Changes announced, 11 Dec 2026: <https://cer.gov.au/news-and-media/news/2026/december/changes-announced-to-cheaper-home-batteries-program>
- **Sungrow:** SBR064–SBR256 datasheet, version 4, 2024. <https://uk.sungrowpower.com/upload/file/20240827/EN_DS_SBR064_SBR096_SBR128_SBR160_SBR192_SBR224_SBR256_Datasheet.pdf>

---

## 1. Policy rules

| # | What we assume | What the official source says | Source | Result |
|---|---|---|---|---|
| 1 | The program started on **1 July 2025** and covers batteries across Australia. | Started 1 July 2025 (the report counts "since commencement of the Cheaper Home Batteries Program on 1 July 2025"). | CER report, Figures 3.1–3.6 | Confirmed |
| 2 | **Who is covered:** we call the batteries "home batteries". | "Households, businesses and community organisations", for 5 kWh to 100 kWh batteries. Commercial properties were **1.4% to 3.2%** of approved installations in the months the report cites (Figure 3.3). | DCCEEW program page; CER report | **Different.** Our data covers small commercial batteries too. Say "small-scale batteries (households and small businesses)" in the paper. |
| 3 | The discount is worked out on **usable capacity**. | "Based on the battery's usable capacity". Usable capacity is "the amount of energy that can be discharged". | DCCEEW STC page; CER solar batteries page | Confirmed |
| 4 | **Only the first 50 kWh** earns certificates. Batteries of 50–100 kWh are eligible but capped. | "STCs will only be provided for the first 50 kWh". Eligible systems are 5–100 kWh nominal. | DCCEEW STC page; CER | Confirmed. This is why we keep a 50–100 kWh band. |
| 5 | **Tiers from 1 May 2026:** 100% up to 14 kWh, 60% from 14 to 28 kWh, 15% from 28 to 50 kWh, borders inclusive. | Exactly these tiers, "inclusive". The report puts a 14 kWh battery in the 0–14 band. | DCCEEW STC page; CER notice 17 Feb 2026; CER report note to Figure 3.2 | Confirmed |
| 6 | **STC factor 8.4** for January to April 2026. | 8.4 (2026, January–April). | CER solar batteries page | Confirmed |
| 7 | **STC factor 6.8** from 1 May 2026. | 6.8 (2026, May–December). | CER solar batteries page; DCCEEW program page (July–December 2026) | Confirmed |
| 8 | **STC factor 9.3** for July–December 2025. | **Explanatory Statement to the 2026 regulations (F2026L00093), page 2: "2025: 9.3" STCs per kWh of usable capacity.** Not on the CER's current table, which starts in 2026. | https://www.legislation.gov.au/F2026L00093/asmade/2026-02-09/es/original/pdf | **Verified in a secondary legal source, 27 Dec 2026** (read through a summary). Check subregulation 20(7) of the 2001 Regulations. Affects only Figure 1a and two manuscript numbers (the flat January cut of −9.7% and the "proportional" May effect of 6.6 kWh). |
| 9 | The January 2026 factor cut took effect on **1 January 2026**. | The regulator refers to "the January 2026 reduction in the STC factor"; the 2026 table starts in January; the next cut is "1 January 2027". | CER report | Confirmed (the size of the cut is point 8) |
| 10 | **The policy clock is the installation date.** We use installation month as the timing of a decision. | "The discount… is determined by the STC Factor on the date the battery is installed" (the STC page adds "installed and certified"). | DCCEEW program page; STC page | Confirmed, with a note: the rule is tied to installation, so pre-deadline purchasing shows up in installation months. |
| 11 | **The first public signal was 17 February 2026.** | The department announced on **15 December 2025** that "from 1 May 2026 we will make adjustments". The regulator published the tiers on 17 February 2026. | DCCEEW news; CER notice | **Different.** There were two dates, and we now analyse both (see 6 below). |
| 12 | **The aim of the change:** we assumed it was to align support with falling costs. | Two aims: "the discount is encouraging households to get the right-sized battery for their needs" and "the program remains sustainable". The discount stays "around 30%" as prices fall. | DCCEEW news 15 Dec 2025; CER notice 17 Feb 2026 | Confirmed, and stronger than we had. A smaller average size is the policy's **stated aim**. |
| 13 | **Planned 2027 changes** (the "25 kWh" prediction). | From 1 March 2027 the 14–28 kWh factor falls to 30%. From 1 April 2027 the 14–25 kWh factor is 30% and capacity above 25 kWh gets 0%. Program ends 31 December 2029. "Subject to regulations being made." | DCCEEW program page (15 Dec 2026); CER notice 11 Dec 2026 | Confirmed |
| 14 | The legislation itself (Renewable Energy (Electricity) Regulations 2001). | The pages state the rules and say eligibility is "subject to requirements in" the Regulations. We could not open the legislation text. | CER and DCCEEW pages | **Not found.** Cite the Regulations, but read the amending instruments yourself on legislation.gov.au before submitting. |

## 2. Data definitions

| # | What we assume | What the official source says | Source | Result |
|---|---|---|---|---|
| 15 | **Figure 3.1** is cumulative capacity of **approved** installations by state and **installation date**. | Same wording: "cumulative installed capacity of approved small-scale battery installations by state and territory and installation date". | CER report | Confirmed |
| 16 | **Units:** MWh; average size is **usable** kWh. | The report text gives totals in GWh and says "average usable battery capacity reached 36 kWh in April 2026" and 22 kWh in May. | CER report | Confirmed |
| 17 | **Recent months are incomplete and keep rising.** | "A 12-month creation period… applies. Data is subject to change." The postcode page: "figures for the current and previous year will continue to rise". | CER report; postcode page | Confirmed. This is what produced the September +102% revision. **Expect revisions until about September 2027.** |
| 18 | **Size bands** in Figure 3.2. | "Proportion of approved installations by post-1 May STC factor bands"; borders go in the lower band. | CER report | Confirmed |
| 19 | **Retrofit** (Figure 3.6). | A battery installed **more than 90 days after** the solar system. The latest month may show too many retrofits until concurrent applications are approved. | CER report | Confirmed, with a note: say "retrofit means more than 90 days after solar" in the paper. |
| 20 | **The postcode files count installations, not households.** | "Cumulative record of all systems for which STCs have been validly created. It includes new, upgraded and replacement systems and does not remove superseded systems." Pending and failed applications are excluded. | Postcode page | Confirmed, with a note: counts include upgrades and add-ons, so "installations" is not "unique households". The waste model treats each as a battery. |
| 21 | **Our numbers match the regulator's own totals.** | 15.3 GWh total; 10.3 GWh and about 340,000 installations in 2026; 75% above 28 kWh in April and 28% from May to September; about 45% and 59% installed with solar; 582,649 batteries in total (207,606 in 2025 and 375,043 in 2026). The department said "over 160,000 installations" and "over 3.6 GWh" by mid-December 2025. | CER report; postcode page; DCCEEW news | Confirmed. All 14 agree (`results/official_benchmarks.csv`). |
| 22 | **Western Australia** = 310 postcodes. | The postcode files list capacity and installations by installed postcode. All 310 are in the files. | Postcode files | Confirmed |

## 3. Company and technical data

| # | What we assume | What the source says | Source | Result |
|---|---|---|---|---|
| 23 | **Battery mass 10.9–13.9 kg per usable kWh.** | Sungrow SBR stacks: 89 kg for 6.4 kWh up to 279 kg for 25.6 kWh. That is **10.90 to 13.91 kg per kWh**. | Sungrow datasheet, "Energy (useable)" at 100% depth of discharge | Confirmed, with notes. (a) The top value (13.9) is the 6.4 kWh stack, which includes an empty module; fully built stacks run 10.9 to 11.9. (b) It is **one brand and LFP only**. |
| 24 | The batteries are **LFP**. | The Sungrow SBR is a lithium iron phosphate (LiFePO4) prismatic cell. Fox ESS EQ4800 and GoodWe Lynx Home F datasheets also state LFP; Sigenergy is LFP per search summaries of its datasheet. The Tesla Powerwall 3 chemistry was not on the pages read. Chemistry for the whole market is not published by the regulator. | Manufacturer datasheets | Confirmed for Sungrow, Fox ESS and GoodWe. **Market chemistry mix is not found.** |
| 25 | **Embodied carbon 62 kg CO2e per kWh** (cells). | Peiseler et al. 2024 (checked earlier in this project through PubMed). Not re-read on 20 December. | PubMed record | Carried over; not rechecked today |
| 26 | **Battery life 10–15 years.** | No official source for real-world life. Warranties are 10 years (Tesla Australia/NZ warranty: 70% of 13.5 kWh at 10 years; GoodWe 10 years performance and product; Fox ESS 10 years; Sigenergy 10 years). The Sungrow datasheet states no warranty. | Tesla warranty PDF; GoodWe and Fox ESS datasheets | **Lower bound (10 years) matches the warranty. Upper bound (15) not found.** See `docs/BATTERY_MARKET_AND_SPECS.md`. |
| 28 | **State grid emission factors** (Scope 2, kg CO2e/kWh). | NGA Factors 2026 Table 1: NSW/ACT 0.60, VIC 0.74, QLD 0.65, SA 0.21, WA SWIS 0.45, TAS 0.21, NT 0.55, national 0.59 (2025 edition: 0.64, 0.78, 0.67, 0.22, 0.50, 0.20, 0.56, 0.62). | DCCEEW NGA Factors 2026 workbook, Table 1 (checked 27 Dec 2026). The DCCEEW page was blocked to automated reading on 20 Dec, so the values were first read from the third-party transcription greencalculus.com. | Confirmed. All eight 2026 values and the eight 2025-edition values match Table 1 of the workbook (`data/raw/grid_emission_factors_nga.csv`). |
| 29 | **Battery cycling in use** (0.4–0.8 a day). | AEMC models about 1 cycle a day with 4% yearly degradation (modelling, not measurement). Victorian C4NET smart-meter study: self-consumption 29% (solar only) to 57% (with battery). No measured throughput by size found. | AEMC residential battery appendix; Solar Victoria C4NET summary (search summaries) | **Not found.** Assumed. |

## 4. Licence for the data

| # | Question | Answer | Source | Result |
|---|---|---|---|---|
| 27 | May we publish the regulator's data in our repository? | CC BY 4.0 for "most of the content on our website… unless it's marked otherwise". Required attribution when changed: "Based on Clean Energy Regulator material licensed under a Creative Commons Attribution 4.0 licence." Exceptions: logos, the Coat of Arms and marked third-party material. | CER copyright page (updated 28 January 2026) | **Probably yes, with attribution.** The statement doesn't name data files, and the data pages carry no separate terms, so this is an inference. Ask the CER to confirm in one email if you want certainty. |

---

## What this changes

1. **Scope wording:** "home batteries" becomes "small-scale batteries (households and small businesses)". The commercial share is small (1.4–3.2%), but the regulator says commercial buyers reacted more strongly.
2. **Two announcement dates.** The department announced the adjustments on 15 December 2025 and the regulator published the tiers on 17 February 2026. Step 9 now uses both. The conclusion holds: sizes did not rise above the earlier trend, and the May drop is −17.8 to −18.7 kWh.
3. **The policy's own aim is a smaller average size.** The government says the change is meant to encourage "right-sized" batteries, so our main finding is the intended outcome. The paper should state that, and then ask what it did to future waste.
4. **Data revisions will go on until about September 2027.** Any submission should say which snapshot it uses.
5. **Data licence:** CC BY 4.0 is likely, so the regulator's data can be shared with the attribution line (now in the README).
6. **Still to find:** the regulation's own factor table (the 2025 factor of 9.3 is confirmed in the 2026 Explanatory Statement), the market chemistry mix and an official battery-life source.
