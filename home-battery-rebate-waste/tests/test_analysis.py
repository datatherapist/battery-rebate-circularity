"""Tests for the analysis. Run from the repository root:

    python -m unittest discover -s tests -v

The data and helper tests take a second. The full reproduction test copies the
repository to a temporary folder, runs every step in run_all.py there and takes about 1 minute.
Set SKIP_SLOW=1 to skip it.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from math import gamma
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import RAW, ols, prof  # noqa: E402


CHECK_COUNT = 768  # number of manuscript values that step 6 compares (results/paper_numbers_check.csv)


class TestRawData(unittest.TestCase):
    """Basic sanity checks on the input files in data/raw."""

    def test_capacity_by_state_is_cumulative(self):
        d = pd.read_csv(RAW / "qcmr-q3-2026-figure-3-1.csv").set_index("Year - Month")
        self.assertEqual(len(d), 15)                       # July 2025 to September 2026
        self.assertTrue((d.diff().dropna() >= 0).all().all(), "cumulative capacity should never fall")
        self.assertAlmostEqual(d.iloc[-1].sum() / 1000, 15.3, delta=0.05)   # published 15.3 GWh

    def test_size_band_shares_sum_to_100(self):
        s = pd.read_csv(RAW / "cer_size_bands_transcribed.csv")
        total = s[["share_0_14_kWh", "share_14_28_kWh", "share_28_50_kWh", "share_50_100_kWh"]].sum(axis=1)
        self.assertTrue(((total - 100).abs() <= 0.2).all(), f"band shares do not sum to 100: {total.tolist()}")
        self.assertEqual(len(s), 15)

    def test_wa_postcodes(self):
        wa = pd.read_csv(RAW / "cer_wa_postcode_battery_capacity_kWh.csv", dtype={"postcode": str})
        self.assertEqual(len(wa), 310)
        self.assertFalse(wa.postcode.duplicated().any())
        self.assertTrue(wa.postcode.astype(int).between(6000, 6999).all(), "WA postcodes start with 6")
        self.assertTrue((wa.usable_kWh >= 0).all())

    def test_national_postcode_totals(self):
        t = pd.read_csv(RAW / "cer_national_monthly_from_postcode_files.csv", index_col="month")
        self.assertEqual(len(t), 16)                      # July 2025 to October 2026
        self.assertEqual(int(t.WA_installations.sum()), 65733)   # matches the WA program installations quoted
        self.assertEqual(int(t.WA_installations.iloc[:6].sum()), 22793)
        self.assertEqual(int(t.WA_installations.iloc[6:].sum()), 42940)
        self.assertAlmostEqual(t.WA_usable_MWh.sum(), 1424.5, delta=0.1)   # same total as the WA postcode file

    def test_later_version_capacity(self):
        """Workbook as at 30 November 2026 (step 15): 17 months, July 2025 to November 2026, and a September 2026 total above the report's."""
        v = pd.read_csv(RAW / "cer_national_monthly_capacity_later_version.csv", index_col="month")
        self.assertEqual(len(v), 17)
        self.assertEqual(v.index[0], "2025-07")
        self.assertEqual(v.index[-1], "2026-11")
        self.assertTrue((v.national_usable_MWh > 0).all())
        self.assertGreater(v.loc["2026-09", "national_usable_MWh"], 800)   # 842 MWh against 385 in the report
        self.assertAlmostEqual(v.loc["2025-07":"2026-09", "national_usable_MWh"].sum(), 15963, delta=3)

    def test_postcode_windows(self):
        """Windows used by the postcode test (step 16): leading zeros kept, no duplicates, capacity and installations non-negative."""
        w = pd.read_csv(RAW / "cer_postcode_windows.csv", dtype={"postcode": str})
        self.assertEqual(len(w), 2501)
        self.assertFalse(w.postcode.duplicated().any())
        self.assertTrue((w.postcode.str.len() == 4).all())
        self.assertTrue((w.state[w.postcode.str.startswith("08")] == "NT").all())
        for c in w.columns[2:]:
            self.assertTrue((w[c] >= 0).all(), c)

    def test_retrofit_shares_sum_to_100(self):
        r = pd.read_csv(RAW / "qcmr-q3-2026-figure-3-6.csv").set_index("Year - Month")
        self.assertTrue(((r.sum(axis=1) - 100).abs() <= 0.2).all())


class TestBatterySpecs(unittest.TestCase):
    """The datasheet table behind the mass assumption (data/raw/battery_product_specs.csv)."""

    def setUp(self):
        self.s = pd.read_csv(RAW / "battery_product_specs.csv")
        self.s["ratio"] = self.s.weight_kg / self.s.usable_kWh

    def test_table_is_complete(self):
        self.assertEqual(self.s[["brand", "product", "usable_kWh", "weight_kg", "source", "status"]].isna().sum().sum(), 0)
        self.assertTrue((self.s.usable_kWh > 0).all() and (self.s.weight_kg > 0).all())
        self.assertFalse(self.s["product"].duplicated().any())

    def test_sungrow_range_is_the_manuscript_mass_assumption(self):
        r = self.s[self.s.brand == "Sungrow"].ratio
        self.assertAlmostEqual(r.min(), 10.9, delta=0.01)
        self.assertAlmostEqual(r.max(), 13.9, delta=0.02)

    def test_other_brands_lie_outside_the_manuscript_range(self):
        # the reason the sensitivity in step 11 exists: GoodWe is heavier, Fox ESS lighter
        g = self.s[self.s.brand == "GoodWe"].ratio
        f = self.s[self.s.brand == "Fox ESS"].ratio
        self.assertGreater(g.min(), 13.9)
        self.assertLess(f.max(), 10.9)


class TestManifest(unittest.TestCase):
    """The checksum manifest of the regulator's original files (data/regulator_files_manifest.csv)."""

    def test_manifest_is_complete(self):
        m = pd.read_csv(ROOT / "data" / "regulator_files_manifest.csv")
        self.assertEqual(len(m), 8)
        self.assertTrue(m.sha256.str.fullmatch(r"[0-9a-f]{64}").all())
        self.assertFalse(m.retrieved_on.isna().any())
        col = m.byte_identical_to_copy_supplied_2026_12_27
        # seven files were compared byte for byte; the 30 November workbook is the only copy, so nothing to compare
        self.assertEqual((col == "yes").sum(), 7)
        self.assertTrue(col[col != "yes"].str.startswith("not applicable").all())


class TestGridFactors(unittest.TestCase):
    """Official grid factors used by step 12 (data/raw/grid_emission_factors_nga.csv)."""

    def test_factors_are_complete_and_sane(self):
        g = pd.read_csv(RAW / "grid_emission_factors_nga.csv").set_index("state")
        for s in ("NSW", "ACT", "VIC", "QLD", "SA", "WA", "TAS", "NT", "National"):
            self.assertIn(s, g.index)
        f = g["scope2_2026_kgCO2e_per_kWh"]
        self.assertTrue(f.between(0.1, 1.0).all())
        self.assertEqual(f["NSW"], f["ACT"])                       # one grid for NSW and the ACT
        self.assertAlmostEqual(f["National"], 0.59)
        self.assertGreater(f["VIC"], f["SA"])                       # brown coal against a wind and solar grid


class TestHelpers(unittest.TestCase):
    """The regression and retirement helpers in src/common.py."""

    def test_ols_coefficients_match_numpy(self):
        rng = np.random.default_rng(1)
        X = np.c_[np.ones(40), rng.normal(size=(40, 2))]
        y = X @ np.array([1.0, 2.0, -0.5]) + rng.normal(scale=0.1, size=40)
        b, se, e, df = ols(X, y)
        np.testing.assert_allclose(b, np.linalg.lstsq(X, y, rcond=None)[0], rtol=1e-10)
        self.assertEqual(df, 37)
        self.assertTrue((se > 0).all())

    def test_weibull_retires_everything_by_2060(self):
        t = 2025.5 + np.arange(15) / 12 + 1 / 24
        w = np.ones(15)
        for L, k in ((10, 3), (12, 4), (15, 6)):
            _, A = prof(t, w, L, k)
            self.assertAlmostEqual(A.sum(), 15, places=2)

    def test_weibull_mean_life(self):
        # one cohort installed at the start of 2026: mean retirement age should be close to L
        L, k = 12.0, 4.0
        _, A = prof(np.array([2026.0]), np.array([1.0]), L, k)
        mid_age = np.arange(2026, 2061) + 0.5 - 2026.0
        self.assertAlmostEqual((A * mid_age).sum(), L, delta=0.1)
        self.assertAlmostEqual(L / gamma(1 + 1 / k) * gamma(1 + 1 / k), L)


class TestTest2027(unittest.TestCase):
    """Files and committed results behind the 2027 test (steps 22 to 24)."""

    def test_new_raw_files_have_sources(self):
        for f in ("field_throughput_published.csv", "carbon_price_reference.csv"):
            d = pd.read_csv(RAW / f)
            self.assertFalse(d[["series", "period", "value", "unit", "source", "how_obtained"]].isna().any().any(), f)
        tp = pd.read_csv(RAW / "field_throughput_published.csv").set_index("series")
        self.assertEqual(float(tp.loc["aemo_evening_peak_window_hours", "value"]), 5.0)
        cp = pd.read_csv(RAW / "carbon_price_reference.csv").set_index("series")
        self.assertAlmostEqual(float(cp.loc["accu_generic_spot_price", "value"]), 37.5)

    def test_template_has_the_columns_that_step_23_reads(self):
        t = pd.read_csv(RAW / "cer_monthly_2027_TEMPLATE.csv")
        self.assertEqual(list(t.columns), ["month", "avg_size_kWh", "pct_0_14kWh", "pct_14_28kWh", "pct_28_50kWh", "pct_50_100kWh", "MWh_national"])
        self.assertEqual(len(t), 6)                       # January to June 2027

    def test_demonstration_series_return_the_verdict_they_were_built_for(self):
        v = pd.read_csv(ROOT / "results" / "test_2027_demo_verdicts.csv")
        self.assertEqual(len(v), 4)
        self.assertTrue((v.intended == v.verdict).all(), v.to_string())

    def test_support_schedule_matches_the_may_2026_changes_of_step_3(self):
        import json
        n = {}
        for f in ("numbers_03.json", "numbers_22.json"):
            n.update(json.loads((ROOT / "results" / f).read_text()))
        self.assertAlmostEqual(n["may26_marginal_change_28_50_pct"], n["marginal_support_change_band3_pct"], places=6)
        self.assertAlmostEqual(n["mar27_marginal_change_14_28_pct"], -50.0, places=6)
        self.assertEqual(n["apr27_marginal_change_28_50_pct"], -100.0)

    def test_scenarios_are_ordered_and_the_midpoint_lies_between_the_two_readings(self):
        import json
        n = json.loads((ROOT / "results" / "numbers_22.json").read_text())
        self.assertLess(n["share_marginal_rule_pct"], n["share_midpoint_pct"])
        self.assertLess(n["share_midpoint_pct"], n["share_total_rule_pct"])
        self.assertLess(n["share_total_rule_pct"], n["ref_share_mean_pct"])


class TestDesignRoadmapValue(unittest.TestCase):
    """Raw files and committed results behind the rebate-design, end-of-life and value-for-money steps (25 to 27)."""

    def test_new_raw_files_have_sources(self):
        for f in ("end_of_life_costs_and_arisings_published.csv", "program_volume_scenarios_published.csv", "gencost_storage_costs_published.csv"):
            d = pd.read_csv(RAW / f)
            self.assertFalse(d[["series", "period", "value", "unit", "source", "how_obtained"]].isna().any().any(), f)

    def test_gencost_per_kw_is_per_kwh_times_hours(self):
        g = pd.read_csv(RAW / "gencost_storage_costs_published.csv").set_index("series")
        for h in (1, 2, 4, 8):
            self.assertAlmostEqual(float(g.loc[f"utility_storage_{h}h_total_cost", "value"]) * h, float(g.loc[f"utility_storage_{h}h_total_cost_per_kw", "value"]), delta=1.0)

    def test_design_ranking_is_the_same_in_every_sensitivity_run(self):
        s = pd.read_csv(ROOT / "results" / "design_frontier_sensitivity.csv")
        s = s[s.design.isin(list("ABCDEFGH"))]
        for (sc, rd), g in s.groupby(["scenario", "reading"]):
            for col in ("A_per_net_t_hh", "A_per_net_t_sys"):
                self.assertEqual("".join(g.sort_values(col).design), "HEDCFBGA", (sc, rd, col))

    def test_design_model_reproduces_the_may_2026_bands_and_the_downsizing_bounds_are_ordered(self):
        f = pd.read_csv(ROOT / "results" / "design_response_fit.csv")
        for band in ("14-28", "28-50", "50+"):
            r = f[f.band == band]
            self.assertTrue(((r.observed_change_pct - r.model_change_pct).abs() < 0.5).all(), r.to_string())
        b = pd.read_csv(ROOT / "results" / "design_downsizing_bounds.csv")
        self.assertTrue((b.downsizing_min < b.downsizing_max_monotone).all())

    def test_end_of_life_scenarios_are_ordered_and_the_levy_rises_with_cost_and_falls_with_discounting(self):
        import json
        n = json.loads((ROOT / "results" / "numbers_26.json").read_text())
        self.assertAlmostEqual(n["observed_capacity_GWh"], 15.288, places=3)
        self.assertLess(n["inst_peak_kt_per_year_median"], n["gov40_peak_kt_per_year_median"])
        self.assertLess(n["gov40_peak_kt_per_year_median"], n["cec59_peak_kt_per_year_median"])
        for r in (0, 3, 7):
            self.assertLess(n[f"levy_low_{r}pct_levy_A_per_kWh_median"], n[f"levy_mid_{r}pct_levy_A_per_kWh_median"])
            self.assertLess(n[f"levy_mid_{r}pct_levy_A_per_kWh_median"], n[f"levy_high_{r}pct_levy_A_per_kWh_median"])
        for c in ("low", "mid", "high"):
            self.assertLess(n[f"levy_{c}_7pct_levy_A_per_kWh_median"], n[f"levy_{c}_3pct_levy_A_per_kWh_median"])
            self.assertLess(n[f"levy_{c}_3pct_levy_A_per_kWh_median"], n[f"levy_{c}_0pct_levy_A_per_kWh_median"])
        # the installed-only peak equals the Weibull peak of step 4 times the median mass (23.15 kt is the figure of Table 4)
        self.assertAlmostEqual(n["inst_peak_kt_per_year_median"], 23.15, places=1)

    def test_value_for_money_break_even_is_far_above_the_observed_evening_reduction(self):
        import json
        n = json.loads((ROOT / "results" / "numbers_27.json").read_text())
        for tag in ("old", "may26", "apr27"):
            self.assertGreater(n[f"{tag}_breakeven_evening_reduction_kW_4h"], 2 * n["evening_kw"])
        self.assertGreater(n["old_support_per_install_A"], n["may26_support_per_install_A"])
        self.assertGreater(n["may26_support_per_install_A"], n["apr27_support_per_install_A"])
        # the carbon return at the evening-window floor never exceeds the return in the model
        for q in ("fleet_household", "fleet_system", "extra_capacity_household", "extra_capacity_system"):
            self.assertLess(n[f"cycling_{q}_return_scaled_to_observed_median"], n[f"cycling_{q}_return_model_median"])


@unittest.skipIf(os.environ.get("SKIP_SLOW") == "1", "SKIP_SLOW=1")
class TestReproduction(unittest.TestCase):
    """Run the whole analysis from a clean copy and check every manuscript number."""

    def test_full_pipeline_reproduces_manuscript_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "repo"
            shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("results", "figures", "__pycache__", ".git"))
            run = subprocess.run([sys.executable, "run_all.py", "--no-exploratory"], cwd=dst,
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout[-3000:] + run.stderr[-3000:])
            check = pd.read_csv(dst / "results" / "paper_numbers_check.csv")
            self.assertEqual(len(check), CHECK_COUNT)
            self.assertTrue((check.match == "yes").all(), check[check.match != "yes"].to_string())
            for f in ("fig_1_support_per_kwh.png", "fig_2_average_size.png", "fig_3_share_by_size_band.png",
                      "fig_4_installations_by_band.png", "fig_5_change_by_band.png", "fig_6_capacity_installed.png",
                      "fig_7_annual_waste.png", "fig_8_retirement_timing.png"):
                self.assertTrue((dst / "figures" / f).exists(), f)
            for f in ("size_band_installs_monthly.csv", "size_band_response_baselines.csv", "size_band_support_vs_installs.csv", "lifetime_spread_sensitivity.csv"):
                self.assertTrue((dst / "results" / f).exists(), f)
            for f in ("postcode_test.csv", "prediction_thresholds.csv", "predictions_2027_power.csv", "test_2027_demo_verdicts.csv", "public_cost_extra_capacity.csv", "numbers_22.json", "numbers_23.json", "numbers_24.json", "net_carbon_system_footprint.csv", "sensitivity_benchmark_range.csv", "numbers_16.json", "numbers_17.json", "design_frontier.csv", "design_frontier_sensitivity.csv", "design_downsizing_bounds.csv", "eol_roadmap_summary.csv", "eol_levy_cases.csv", "value_for_money_by_rule.csv", "value_for_money_cycling_check.csv", "numbers_25.json", "numbers_26.json", "numbers_27.json"):
                self.assertTrue((dst / "results" / f).exists(), f)
            for f in ("cross_check_postcode_vs_report.csv", "sensitivity_postcode_snapshot.csv", "announcement_effect.csv", "official_benchmarks.csv", "mass_sensitivity.csv", "battery_kg_per_kwh_by_brand.csv", "net_carbon_headline.csv", "net_carbon_by_state.csv", "net_carbon_sensitivity.csv"):
                self.assertTrue((dst / "results" / f).exists(), f)
            self.assertTrue((dst / "figures" / "paper_fig3_net_carbon.png").exists())
            for f in ("fig_design_frontier.png", "fig_eol_roadmap.png", "fig_value_for_money.png"):
                self.assertTrue((dst / "figures" / f).exists(), f)
            h = pd.read_csv(dst / "results" / "net_carbon_headline.csv").set_index("quantity")["median"]
            fleet = "Fleet (all batteries installed July 2025 to September 2026)"
            self.assertAlmostEqual(h[fleet + ": manufacturing carbon (cells)"], 0.948, places=3)   # same as Table 1
            self.assertGreater(h[fleet + ": avoided, household view"], h[fleet + ": avoided, system view"])
            bench = pd.read_csv(dst / "results" / "official_benchmarks.csv")
            self.assertTrue((bench.agrees == "yes").all(), bench[bench.agrees != "yes"].to_string())


if __name__ == "__main__":
    unittest.main()
