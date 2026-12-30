"""Run the whole analysis in order.

    python run_all.py                  # steps 1-4, 13, 14, 12, 16, 17, 8, 18-27, 6, then 9-11 and the exploratory figure
    python run_all.py --no-exploratory # without the exploratory figure

Steps 7 and 15 (building the postcode totals from the regulator's large downloads) and the folder form of step 16 are
optional and run by hand; their small outputs are committed in data/raw.

Stops at the first step that fails. Step 6 fails if any number quoted in the
manuscript no longer matches what the code reproduces.
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAPER_STEPS = [
    "src/01_build_monthly_dataset.py",
    "src/02_wa_postcodes.py",
    "src/03_size_step_its.py",
    "src/04_extra_capacity_and_waste.py",
    "src/13_size_bands_and_lifetime_spread.py",      # size bands (Table 3) and lifetime spread (Table 5); before the figures
    "src/14_paper_figures.py",                       # the eight figures
    "src/12_net_carbon_outcome.py",                  # operational carbon (Table 6); before the number check
    "src/16_postcode_test.py",                       # postcode test (Table 7), from the committed postcode windows
    "src/17_prediction_thresholds.py",               # reference values and thresholds for Table 2
    "src/08_cross_check_and_sensitivity.py",         # later data versions (Table 9), benchmark range; before the number check
    "src/18_cause_tests.py",                         # break-date, permutation and per-state checks (Table 8); before the number check
    "src/19_carbon_breakeven.py",                    # break-even footprints and use of capacity (Table 6); needs step 12; before the number check
    "src/20_carbon_published_footprints.py",         # break-even rule placed on published footprints (Results, carbon); needs step 12; before the number check
    "src/21_field_anchors.py",                       # early-retirement scenario and outside size series; before the number check
    "src/22_predictions_2027.py",                    # support schedule, simulated operating characteristics of the 2027 test, band order; before the number check
    "src/23_test_2027.py",                           # executable 2027 test (runs on data/raw/cer_monthly_2027.csv once it exists) and its demonstration; needs step 22
    "src/24_cost_per_tonne.py",                      # public cost per net tonne, marginal cost by size, observed-cycling anchor; needs steps 12 and 22; before the number check
    "src/25_design_frontier.py",                     # alternative rebate shapes costed against the May 2026 response (Table 11); needs steps 12, 13 and 22; before the number check
    "src/26_eol_roadmap.py",                         # end-of-life tonnage by scenario and a stewardship levy (Table 12); needs step 12; before the number check
    "src/27_value_for_money.py",                     # rebate against utility-scale storage cost, and a floor on discharge (Table 13); needs step 12; before the number check
    "src/06_check_paper_numbers.py",
    "src/09_announcement_effect.py",           # supplementary
    "src/10_check_against_official_statements.py",   # supplementary
    "src/11_battery_specs_and_mass.py",              # supplementary: mass-per-kWh by brand, mass sensitivity
]
EXPLORATORY_STEPS = ["exploratory/wa_vs_germany.py"]


def main(argv):
    steps = PAPER_STEPS + ([] if "--no-exploratory" in argv else EXPLORATORY_STEPS)
    start = time.time()
    for step in steps:
        print(f"\n==> {step}", flush=True)
        subprocess.run([sys.executable, str(ROOT / step)], check=True, cwd=ROOT)
    print(f"\nAll {len(steps)} steps finished in {time.time() - start:.0f} s. Outputs are in results/ and figures/.")


if __name__ == "__main__":
    main(sys.argv[1:])
