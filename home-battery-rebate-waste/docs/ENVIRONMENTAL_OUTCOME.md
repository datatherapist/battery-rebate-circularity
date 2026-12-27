# Environmental outcome of the study

Run on 20 December 2026. Code: `src/12_net_carbon_outcome.py`. Figure: `figures/paper_fig3_net_carbon.png`. Results: `results/net_carbon_*.csv`.

## 1. Which outcome we chose, and why

| Option | What our official data can support | Verdict |
|---|---|---|
| **Decarbonisation (net climate result)** | Monthly installed capacity by state and size band, official grid emission factors (NGA 2026), a cell-level manufacturing footprint | **Chosen.** It uses the paper's own link (rebate tiers → size → extra capacity) and turns the 0.15 Mt manufacturing figure into a net result. |
| Full life cycle assessment | Needs pack, inverter, transport and end-of-life inventories that we do not have | Not yet. We include a "+30%/+60% for pack and enclosure" sensitivity as a stand-in. |
| Circularity | We have the timing and mass of retirements, but no data on reuse, recycling rates or recovered value | Kept as a supporting result: the manufacturing carbon that reaches end of life in the peak year (0.12 Mt CO2e). |

The chosen question: **does the capacity the rebate bought repay its manufacturing carbon, and does the extra capacity bought under the old rules?**

## 2. Result (medians; 95% ranges in brackets)

| | Manufacturing (cells) | Avoided over life, household view | Avoided over life, system view |
|---|---|---|---|
| **All 15.3 GWh** | 0.95 Mt (0.82–1.10) | 8.8 Mt (4.8–14.7) | 2.4 Mt (−0.7 to 7.4) |
| **Extra 2.4 GWh** | 0.15 Mt (0.11–0.19) | 0.45 Mt (0.07–1.11) | 0.10 Mt (−0.04 to 0.52) |

- **The program as a whole very likely repays its manufacturing carbon.** Net benefit in 100% of draws (household view) and 73% (system view). Typical payback: 1.3 years (household view) or 4.2 years (system view; 12% of draws never repay).
- **The extra capacity is the weak part.** It returns 3.1 times its manufacturing carbon in the household view but only **0.65 times in the system view** (net −0.05 Mt; net benefit in 37% of draws). Capacity above what a home can cycle adds manufacturing carbon but little avoided carbon.
- **Where the grid is clean, batteries repay slowly.** In South Australia and Tasmania (factor 0.21 kg/kWh) the system-view return is 0.9, below break-even; in Victoria (0.74) it is 3.2. Household-view payback: 1.1 years in Victoria, 3.7 years in South Australia and Tasmania.
- **Break-even is easy to reach for batteries that are used.** With cells-only footprint, 12.5 years of life and a grid that cleans 5% a year, a battery needs about 9–15 full cycles a year (household view) or 26–43 (system view) in the mainland states, and 32 / 92 in SA and TAS. That is far below daily cycling, so the issue is **unused capacity, not the cycling rate**.
- **Circularity link.** The batteries that retire in the peak year (about 2038) carry about 0.12 Mt CO2e (0.07–0.18) of manufacturing carbon that reuse or recycling could still recover value from.

### The two views, in plain words
- **Household view:** each kWh the battery discharges avoids one kWh bought from the grid, at the state's official Scope 2 factor. This is how a household or company inventory counts it, and it is an upper bound.
- **System view:** also subtracts what the stored solar would have displaced if it had been exported (midday grid, taken as 30–100% of the evening factor, with 88–95% round-trip efficiency). This is closer to the effect on the grid, and it can be negative.

## 3. Sensitivity (medians; `results/net_carbon_sensitivity.csv`)

| Scenario | Fleet return, system | Extra capacity return, household | Extra capacity return, system |
|---|---|---|---|
| Base case | 2.5 | 3.1 | 0.65 |
| All capacity cycled fully (no saturation) | 5.2 | 19.0 | 5.2 |
| Strong saturation (S* = 8 kWh, φ = 0) | 1.5 | 0.17 | 0.04 |
| Cycling 1.0 per day (AEMC modelling value) | 4.4 | 5.3 | 1.12 |
| Cycling 0.4 per day | 1.7 | 2.1 | 0.45 |
| Grid factor does not fall | 3.4 | 4.1 | 0.89 |
| 2025 edition grid factors | 2.7 | 3.2 | 0.69 |
| Pack and enclosure add 30% | 1.9 | 2.4 | 0.50 |
| Pack and enclosure add 60% | 1.6 | 1.9 | 0.41 |

**What decides the answer for the extra capacity:** whether it is cycled at all. If every kWh is cycled like the first 10, extra capacity returns 5 times its carbon even in the system view. If homes cannot use it, it returns almost nothing. **That is the single number the data cannot yet give us** (see section 5).

## 4. Assumptions (all in `docs/ASSUMPTIONS.md`, section 8)

Official or sourced: grid factors (NGA 2026, via a third-party transcription to verify), the 62 kg CO2e/kWh cell footprint (Peiseler 2024), monthly capacity and size bands (CER). **Assumed:** cycling 0.4–0.8 a day (centred on what a Victorian smart-meter study implies; AEMC models 1.0), saturation size 8–16 kWh, 0–30% use of capacity above it, efficiency 88–95%, midday/evening intensity ratio 0.3–1.0, grid decline 2–8% a year, state mix of sizes equal to the national mix.

## 5. What would make this publishable

1. **Measured throughput by battery size** (AEMO, a distributor, or a smart-meter study such as the Victorian C4NET data). This replaces the saturation assumption and is the biggest driver.
2. **Marginal emission factors by hour and state** (AEMO data) instead of annual averages.
3. **Verify the NGA table** against the DCCEEW workbook (the file blocks automated fetches; a manual download is needed).
4. **Pack-level life-cycle inventory** for the three or four leading brands, replacing the +30% placeholder.
5. Re-run when the December-quarter data arrive.

## 6. What this does not claim
It is not an ASRS disclosure, not a roadmap to any target, and not an estimate of the whole program's effect on the grid (which also depends on how batteries are operated and on wholesale prices). It estimates whether the manufacturing carbon is repaid, by state and by size, and shows that the rebate's size design is where that return is lost.
