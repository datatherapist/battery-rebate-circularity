> **Superseded.** The manuscript was rebuilt in standard order on 27 December 2026 and these changes are in it. Kept for the record.

# Manuscript revision notes (draft of 17 December 2026 to the 20 December 2026 analysis)

The manuscript is the Claude doc "Rebate design and future home battery waste". **Applied on 20 December 2026** (new title, abstract sentence, Results section and Figure 3, Methods subsection "Operational carbon", scope and revision notes, limitations, availability statements, six new sources). Not applied: widening Table 1's mass rows (a caveat and a sensitivity were added instead), and the open items listed in section 6. Below is every change the new analysis requires, with replacement text ready to paste. Every number comes from `results/` and passes `run_all.py`.

## 1. New headline
Old: "Rebate design is linked to the size, not the timing, of future home battery waste."
Suggested: **"Rebate tiers shaped the size of home batteries, and with it their carbon payback and waste"**

## 2. Abstract: add before the last sentence
"Over their lives the batteries are likely to repay their manufacturing carbon (0.95 Mt CO2e against an estimated 2.4–8.8 Mt avoided), but the extra capacity bought before the change is not: it returns about 0.7 times its 0.15 Mt manufacturing carbon when the grid effect of stored solar is counted, and its payback depends on whether a home can use it."

## 3. New Results section: "The extra capacity may not repay its carbon" (after Table 1)
"We combined the monthly capacity by state with official grid emission factors (NGA Factors 2026) and assumed cycling of usable capacity (Methods). Over a 10–15-year life the 15.3 GWh avoids 8.8 Mt CO2e (4.8–14.7) if each discharged kWh replaces grid imports, and 2.4 Mt (−0.7 to 7.4) once the grid emissions that the stored solar would have displaced are subtracted. Both exceed the 0.95 Mt manufacturing carbon in most draws (100% and 73%). The extra 2.4 GWh behaves differently. It returns 3.1 times its manufacturing carbon in the first view and 0.65 times in the second (net benefit in 88% and 37% of draws), because capacity beyond about 8–16 kWh is cycled little in a typical home (Fig. 3a). Returns are lowest where the grid is cleanest: South Australia and Tasmania, 0.9 in the second view, against 3.2 in Victoria (Fig. 3b). A battery needs only about 9–15 full cycles a year to repay manufacturing carbon in the mainland states in the first view, so the question is use, not rate."

New **Figure 3** (`figures/paper_fig3_net_carbon.png`): a, carbon return by battery size; b, fleet return by state; c, manufacturing against avoided carbon for the fleet and the extra capacity.

## 4. Edits to existing text

| Where | Change |
|---|---|
| Discussion, "Extra capacity is not automatically wasted" | Replace "our carbon figures leave out any emissions avoided in use" with a pointer to the new section. Keep the Fares and Webber point: it is the system view. |
| Limitations, "Carbon is understated" | State the operational assumptions (cycling, saturation) and that grid factors are annual averages. Add the +30% / +60% pack sensitivity. |
| Limitations, "Battery type and lifetime are assumed" | Replace "We treat all batteries as lithium iron phosphate" with: Fox ESS, GoodWe and Sungrow datasheets state LFP; the market mix is unknown. |
| Methods, Carbon and weight | The weight range 10.9–13.9 kg/kWh is the Sungrow range only. Other leading brands span 8.5–17.6. State that fleet mass is plausibly 130–265 kt (`results/mass_sensitivity.csv`) and widen Table 1's mass rows accordingly. |
| Methods, Data | Replace "should be downloaded and compared again before submission" with: the transcribed files were compared with the regulator's downloaded files on 20 December 2026 and agree (step 0). |
| Introduction and Methods, rebate rules | Add the two announcement dates: the department announced the adjustments on 15 December 2025, the regulator published the tiers on 17 February 2026. Say the data cover small-scale batteries bought by households and small businesses (commercial share 1.4–3.2%), not only homes. |
| Discussion, consumer behaviour | Say the pre-deadline rush is part of the response to the rules: purchases pulled forward and re-sized to the tier edges. Step 9 finds size stayed at or below trend in February–April, so the size step is not overstated by the rush. |
| Methods, Data | Add: the later postcode files raise the fleet by 3.5% and leave extra capacity at 2.4 GWh and the peak year at 2038; the regulator revises recent months until about September 2027. |
| Code availability | "about 20 seconds" becomes "about two minutes"; "Table 1 and Figures 1 and 2" becomes "Table 1 and Figures 1 to 3"; add the grid-factor file. |
| Data availability | Add the NGA Factors 2026 (DCCEEW) and the battery datasheets (`data/raw/battery_product_specs.csv`). |
| References | Add: DCCEEW, National Greenhouse Accounts Factors 2026; AEMC residential battery appendix (cycling assumption); C4NET study. |

## 5. Methods subsection to add: "Operational carbon"
"For each monthly cohort we assigned the published share of systems in four size bands and rescaled the band sizes so their mean equals the published average. A battery of size s was assumed to cycle min(s, S*) + φ·max(s − S*, 0) kWh per full cycle, 365 × c times a year, with c drawn from 0.4–0.8, S* from 8–16 kWh and φ from 0–0.3. Discharged energy displaced grid imports at each state's Scope 2 factor (NGA Factors 2026), falling by 2–8% a year over a 10–15 year life. In the system view we subtracted the stored solar's displaced grid emissions, taken as 0.3–1.0 times the factor and divided by a round-trip efficiency of 0.88–0.95. Extra capacity was the same quantity as in Table 1, and its operational effect was the difference between the observed sizes and sizes with the extra removed. Manufacturing carbon was unchanged from Table 1."

## 6. Before submission
- Replace the assumed throughput (c, S*, φ) with measured data. This is the result's weakest point.
- Verify the grid factors against the DCCEEW workbook.
- Do not describe the figures as a "decarbonisation roadmap" or as ASRS-aligned.
