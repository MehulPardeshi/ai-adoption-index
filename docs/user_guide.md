# Using the AI Adoption Index Dashboard

Open the [AI Adoption Index dashboard](https://ai-adoption-index.streamlit.app) to explore scores based on what financial firms report in SEC annual (10-K) and quarterly (10-Q) filings. The dashboard does not check whether firms use AI in practice.

## Choose a view

The dashboard has five tabs:

- **Sector Index** shows equal-weighted and market-cap-weighted AI Use Scores for the selected 76 S&P 500 Financials firms. FY2025 is 8.9 / 10.2; FY2024 is 6.4 / 6.6. This selected financial-services sample is not the whole sector.
- **Company Scores** shows every firm's annual score for FY2024 and FY2025, including scenario categories and additional metrics when detailed reviewed scores are available.
- **Six-Firm Pilot** keeps the earlier proof-of-concept index for JPMorgan Chase, Bank of America, Capital One, Wells Fargo, Charles Schwab, and Principal Financial Group. Citigroup appears in the pilot company scores as a benchmark, but is excluded from its index.
- **Scoring Method** explains the evidence labels and score calculations.
- **About the Data** describes the sources, review process, and limits.

In **Sector Index**, the question marks above the table explain its columns.

## Compare company scores

In **Company Scores**:

1. Choose a fiscal year. The table lists all 76 firms for that year.
2. Review AI Use Scores and any available scenario categories, readiness scores, talk ratios, and passage counts.
3. Select firms for the trend chart, then choose an **Annual trend metric**.
4. Select the question mark beside a metric name to read its definition.

Some firms have an AI Use Score but no detailed metric row. Those additional fields are shown as unavailable. A zero score means no scored use was found in the available disclosures; it does not prove the firm does not use AI.

## Understand the scores

Passages in company filings are assigned an evidence level. The levels used in scoring are:

| Level | What it means | Points |
|---|---|---:|
| D2 | The company describes a specific use of AI. | 3 |
| D1 | The company says it uses AI, but gives few details. | 1 |
| P | The company describes a plan to use AI. | 0.5 |
| N | The passage does not show the company's own AI use. It may discuss risks, regulation, or AI more generally. | 0 |
| X | The passage is not substantive AI evidence and is left out of scoring. | Not scored |

For each business area, scoring keeps the strongest evidence for that firm and year. The **AI Use Score** combines these results across areas and scales them to 0 to 100. Repeated mentions in one area do not automatically add points. The **Readiness Score** summarizes disclosures about AI governance, talent, and investment. **Talk Ratio (%)** is the share of substantive AI passages that do not show evidence of the company's own AI use. A higher Talk Ratio means more of those passages describe AI without showing the company's own use. It does not mean the company talks about AI more often overall.

Keep these points in mind when reading a score:

- In the 76-firm run, all 200 passages held for review were reviewed by people; other passages retain agent labels. The six-firm pilot uses a separate score set, with human-agreed labels for 80 of 277 passages.
- The dashboard hides incomplete fiscal years and does not show passage-level quotes or citations, so scores cannot be checked against individual passages from this page.
- These scores describe disclosures, not verified company-wide adoption or organizational readiness. They are not investment advice.

## Download the data

The download buttons are above their respective tables:

- **Download company scores (CSV)** saves scores for all 76 firms and complete fiscal years, regardless of the selected year or trend firms.
- **Download sector index (CSV)** saves annual 76-firm results, including both weighting methods, public float, and included firms.
- The **Six-Firm Pilot** tab has separate downloads for pilot company scores and the pilot sector index.

Open a CSV in a spreadsheet program if you want to sort, filter, or do your own calculations.

## Updating the index

The dashboard does not update itself when new filings are published. A yearly refresh is a manual process: collect new SEC filings, run the labeling workflow, review passages that need attention, recalculate the scores, and update the data used by the dashboard.

The [AI Adoption Index skill](../skills/ai-adoption-index/SKILL.md) contains the setup steps, commands, and checks for maintainers. It is a technical process, not a button in the dashboard. Follow the skill rather than editing score files by hand.
