"""Streamlit dashboard for consensus-based company scores and sector indexes."""

import csv
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Streamlit Cloud runs this file directly; put the repo root on the path so `src.` imports work.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.dashboard import agent_tab
from src.dashboard.score_data import (
    SCORE_METRIC_HELP,
    SectorYearIndex,
    complete_fiscal_year_scores,
    complete_sector_index_years,
    company_scores_csv,
    FINAL_SECTOR_INDEX_FILE,
    format_scenario_code,
    load_firm_labels,
    load_company_scores,
    load_final_company_scores,
    load_sector_index,
    sector_index_csv,
    validate_firm_labels,
)
from src.dashboard.theme import (
    BODY_FONT,
    CHART_PALETTE,
    COLORS,
    HEADING_FONT,
    THEME_CSS,
    book_title,
)


st.set_page_config(
    page_title="AI Adoption Index | Financial Firms",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(THEME_CSS, unsafe_allow_html=True)


def chart_layout(title, y_title=None):
    return {
        "title": {
            "text": title,
            "x": 0,
            "xanchor": "left",
            "font": {"family": HEADING_FONT, "size": 18, "color": COLORS["structural"]},
        },
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": COLORS["surface"],
        "font": {"family": BODY_FONT, "color": COLORS["text"]},
        "margin": {"l": 12, "r": 18, "t": 48, "b": 20},
        "xaxis": {"title": None, "showgrid": False, "linecolor": COLORS["border"]},
        "yaxis": {
            "title": y_title,
            "gridcolor": COLORS["border"],
            "zerolinecolor": COLORS["border"],
        },
        "legend": {"orientation": "h", "y": -0.22},
        "hovermode": "closest",
    }


def render_score_metric_help(metric_names):
    """Render visible, click-to-open definitions beside the score metric labels."""
    st.caption("Select the ? beside a metric to learn how it is calculated.")
    help_columns = st.columns(len(metric_names))
    metric_keys = {
        "AI Use Score": "ai_use_score",
        "Readiness Score": "readiness_score",
        "Talk Ratio (%)": "talk_ratio",
    }
    active_metric = st.session_state.get("active_score_metric_help")
    for column, metric in zip(help_columns, metric_names):
        label_column, button_column = column.columns(
            [0.85, 0.15],
            vertical_alignment="center",
        )
        label_column.markdown(f"**{metric}**")
        with button_column:
            if st.button(
                "?",
                key=f"score_help_{metric_keys[metric]}",
                help=f"Click to learn about {metric}",
            ):
                st.session_state["active_score_metric_help"] = (
                    None if active_metric == metric else metric
                )
                active_metric = st.session_state["active_score_metric_help"]

    if active_metric:
        st.info(f"**{active_metric}.** {SCORE_METRIC_HELP[active_metric]}")


SECTOR_COLUMN_HELP = {
    "Fiscal year": (
        "The fiscal year for the annual SEC filings used in the index. FY2026 is hidden "
        "because it is incomplete."
    ),
    "Firms in index": (
        "Number of S&P 500 Financials firms with a company score and public-float value "
        "included in that year's index."
    ),
    "Equal-weighted score": (
        "The arithmetic average of the included firms' AI Use Scores. Each firm has the "
        "same weight, regardless of size."
    ),
    "Market-cap-weighted score": (
        "The included firms' AI Use Scores weighted by public float from SEC filings. "
        "Larger public-float values contribute more to the index."
    ),
    "Public float (USD)": (
        "The sum of the included firms' public float for that year: the market value of "
        "shares held by non-affiliates, as reported in SEC filings."
    ),
}

SECTOR_COLUMN_KEYS = {
    "Fiscal year": "fiscal_year",
    "Firms in index": "firms_in_index",
    "Equal-weighted score": "equal_weighted_score",
    "Market-cap-weighted score": "market_cap_weighted_score",
    "Public float (USD)": "public_float_usd",
}


def render_sector_table_help():
    """Render visible, click-to-open definitions for the sector table columns."""
    st.caption("Select the ? beside a column to learn what it means.")
    active_column = st.session_state.get("active_sector_column_help")
    with st.container(key="sector_help_row"):
        help_columns = st.columns(len(SECTOR_COLUMN_HELP))
        for column, label in zip(help_columns, SECTOR_COLUMN_HELP):
            with column:
                st.markdown(
                    '<div class="sector-help-heading">'
                    f"<strong>{label}</strong>"
                    "</div>",
                    unsafe_allow_html=True,
                )
                with st.container(key=f"sector_help_button_{SECTOR_COLUMN_KEYS[label]}"):
                    if st.button(
                        "?",
                        key=f"sector_help_{SECTOR_COLUMN_KEYS[label]}",
                        help=f"Click to learn about {label}",
                    ):
                        st.session_state["active_sector_column_help"] = (
                            None if active_column == label else label
                        )
                        active_column = st.session_state["active_sector_column_help"]

    if active_column:
        st.info(f"**{active_column}.** {SECTOR_COLUMN_HELP[active_column]}")


def sector_index_frame(rows: tuple[SectorYearIndex, ...]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Fiscal year": row.fiscal_year,
                "Firms in index": row.n_firms,
                "Equal-weighted score": row.ai_ew,
                "Market-cap-weighted score": row.ai_cw,
                "Public float (USD)": row.total_public_float_usd,
            }
            for row in rows
        ]
    )


def render_table_download(
    *,
    key: str,
    label: str,
    data: bytes,
    filename: str,
    description: str,
) -> None:
    """Render a CSV download control above its corresponding table."""
    st.download_button(
        label,
        data=data,
        file_name=filename,
        mime="text/csv",
        key=key,
        help=description,
        width="content",
    )


st.markdown(
    '<div class="eyebrow">Financial Services · Research Preview</div>',
    unsafe_allow_html=True,
)
st.title(book_title("AI Adoption Index | Financial Firms"))
st.write(
    "Explore reviewed annual SEC disclosure scores for 76 S&P 500 Financials firms, "
    "the sector index, and the six-firm pilot."
)
with st.container(key="global_disclaimer"):
    st.warning(
        "**Label review:** all 200 passages held for review in the 76-firm run were "
        "reviewed by people; other passages retain agent labels. Scores summarize SEC "
        "disclosures and are not verified measures of firm-wide AI adoption."
    )

score_data_error = None
sector_index_error = None
pilot_score_data_error = None
pilot_sector_index_error = None
score_data = None
sector_index = None
pilot_score_data = None
pilot_sector_index = None
firm_labels = {}
try:
    firm_labels = load_firm_labels()
    score_data = load_final_company_scores()
    validate_firm_labels(score_data, firm_labels)
    score_data = complete_fiscal_year_scores(score_data)
    if not score_data:
        score_data_error = "No complete fiscal-year company scores are available."
except (OSError, ValueError, csv.Error) as exc:
    score_data_error = str(exc)

try:
    sector_index = complete_sector_index_years(
        load_sector_index(FINAL_SECTOR_INDEX_FILE, allowed_firms=firm_labels)
    )
    if not sector_index:
        sector_index_error = "No complete fiscal-year sector index rows are available."
except (OSError, ValueError, csv.Error) as exc:
    sector_index_error = str(exc)

try:
    pilot_score_data = complete_fiscal_year_scores(load_company_scores())
except (OSError, ValueError, csv.Error) as exc:
    pilot_score_data_error = str(exc)

try:
    pilot_sector_index = complete_sector_index_years(load_sector_index())
except (OSError, ValueError, csv.Error) as exc:
    pilot_sector_index_error = str(exc)

sector_tab, company_tab, agent_demo_tab, pilot_tab, scoring_tab, about_tab = st.tabs(
    ["Sector Index", "Company Scores", "Agent Demo", "Six-Firm Pilot", "Scoring Method", "About the Data"]
)

with agent_demo_tab:
    agent_tab.render()

with sector_tab:
    st.subheader("S&P 500 Financials Index")
    st.write(
        "Compare equal-weighted and market-cap-weighted AI Use Scores across the 76 "
        "S&P 500 Financials firms. The index uses the final reviewed company scores; "
        "the six-firm proof-of-concept results remain available in the pilot tab."
    )
    if sector_index_error:
        st.error(f"Could not display the sector index: {sector_index_error}")
    elif sector_index:
        latest_index = sector_index[-1]
        summary_columns = st.columns(3)
        summary_columns[0].metric("Latest complete fiscal year", latest_index.fiscal_year)
        summary_columns[1].metric("Firms in index", latest_index.n_firms)
        summary_columns[2].metric(
            "AI Use Score (equal / cap weighted)",
            f"{latest_index.ai_ew:.1f} / {latest_index.ai_cw:.1f}",
        )

        years = [row.fiscal_year for row in sector_index]
        index_chart = go.Figure()
        for name, attribute, color in (
            ("Equal-weighted (AI-EW)", "ai_ew", CHART_PALETTE[0]),
            ("Market-cap-weighted (AI-CW)", "ai_cw", CHART_PALETTE[1]),
        ):
            index_chart.add_trace(
                go.Scatter(
                    name=name,
                    x=years,
                    y=[getattr(row, attribute) for row in sector_index],
                    mode="lines+markers",
                    line={"color": color, "width": 3},
                    marker={"size": 8},
                    hovertemplate="%{x}: %{y:.1f}<extra>%{fullData.name}</extra>",
                )
            )
        index_chart.update_layout(
            **chart_layout("Annual Sector AI Use Score", "AI Use Score (0–100)")
        )
        index_chart.update_xaxes(dtick=1)
        index_chart.update_yaxes(rangemode="tozero")
        st.plotly_chart(
            index_chart,
            width="stretch",
            config={"displayModeBar": False},
        )
        st.caption(
            "The index includes firms with a score and public-float value for each year. "
            "FY2026 is not included because it is incomplete."
        )
        render_sector_table_help()
        render_table_download(
            key="download_sector_index_csv",
            label="Download sector index (CSV)",
            data=sector_index_csv(sector_index),
            filename="ai_adoption_index_sector_index.csv",
            description=(
                "Download the complete-year sector-index table shown below, including "
                "both weighting methods, public float, and included firms."
            ),
        )
        st.dataframe(
            sector_index_frame(sector_index),
            column_config={
                "Fiscal year": st.column_config.NumberColumn(
                    help=SECTOR_COLUMN_HELP["Fiscal year"],
                    format="%d",
                ),
                "Firms in index": st.column_config.NumberColumn(
                    help=SECTOR_COLUMN_HELP["Firms in index"],
                    format="%d",
                ),
                "Equal-weighted score": st.column_config.NumberColumn(
                    help=SECTOR_COLUMN_HELP["Equal-weighted score"],
                    format="%.1f",
                ),
                "Market-cap-weighted score": st.column_config.NumberColumn(
                    help=SECTOR_COLUMN_HELP["Market-cap-weighted score"],
                    format="%.1f",
                ),
                "Public float (USD)": st.column_config.NumberColumn(
                    help=SECTOR_COLUMN_HELP["Public float (USD)"],
                    format="$%d",
                ),
            },
            hide_index=True,
            width="stretch",
        )

with company_tab:
    st.subheader("Individual Firm Scores")
    st.write(
        "Review annual scores and reported use-case categories by company. Missing "
        "company-years are shown as unavailable, not as zero."
    )
    if score_data_error:
        st.error(f"Could not display company scores: {score_data_error}")
    elif score_data:
        score_years = sorted({score.fiscal_year for score in score_data})
        score_tickers = [
            ticker for ticker in firm_labels
            if any(score.ticker == ticker for score in score_data)
        ]
        score_columns = {
            "AI Use Score": "ai_use_score",
            "Readiness Score": "readiness_score",
            "Talk Ratio (%)": "talk_ratio_pct",
        }

        selector_columns = st.columns([1, 2])
        selected_year = selector_columns[0].selectbox(
            "Fiscal year for firm comparison",
            score_years,
            index=score_years.index(2025) if 2025 in score_years else len(score_years) - 1,
        )
        selected_score_tickers = selector_columns[1].multiselect(
            "Firms for trend chart",
            score_tickers,
            default=score_tickers[:6],
            format_func=lambda ticker: firm_labels[ticker],
        )

        score_lookup = {
            (score.ticker, score.fiscal_year): score for score in score_data
        }
        table_rows = []
        for ticker in score_tickers:
            score = score_lookup.get((ticker, selected_year))
            if score is None:
                table_rows.append(
                    {
                        "Company": firm_labels[ticker],
                        "Ticker": ticker,
                        "Fiscal year": selected_year,
                        "Status": "No score available",
                        "AI Use Score": None,
                        "Scenarios with use": None,
                        "Readiness Score": None,
                        "Talk Ratio (%)": None,
                        "Substantive passages": None,
                    }
                )
            else:
                table_rows.append(
                    {
                        "Company": score.company,
                        "Ticker": score.ticker,
                        "Fiscal year": score.fiscal_year,
                        "Status": (
                            "Scored"
                            if score.readiness_score is not None
                            else "AI Use Score only"
                        ),
                        "AI Use Score": score.ai_use_score,
                        "Scenarios with use": (
                            ", ".join(
                                format_scenario_code(code)
                                for code in score.scenarios_with_use
                            )
                            or (
                                "None scored"
                                if score.readiness_score is not None
                                else None
                            )
                        ),
                        "Readiness Score": score.readiness_score,
                        "Talk Ratio (%)": score.talk_ratio_pct,
                        "Substantive passages": score.substantive_ai_passages,
                    }
                )

        render_score_metric_help(score_columns)
        render_table_download(
            key="download_company_scores_csv",
            label="Download company scores (CSV)",
            data=company_scores_csv(score_data),
            filename="ai_adoption_index_company_scores.csv",
            description=(
                "Download scores for all firms and complete fiscal years, independent "
                "of the selected comparison filters. Partial FY2026 is excluded."
            ),
        )
        st.dataframe(
            pd.DataFrame(table_rows),
            column_config={
                "AI Use Score": st.column_config.NumberColumn(
                    "AI Use Score",
                    help=SCORE_METRIC_HELP["AI Use Score"],
                    format="%d",
                ),
                "Readiness Score": st.column_config.NumberColumn(
                    "Readiness Score",
                    help=SCORE_METRIC_HELP["Readiness Score"],
                    format="%d",
                ),
                "Talk Ratio (%)": st.column_config.NumberColumn(
                    "Talk Ratio (%)",
                    help=SCORE_METRIC_HELP["Talk Ratio (%)"],
                    format="%d%%",
                ),
                "Scenarios with use": st.column_config.TextColumn(
                    "Scenarios with use",
                    help=(
                        "Scenario codes and names follow the frozen taxonomy codebook. "
                        "They summarize categories in the score file, not verified "
                        "deployments or passage-level evidence."
                    ),
                ),
            },
            hide_index=True,
            width="stretch",
        )

        if selected_score_tickers:
            selected_metric = st.selectbox(
                "Annual trend metric",
                list(score_columns),
            )
            metric_column = score_columns[selected_metric]
            trend_chart = go.Figure()
            for index, ticker in enumerate(selected_score_tickers):
                by_year = {
                    score.fiscal_year: score
                    for score in score_data
                    if score.ticker == ticker
                }
                trend_chart.add_trace(
                    go.Scatter(
                        name=firm_labels[ticker],
                        x=score_years,
                        y=[
                            getattr(by_year[year], metric_column)
                            if year in by_year
                            else None
                            for year in score_years
                        ],
                        mode="lines+markers",
                        connectgaps=False,
                        line={
                            "color": CHART_PALETTE[index % len(CHART_PALETTE)],
                            "width": 2.5,
                        },
                        marker={"size": 7},
                        hovertemplate="%{x}: %{y}<extra>%{fullData.name}</extra>",
                    )
                )
            trend_chart.update_layout(
                **chart_layout(f"Annual {selected_metric} by Firm", selected_metric)
            )
            trend_chart.update_xaxes(dtick=1)
            trend_chart.update_yaxes(rangemode="tozero")
            st.plotly_chart(
                trend_chart,
                width="stretch",
                config={"displayModeBar": False},
            )
        else:
            st.info("Select at least one firm to view annual score trends.")

with pilot_tab:
    st.subheader("Six-Firm Proof-of-Concept Pilot")
    st.write(
        "This earlier pilot covers JPMorgan Chase, Bank of America, Capital One, "
        "Wells Fargo, Charles Schwab, and Principal Financial Group. Citigroup remains "
        "an individual-company benchmark and is not part of this six-firm index."
    )
    if pilot_sector_index_error:
        st.error(f"Could not display the pilot index: {pilot_sector_index_error}")
    elif pilot_sector_index:
        pilot_latest = pilot_sector_index[-1]
        pilot_metrics = st.columns(3)
        pilot_metrics[0].metric("Latest complete fiscal year", pilot_latest.fiscal_year)
        pilot_metrics[1].metric("Firms in pilot index", pilot_latest.n_firms)
        pilot_metrics[2].metric(
            "AI Use Score (equal / cap weighted)",
            f"{pilot_latest.ai_ew:.1f} / {pilot_latest.ai_cw:.1f}",
        )
        pilot_chart = go.Figure()
        for name, attribute, color in (
            ("Equal-weighted (AI-EW)", "ai_ew", CHART_PALETTE[0]),
            ("Market-cap-weighted (AI-CW)", "ai_cw", CHART_PALETTE[1]),
        ):
            pilot_chart.add_trace(
                go.Scatter(
                    name=name,
                    x=[row.fiscal_year for row in pilot_sector_index],
                    y=[getattr(row, attribute) for row in pilot_sector_index],
                    mode="lines+markers",
                    line={"color": color, "width": 3},
                    marker={"size": 8},
                    hovertemplate="%{x}: %{y:.1f}<extra>%{fullData.name}</extra>",
                )
            )
        pilot_chart.update_layout(
            **chart_layout("Six-Firm Pilot AI Use Score", "AI Use Score (0–100)")
        )
        pilot_chart.update_xaxes(dtick=1)
        pilot_chart.update_yaxes(rangemode="tozero")
        st.plotly_chart(
            pilot_chart,
            width="stretch",
            config={"displayModeBar": False},
        )
        render_table_download(
            key="download_pilot_sector_index_csv",
            label="Download pilot sector index (CSV)",
            data=sector_index_csv(pilot_sector_index),
            filename="ai_adoption_index_six_firm_pilot_index.csv",
            description="Download the complete-year six-firm pilot index.",
        )
        st.dataframe(sector_index_frame(pilot_sector_index), hide_index=True, width="stretch")

    st.markdown("#### Pilot company scores")
    if pilot_score_data_error:
        st.error(f"Could not display pilot company scores: {pilot_score_data_error}")
    elif pilot_score_data:
        pilot_years = sorted({score.fiscal_year for score in pilot_score_data})
        pilot_year = st.selectbox(
            "Fiscal year for pilot firms",
            pilot_years,
            index=pilot_years.index(2025) if 2025 in pilot_years else len(pilot_years) - 1,
        )
        pilot_rows = [
            {
                "Company": score.company,
                "Ticker": score.ticker,
                "Fiscal year": score.fiscal_year,
                "AI Use Score": score.ai_use_score,
                "Scenarios with use": ", ".join(
                    format_scenario_code(code) for code in score.scenarios_with_use
                ) or "None scored",
                "Readiness Score": score.readiness_score,
                "Talk Ratio (%)": score.talk_ratio_pct,
                "Substantive passages": score.substantive_ai_passages,
            }
            for score in pilot_score_data
            if score.fiscal_year == pilot_year
        ]
        render_table_download(
            key="download_pilot_company_scores_csv",
            label="Download pilot company scores (CSV)",
            data=company_scores_csv(pilot_score_data),
            filename="ai_adoption_index_six_firm_pilot_company_scores.csv",
            description="Download the complete-year pilot company scores.",
        )
        st.dataframe(pd.DataFrame(pilot_rows), hide_index=True, width="stretch")

with scoring_tab:
    st.subheader("How the Scores Are Calculated")
    st.markdown(
        "Company filing passages receive one of five evidence labels:\n\n"
        "| Evidence | Meaning | Points |\n"
        "| --- | --- | ---: |\n"
        "| **D2** | Specific AI use is described. | 3 |\n"
        "| **D1** | AI use is stated with few details. | 1 |\n"
        "| **P** | The company describes a plan to use AI. | 0.5 |\n"
        "| **N** | No evidence of the company’s own AI use, such as risk or regulation discussion. | 0 |\n"
        "| **X** | Not substantive AI evidence; excluded from scoring. | — |\n\n"
        "### Company AI Use Score\n\n"
        "For each firm and fiscal year, the score keeps the strongest evidence in each of "
        "11 AI use areas. Repeated mentions in an area do not add points. Enterprise-wide "
        "(ENT) evidence can contribute once. The points are divided by 33 (11 areas × 3) "
        "and multiplied by 100, with the result capped at 100. This measures what firms "
        "disclose in SEC filings, not verified firm-wide adoption.\n\n"
        "AI use in products a firm sells to clients counts as the firm’s own use. This "
        "means payment firms, exchanges, and brokers can score higher partly because of "
        "AI-enabled products they offer.\n\n"
        "### Sector Index\n\n"
        "The equal-weighted index (AI-EW) is the average of the included firms’ AI Use "
        "Scores. The market-cap-weighted index (AI-CW) weights each firm’s score by its "
        "public float reported in SEC filings, so firms with larger public floats have "
        "more influence."
    )

with about_tab:
    st.subheader("Data Sources and Limits")
    st.markdown(
        "- The company view uses reviewed scores from "
        "data/processed/sec/sp500_financials/agent_scores_reviewed.csv and includes every "
        "firm-year in sector_index_firms.csv. For a firm-year without detailed metrics, the "
        "AI Use Score is shown while other fields remain unavailable.\n"
        "- All 200 passages held for review in the 76-firm run were reviewed by people; other "
        "passages retain agent labels. Scores describe SEC disclosures, not verified firm-wide "
        "AI activity.\n"
        "- The sector index reads data/processed/sec/sp500_financials/sector_index.csv. It "
        "covers 76 S&P 500 Financials firms and uses public float from SEC filings for the "
        "market-cap-weighted series.\n"
        "- The separate six-firm pilot tab retains the earlier proof-of-concept index and "
        "company scores; Citigroup is an individual-company benchmark, not part of that index.\n"
        "- FY2026 is partial and is hidden from the score views. Missing firm-years remain "
        "unavailable rather than being filled with zero.\n"
        "- Scenario codes and names follow the frozen taxonomy. The score files do not contain "
        "evidence IDs or citations, so the dashboard does not provide passage-level drill-down "
        "(the Agent Demo tab shows three example passages).\n"
        "- A score of zero means no scored use was found in the available disclosures; it does "
        "not establish that a firm does not use AI. The 76-firm index covers the selected "
        "S&P 500 Financials sample, not every financial-services firm."
    )
    st.markdown("### Score Definitions")
    for metric, definition in SCORE_METRIC_HELP.items():
        st.markdown(f"**{metric}.** {definition}")

st.caption(
    "SEC disclosure scores · Human-checked and AI-draft labels · "
    "Not verified firm-wide adoption or investment advice"
)
