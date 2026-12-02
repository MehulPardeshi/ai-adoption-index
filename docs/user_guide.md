# Using the AI Adoption Index Dashboard

Open the [AI Adoption Index dashboard](https://ai-adoption-index.streamlit.app) to explore scores based on what financial firms report in SEC annual (10-K) and quarterly (10-Q) filings. The dashboard does not check whether firms use AI in practice.

## Choose a view

The dashboard has six tabs:

- **Sector Index** shows equal-weighted and market-cap-weighted AI Use Scores for the selected 76 S&P 500 Financials firms. FY2025 is 8.9 / 10.2; FY2024 is 6.4 / 6.6. This selected financial-services sample is not the whole sector.
- **Company Scores** shows every firm's annual score for FY2024 and FY2025, including scenario categories and additional metrics when detailed reviewed scores are available.
- **Agent Demo** replays the AI agent step by step: how it planned a question, and how one filing passage becomes a score. The model's choices are recorded; the guardrail and the other tools run live. No login or key is needed.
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

### Who, when, and what it costs
- **Who:** someone comfortable running Python commands, such as a research assistant. An AI coding assistant (for example Claude Code) can also follow the skill step by step. You don't need to run anything yourself to use the dashboard.
- **When:** once a year, after the new fiscal year's 10-Ks are filed (most by the end of March).
- **Time and cost:** about an hour or more of mostly unattended computer time and about $1–2 of AI model use for three years of filings (less in the model's off-peak hours, and less when the previous run's saved answers are kept). A person then reviews the passages the AI wasn't sure about: in 2026 that was 200 of 2,353 passages, a few hours of reading. Next year mostly the new passages need a person, because decisions already made are kept.

### What the person running it needs
- A copy of the GitHub repository and Python 3.10 or later.
- **Their own AI model API key.** We don't hand over a key. The default model is DeepSeek, but any provider with an OpenAI-compatible API works by changing three settings in a private `.env` file (API address, model name, key); no code changes. If you switch models, run the model check in the skill (Task 4, step 5) first, because our accuracy checks were done on DeepSeek.
- **An SEC User-Agent:** their own name and email, which SEC asks every automated download to include.

### The steps, in short
Task 2 of the skill has the exact commands:
1. Update the firm list (the S&P 500 Financials members change over time).
2. Download the 10-Ks and 10-Qs for every year you want on the dashboard, for example FY2024 to FY2026.
3. Let the AI agent label the passages about AI.
4. Review the passages the agent held back, and apply the decisions.
5. Recalculate the sector index.
6. Merge the updated files into the repository's `main` branch. The dashboard refreshes itself after the merge; nothing else needs to be deployed.
