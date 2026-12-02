import json
import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "src" / "dashboard" / "app.py"


class DashboardAppTests(unittest.TestCase):
    def test_dashboard_uses_final_reviewed_scores_and_real_data_views(self):
        app = AppTest.from_file(str(APP_PATH)).run()

        self.assertFalse(app.exception)
        self.assertEqual(app.title[0].value, "AI Adoption Index | Financial Firms")
        self.assertEqual(
            [tab.label for tab in app.tabs],
            [
                "Sector Index",
                "Company Scores",
                "Agent Demo",
                "Six-Firm Pilot",
                "Scoring Method",
                "About the Data",
            ],
        )
        self.assertIn("all 200 passages held for review", app.warning[0].value)
        self.assertIn("agent labels", app.warning[0].value)
        self.assertFalse(any("Fictional" in tab.label for tab in app.tabs))

        year_selector = next(
            selector
            for selector in app.selectbox
            if selector.label == "Fiscal year for firm comparison"
        )
        self.assertEqual(list(year_selector.options), ["2024", "2025"])

        company_table = next(
            table.value
            for table in app.dataframe
            if "Ticker" in table.value.columns
        )
        self.assertEqual(len(company_table), 76)
        self.assertEqual(company_table["Fiscal year"].unique().tolist(), [2025])

        about_text = "\n".join(element.value for element in app.markdown)
        self.assertIn("agent_scores_reviewed.csv", about_text)
        self.assertIn("All 200 passages held for review", about_text)
        self.assertIn("sp500_financials/sector_index.csv", about_text)
        self.assertIn("separate six-firm pilot tab", about_text)
        self.assertIn("does not provide passage-level drill-down", about_text)

        scoring_text = "\n".join(element.value for element in app.markdown)
        for method_detail in (
            "11 AI use areas",
            "Enterprise-wide",
            "divided by 33 (11 areas × 3)",
            "payment firms, exchanges, and brokers",
            "equal-weighted index (AI-EW)",
            "market-cap-weighted index (AI-CW)",
        ):
            self.assertIn(method_detail, scoring_text)

        for key in (
            "score_help_ai_use_score",
            "score_help_readiness_score",
            "score_help_talk_ratio",
        ):
            self.assertTrue(any(button.key == key for button in app.button))

    def test_sector_overview_renders_equal_and_market_cap_weighted_series(self):
        app = AppTest.from_file(str(APP_PATH)).run()

        self.assertFalse(app.exception)
        self.assertIn(
            "76 S&P 500 Financials firms",
            "\n".join(element.value for element in app.markdown),
        )
        sector_chart = next(
            json.loads(chart.proto.spec)
            for chart in app.get("plotly_chart")
            if {
                trace.get("name")
                for trace in json.loads(chart.proto.spec).get("data", [])
            }
            == {
                "Equal-weighted (AI-EW)",
                "Market-cap-weighted (AI-CW)",
            }
        )
        traces = {trace["name"]: trace for trace in sector_chart["data"]}
        self.assertEqual(traces["Equal-weighted (AI-EW)"]["x"], [2024, 2025])
        self.assertEqual(traces["Equal-weighted (AI-EW)"]["y"], [6.4, 8.9])
        self.assertEqual(traces["Market-cap-weighted (AI-CW)"]["y"], [6.6, 10.2])

        sector_table = next(
            table.value
            for table in app.dataframe
            if "Firms in index" in table.value.columns
        )
        self.assertEqual(sector_table["Firms in index"].tolist(), [76, 76])
        self.assertEqual(
            sector_table["Fiscal year"].tolist(),
            [2024, 2025],
        )
        for key in (
            "sector_help_fiscal_year",
            "sector_help_firms_in_index",
            "sector_help_equal_weighted_score",
            "sector_help_market_cap_weighted_score",
            "sector_help_public_float_usd",
        ):
            self.assertTrue(any(button.key == key for button in app.button))

        pilot_table = next(
            table.value
            for table in app.dataframe
            if "Firms in index" in table.value.columns
            and table.value["Firms in index"].tolist() == [6, 6, 6]
        )
        self.assertEqual(pilot_table["Fiscal year"].tolist(), [2023, 2024, 2025])

    def test_csv_download_controls_are_above_their_data_tables(self):
        app = AppTest.from_file(str(APP_PATH)).run()

        self.assertFalse(app.exception)
        downloads = {button.key: button for button in app.get("download_button")}
        self.assertEqual(
            set(downloads),
            {
                "download_company_scores_csv",
                "download_sector_index_csv",
                "download_pilot_company_scores_csv",
                "download_pilot_sector_index_csv",
            },
        )
        self.assertEqual(
            downloads["download_company_scores_csv"].label,
            "Download company scores (CSV)",
        )
        self.assertEqual(
            downloads["download_sector_index_csv"].label,
            "Download sector index (CSV)",
        )
        company_download = downloads["download_company_scores_csv"]
        sector_download = downloads["download_sector_index_csv"]
        self.assertIn("all firms and complete fiscal years", company_download.proto.help)
        self.assertIn("Partial FY2026 is excluded", company_download.proto.help)
        self.assertIn("complete-year sector-index table", sector_download.proto.help)
        self.assertTrue(company_download.proto.url.endswith(".csv"))
        self.assertTrue(sector_download.proto.url.endswith(".csv"))

    def test_pilot_view_keeps_the_six_company_sample_and_citi_benchmark(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        markdown = "\n".join(element.value for element in app.markdown)
        self.assertIn("JPMorgan Chase, Bank of America, Capital One", markdown)
        self.assertIn("Citigroup remains an individual-company benchmark", markdown)

    def test_missing_company_year_remains_unavailable_in_table(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        year_selector = next(
            selector
            for selector in app.selectbox
            if selector.label == "Fiscal year for firm comparison"
        )
        year_selector.set_value("2024")
        app.run()

        company_table = next(
            table.value
            for table in app.dataframe
            if "Ticker" in table.value.columns
        )
        berkshire_row = company_table.loc[company_table["Ticker"] == "BRK.B"].iloc[0]
        self.assertEqual(berkshire_row["Status"], "AI Use Score only")
        self.assertEqual(berkshire_row["AI Use Score"], 0)
        self.assertTrue(pd.isna(berkshire_row["Readiness Score"]))
        self.assertTrue(pd.isna(berkshire_row["Scenarios with use"]))

    def test_metric_help_explains_score_definition_and_limitations(self):
        app = AppTest.from_file(str(APP_PATH)).run()
        help_button = next(
            button for button in app.button if button.key == "score_help_ai_use_score"
        )
        help_button.click()
        app.run()

        self.assertTrue(
            any(
                "3, 1, or 0.5" in info.value
                and "all held passages reviewed by people" in info.value
                for info in app.info
            )
        )


if __name__ == "__main__":
    unittest.main()
