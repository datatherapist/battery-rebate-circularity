# Which batteries are used, their specifications, life, makers and company actions

Compiled on 20 December 2026 from manufacturer datasheets and news reports. Nothing here comes from the regulator's data: **the regulator publishes no brand-level installation counts** (only the list of approved products). Every market-share figure below is from industry statisticians quoted in the press or from company press releases.

## 1. Which batteries are most used

**No single battery dominates.** The leader has changed month by month, and what almost all of them share is the same technology: stackable, high-voltage **lithium iron phosphate (LFP)** battery towers, mostly from Chinese manufacturers, with a **10-year warranty**.

| Period | Reported leader | Measure and source |
|---|---|---|
| March 2025 | Sigenergy (17.4%), then Sungrow, Alpha ESS, Tesla | "Blended capacity" (systems proposed, sold and installed), SunWiz, as reported by RenewEconomy on 21 Jan 2026 (article read in the built-in browser; no link kept here) |
| Full year 2025 | **Sigenergy, 25%** | Same article. The share reached 31.4% in May 2025. |
| February 2026 | **Fox ESS** (more than 12,000 systems in the month, highest installed kWh) | SunWiz data, as reported by RenewEconomy on 27 Mar 2026, "Home battery boom delivers new market leader – this time from the budget end" |
| Q2 2026 | **GoodWe (23%) jointly with Sigenergy** | **Company claim** citing SunWiz, in a GoodWe press release (seen only as a search summary; page not opened). Not independently confirmed. |

Tesla and BYD were reported as losing share; Sungrow and Alpha ESS were in the top four in early 2025. So the answer for the program as a whole is "a group of five to six brands: **Sigenergy, Fox ESS, GoodWe, Sungrow, Tesla, with BYD and Alpha ESS behind**". To rank them properly you would need SunWiz's data (paid) or a request to the regulator for approvals by brand.

## 2. Specifications

All figures are per **usable kWh**, which is what the rebate counts. Datasheets were read on 20 December 2026. Raw data and sources: `data/raw/battery_product_specs.csv`; computed in `src/11_battery_specs_and_mass.py`.

| Brand and product | Chemistry | Usable energy of a stack | Weight of a stack | Weight per usable kWh | Warranty stated | Status |
|---|---|---|---|---|---|---|
| **Fox ESS EQ4800** (L2 to L9) | LFP | 9.3 to 41.9 kWh | 83.5 to 356.5 kg | **8.5 to 9.0 kg/kWh** | 10 years (refers to its terms and conditions) | Datasheet read |
| **Sungrow SBR** (SBR064 to 256) | LFP | 6.4 to 25.6 kWh | 89 to 279 kg | **10.9 to 13.9 kg/kWh** (13.9 is the stack with an empty module) | Not on the datasheet | Datasheet read |
| **GoodWe Lynx Home F** (6.6 to 16.4 kWh) | LFP | 6.55 to 16.38 kWh | 115 to 244 kg | **14.9 to 17.6 kg/kWh** (includes base and control unit) | 10 years performance and 10 years product | Datasheet read |
| **Sigenergy Sigen Battery 5.0 / 8.0** (stack up to 48 kWh) | LFP | 5.2 / 7.8 kWh per module | 55 / 70 kg per module | **9.0 to 10.6 kg/kWh** | 10 years (Australia and NZ) | Weights from a **retailer listing**, not verified |
| **Tesla Powerwall 3** | Not read | 13.5 kWh (14 kWh total) | 130 kg per a search summary, not seen on the pages read | about 9.6 kg/kWh, **but includes an 11 kW inverter** | 10 years | Weight not verified |

**What this means for the paper.** Our mass assumption (10.9 to 13.9 kg/kWh) is the Sungrow range. The brands actually leading the market run from about 8.5 to 17.6 kg/kWh. Rerunning the model (`results/mass_sensitivity.csv`, medians):

| Mass assumption | Fleet mass (kt) | Extra mass (kt) | Peak annual waste (kt/yr) |
|---|---|---|---|
| Manuscript: 10.9–13.9 (Sungrow only) | 190 (168–211) | 29 | 23 |
| Full range seen, 8.5–17.6 | 200 (133–265) | 31 | 24 |
| Equal mix of four brands (placeholder) | 167 (131–264) | 26 | 21 |
| Lightest only (Fox ESS) | 133 | 21 | 16 |
| Heaviest only (GoodWe) | 248 | 39 | 30 |

The manuscript's central value stays reasonable, but **its interval is too narrow**. The plausible fleet mass is about 130 to 265 kt, which makes the real uncertainty about twice what Table 1 shows. The weight also includes the cabinet, electronics and, for the Tesla, an inverter, so "kg per kWh of battery" is not the same thing as "kg of cells".

## 3. Expected battery life

**What is guaranteed (warranty), not what is expected:**

| Brand | Warranty | Retention at the end | Limits |
|---|---|---|---|
| Tesla Powerwall (Australia/NZ warranty, Powerwall 2 AC document, Rev 1.10) | 10 years | **70% of 13.5 kWh** at 10 years | Unlimited cycles for solar self-consumption, time-shifting and backup; **37.8 MWh** throughput cap for other uses. The Powerwall 3 datasheet also says 10 years; its retention terms are from search summaries of other regions' documents. |
| GoodWe Lynx Home F | 10 years performance and 10 years product | Not stated | – |
| Fox ESS EQ4800 | 10 years | Not stated on the datasheet | Terms and conditions apply; UK terms are shorter (5 years, extendable) |
| Sigenergy | 10 years (Australia and NZ) | 70% (from a New Zealand distributor's copy) | Throughput minimum of about **15.8 MWh** (5.0 module) and **23.8 MWh** (8.0 module). These are from search summaries and need checking against Sigenergy's current warranty. |

**Reading it.** A 10-year warranty with 70% retention is a floor, not a lifetime. LFP cells are marketed at up to 10,000 cycles (Sigenergy's claim). Using Sigenergy's figures as an example: 15.84 MWh ÷ 5.2 kWh is about 3,050 full cycles, which is about 8 years at one cycle a day or 12 years at 0.7 cycles a day. So **warranty throughput limits can bind before the calendar limit for heavy users.**

**Is our 10 to 15 years reasonable?**
- The lower bound of 10 years matches the warranty period.
- The upper bound of 15 is plausible for LFP but **no real-world Australian data exists yet**: nearly all these batteries were installed from July 2025.
- **Missing from our model:** early failures and recalls (Sigenergy recalled some single-phase inverter components in November 2025, which was an inverter fault, not a cell fault), and replacement before failure when people upgrade.
- **Suggested change:** keep 10–15 as the base case, and add an early-failure tail (some batteries retire at 5–8 years) and a long-life case (up to 20 years) as sensitivities.

## 4. Manufacturers

Four of the five brands are Chinese companies (Sigenergy, Fox ESS, GoodWe, Sungrow); Tesla is American. The Fox ESS EQ4800 and GoodWe ESA datasheets state "Country of manufacture: China"; I did not see this stated for the others. The datasheets we read **do not name the cell makers**, so we can't say who supplies the cells. Notes from the sources:
- **Sigenergy:** founded in China in 2022; filed for a Hong Kong IPO in September 2025.
- **Fox ESS:** China-based; says it is building a 30-person service team across two offices in Melbourne and Sydney.
- **GoodWe, Sungrow, Tesla:** established brands. Tesla's cell supplier is not stated in the pages we read.

## 5. Company actions: recycling, take-back and "auction"

I read "auction" as **action** (what each company does at end of life). If you meant auctions literally: **none found**. The certificates that fund the rebate are bought by the government at a **fixed $40 per certificate** through the STC Clearing House (DCCEEW), not auctioned. Grid-scale battery auctions (government tenders) are a different program.

**Recycling and take-back:**
- **No brand-specific take-back or recycling program was found** for Sigenergy, Fox ESS, GoodWe, Sungrow or Tesla in Australia. Check each brand's Australian website or ask them.
- **NSW mandatory scheme (from 1 October 2026):** covers portable batteries of 5 kg or less. One summary says **home energy storage is not captured**. Source: [NSW EPA](https://www.epa.nsw.gov.au/Your-environment/Recycling-and-reuse/warr-strategy/product-stewardship-schemes/batteries).
- **B-cycle (voluntary national scheme):** run by the Battery Stewardship Council since 2022, funded by a levy on participating manufacturers. The ACCC reauthorised it for five more years. Reports describe its scope as running up to energy storage systems and electric vehicles, but **whether any home battery brand participates is not confirmed**.
- **Federal level:** ministers agreed on the need for reform; no federal home-battery stewardship scheme was found.

**Meaning for the paper:** the waste we estimate (about 190 kt of batteries, peaking around 2038) currently has **no confirmed mandatory collection pathway**. That is a policy finding worth stating, with the caveat that it rests on search summaries.

## 6. Does the paper conclude anything about decarbonisation or ASRS?

**Short answer: no roadmap, and no ASRS alignment. It has one narrow carbon finding.**

What the paper does conclude (Table 1, `results/paper_monte_carlo_results.csv`):
- The program's batteries carry about **0.95 Mt CO2e** of embodied carbon (range 0.82 to 1.10), counting **cells only** (62 kg CO2e/kWh, Peiseler et al. 2024).
- The oversized batteries bought under the pre-May rules add about **0.15 Mt CO2e** (0.11 to 0.19), roughly 16% of that total.
- The rule change cut this by moving buyers to smaller batteries. That is the **policy's own stated aim**.

What it does **not** have, which a decarbonisation roadmap needs:
- **No operational emissions.** Nothing on how much grid electricity the batteries displace, by state, by year.
- **No net result.** Embodied carbon is not set against avoided emissions, so we can't say the program's net effect or the carbon payback time.
- **No pathway or targets.** No scenarios to 2030, 2035 or 2050, and no link to any national or company target.
- **A partial boundary.** Cells only. Packs, inverters, transport and end-of-life are left out.

**ASRS (the Australian Sustainability Reporting Standards, mainly AASB S2 on climate disclosures):**
- ASRS applies to **reporting entities (large companies)**, phased by size: Group 1 from financial years starting on or after 1 January 2025, Group 2 from 1 July 2026 and Group 3 from 1 July 2027, with a one-year relief for Scope 3 ([KPMG](https://kpmg.com/au/en/insights/financial-reporting/sustainability-climate-change/australian-sustainability-reporting-standards-legislation-finalised.html), [Anthesis](https://www.anthesisgroup.com/au/regulations/asrs-aasb-s2/), via search summaries). It does not apply to households or to a government program, and our paper is not an ASRS disclosure.
- **Where our numbers could feed an ASRS disclosure** (by the standard GHG Protocol categories, not read from the ASRS text): a battery importer or retailer reporting purchased goods (embodied carbon per kWh) and end-of-life treatment of sold products (our timing and mass of retirements). That would need brand-specific cell carbon, not our market-wide factor.
- **Not covered at all:** transition plans, climate-related risks (such as new stewardship laws), targets and governance. These are company-level requirements.

**What it would take to turn the paper into a decarbonisation result:**
1. Add operational avoided emissions using state grid emission factors and a solar-shifting profile, then compute net carbon and payback time per battery size.
2. Replace the cell-only factor with a full-system life-cycle assessment (the author's ISO 14067 skills fit here).
3. Add scenarios to 2035 and 2050, including right-sizing, reuse and recycling rates.
4. Only then state anything about targets or ASRS-style disclosure.

That would be a second paper or a substantial new section.
