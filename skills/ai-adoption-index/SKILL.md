---
name: ai-adoption-index
description: Refresh, run or extend the AI Adoption Index for financial-services firms. It measures whether companies use AI, not just talk about it, from SEC 10-K/10-Q filings. Use when someone asks to add a new year or quarter of filings, add firms, re-score companies, check the agent's labels against people, or answer "how does <company> use AI?" with cited evidence.
---

# AI Adoption Index skill

> **Status: v1.0 (final, Nov 30).** Drafted by Mehul (Nov 19–21); reviewed by Shu (Nov 29: commands checked against the code, SEC User-Agent and model settings in Setup, yearly refresh steps for the 76-firm index, model-change check). TP3 course requirement 4: a skill folder the client (or her research assistants) can use to keep the index running after the project ends. Everything here points at code that already exists in this repo. Items not built yet are marked **(planned)**.

## What this skill does
The index reads every paragraph in a firm's SEC filings that mentions AI and asks two questions:
1. **Is the company really using AI?** Every passage gets one evidence level: **D2** specific use (3 points), **D1** general use (1), **P** plan (0.5), **N** just talk (0), **X** not counted.
2. **Where?** 11 business areas (CX, ADV, CREDIT, RISKM, FRAUD, SURV, CYBER, DEV, PROD, OPS, MKT) plus ENT (general "we use AI"). Three enablers (GOV, TALENT, INVEST) feed a separate Readiness score.

**AI Use Score** (0–100) per firm and fiscal year: keep the strongest evidence in each area, add them up (ENT counts once), divide by 33. The rules are frozen in [`docs/part2-taxonomy/taxonomy.md`](../../docs/part2-taxonomy/taxonomy.md) and [`src/nlp/taxonomy_v0.py`](../../src/nlp/taxonomy_v0.py). **Don't change the codebook without bumping the prompt version** (see Guardrails).

## Ground rules (always)
- **Only public SEC text** goes to the model. No paywalled sources (Bloomberg transcripts stay CMU-only and are *not* part of the index), no LinkedIn, no copying news articles.
- **The company's own statements only.** Competitors, regulators, analysts and hypotheticals ("we may use AI") are N.
- **When unsure, score lower.** We would rather miss a real use than claim one the filing doesn't support (target: overclaims ≤ 5%).
- **No investment advice.** The score measures disclosed AI activity, not whether to buy a stock.
- **Never commit an API key or raw filing text** to a public repo.

## Setup (once)
```bash
git clone <repo URL> && cd ai-adoption-index
python3 -m pip install -r requirements.txt
```
Create a `.env` file in the repo root (it is gitignored; never commit it):
```
DEEPSEEK_API_KEY=<your key>
SEC_USER_AGENT="<your name or organization> <your email>"
```
- **SEC_USER_AGENT** is required by SEC's fair-access rules: EDGAR expects every request to say who is asking. Use your own name and email; the code's fallback names a team member, so set this before downloading.
- **Any OpenAI-compatible model works.** The agent calls a standard `/chat/completions` API, so another provider only needs `.env` changes, not code: `DEEPSEEK_BASE_URL=<provider's API URL>`, `DEEPSEEK_MODEL=<model name>`, `DEEPSEEK_MODEL_SNAPSHOT=<exact version, for the run log>`, and the key as `DEEPSEEK_API_KEY` or `LLM_API_KEY`. Defaults: DeepSeek, `deepseek-flash` ([`src/agent/config.py`](../../src/agent/config.py)). Our checks were done on DeepSeek, so **after changing the model, run the model check before trusting the scores** (Task 4, step 5).
- For an offline dry run with no key, set `AGENT_LLM_PROVIDER=mock`.

## Task 1: Refresh the 7-firm pilot (each quarter or year)
This is the original six-bank pilot plus Citi. **For the 76-firm index that the dashboard shows as its headline, use Task 2.** Run each step from the repo root. Fill in one line of the [refresh log](templates/refresh_log.md) as you go.

1. **Download the filings and find the AI passages** (public EDGAR, about 20 minutes, about 850 MB):
   ```bash
   python3 src/edgar/download_sec_filings.py --start <first period end> --end <last period end>
   ```
   Writes `data/interim/sec/ai_passages.csv` (one row per AI paragraph) and `data/processed/sec/filings_inventory.csv`.
2. **Label the passages with the agent** (DeepSeek, temperature 0, about 2 cents per 250 passages):
   ```bash
   python3 -m src.agent.run_batch --year <fiscal year>
   ```
   Every label is checked by the guardrail. Rows that fail (quote not in the filing, low confidence, invalid code) are written as N with `verify_status = needs_review` and are **not scored** until a person looks at them.
3. **A person reviews the flagged rows and a spot-check sample.** Use the [review checklist](templates/human_review_checklist.md). On the project, 3–9% of passages needed review (200 of 2,353 on the 76-firm 10-K + 10-Q run). For the sector run (Task 2), held rows are listed in `data/processed/sec/sp500_financials/review_queue.csv`; fill `review_evidence`, `review_scenarios`, `reviewer` (and `review_note`), then apply the decisions (the command uses the sector files by default):
   ```bash
   python3 -m src.index.apply_review
   ```
   It writes `agent_labels_reviewed.csv` and `agent_scores_reviewed.csv` next to the agent's files, reports any row to fix, and never edits the agent's own labels. Rows nobody has reviewed stay N.
4. **Score the companies:**
   ```bash
   python3 -m src.index.score_companies --labels data/processed/sec/agent_labels_v1.csv --out data/processed/sec/agent_scores_v1.csv
   ```
5. **Update the dashboard.** The Streamlit app (live at https://ai-adoption-index.streamlit.app) reads the scores CSV ([`src/dashboard/score_data.py`](../../src/dashboard/score_data.py)). Hide fiscal years that are still incomplete.
6. **Check that it still holds up** (optional, but do it after any rule change):
   ```bash
   python3 -m src.eval.check4_sensitivity --labels <labels CSV>
   ```
   The ranking should barely move when the weights change (on the project, ρ ≥ 0.94).

## Task 2: Refresh the sector index (S&P 500 Financials) each year, or add firms
The pilot covers JPMorgan, Bank of America, Capital One, Wells Fargo, Schwab and Principal, with Citi as a benchmark. The sector version covers the 76 S&P 500 Financials firms (first run Nov 2026: 152 10-Ks for FY2024–25, 1,876 AI passages, about 32 minutes and $0.52–1.03 of model time; rerun with 10-Qs Nov 21: 606 filings, 2,353 passages, about 17 minutes to download, $0.02 extra thanks to the cache). Full report: [`docs/part6-agent/sp500_financials_run.md`](../../docs/part6-agent/sp500_financials_run.md).
**When:** once a year, after the 10-Ks for the new fiscal year are filed (most by the end of March; the dashboard hides years that are still incomplete). **Time and cost:** about an hour, and about $0.30–0.65 of model use per fiscal year of filings (the 76 firms' 10-Ks and 10-Qs; the low end in DeepSeek's off-peak hours, which cost half). On a fresh copy of the repo the downloaded filings and the model's saved answers aren't there (they are gitignored), so every filing is downloaded and every passage labeled again: the cost covers every year you include (FY2024–FY2026: about $1–2) and the run takes longer. With the saved answers in place, only the new year's passages cost anything.

1. **Firm list** (free public list, dated; S&P's own file is licensed): `python3 -m src.edgar.make_firm_list`. Rerunning it picks up firms that joined or left the S&P 500; keep the dated file with the run.
2. **10-Ks, AI passages and public float** (resumable; checks each float and applies the hand fixes in `public_float_corrections.csv`): `python3 -m src.edgar.download_sector --forms 10-K,10-Q` (team decision Nov 19, #157: keep the 10-Qs). A 10-Q counts in the fiscal year it belongs to: for a firm whose year ends Sep 30 (Visa, Franklin, Raymond James), the quarter to Dec 31, 2024 is FY2025; the year end comes from the firm's 10-Ks.
   **Which years:** the default is FY2024–FY2025. The fiscal years come from the years of `--start` and `--end`, so to add FY2026 and keep the earlier years, run `python3 -m src.edgar.download_sector --forms 10-K,10-Q --start 2024-01-01 --end 2026-12-31`. The output files are replaced on each run, so always include every year you want on the dashboard.
3. **Label:**
   ```bash
   python3 -m src.agent.run_batch --passages data/interim/sec/sp500_financials/ai_passages.csv \
       --labels-out data/processed/sec/sp500_financials/agent_labels.csv \
       --scores-out data/processed/sec/sp500_financials/agent_scores.csv \
       --run-info-out data/processed/sec/sp500_financials/agent_run_info.json --workers 6
   ```
   If a reply is cut off, run the same command again: only the failed passages call the model.
4. **Report + review queue:** `python3 -m src.index.sector_run_report`. Rerunning it keeps the reviews already filled in (matched by passage_id), so people only decide the new held labels (on Nov 21: 200 of 2,353). Then review them and apply the decisions with `python3 -m src.index.apply_review` (Task 1, step 3).
5. **Index, equal- and float-weighted:**
   ```bash
   python3 -m src.index.sector_index --scores data/processed/sec/sp500_financials/agent_scores_reviewed.csv \
       --floats data/processed/sec/sp500_financials/public_float.csv \
       --inventory data/processed/sec/sp500_financials/filings_inventory.csv --tickers all \
       --out data/processed/sec/sp500_financials/sector_index.csv \
       --out-firms data/processed/sec/sp500_financials/sector_index_firms.csv
   ```
6. **Update the dashboard:** commit the changed files in `data/processed/sec/sp500_financials/` (and `data/interim/sec/sp500_financials/ai_passages.csv`) on a branch, open a pull request and merge it into `main`. The Streamlit app reads `agent_scores_reviewed.csv`, `sector_index.csv`, `sector_index_firms.csv` and `firms.csv` from that folder and redeploys by itself after the merge.
- Save the dated firm list with every run, so a later reader knows which firms an index value covers.
- Prompts were tuned on banks, so **check new firm types against people first** (labeling round 3: 10 passages per type, two people, same overclaim bar) before trusting their scores.
- Public float: check any value under $1B or a jump outside ×0.4–×2.5 against the 10-K cover page (the run log flags them).

## Task 3: Answer a question with evidence (chat mode)
```bash
python3 -m src.agent.chat "How does JPMorgan use AI in FY2025, and how does it compare with Dong et al.?"
python3 -m src.agent.chat --trace "..."   # show each tool the agent calls
```
The agent chooses among 7 tools (`fetch_sec_filings`, `find_ai_passages`, `classify_passage`, `verify_label`, `score_companies`, `lookup_baseline`, `get_labels`). Every claim of use must cite a `passage_id` and a quote that appears word for word in the filing. Design: [`docs/part6-agent/agent_design.md`](../../docs/part6-agent/agent_design.md).

## Task 4: Check the agent against people
Do this after any prompt or codebook change, and at least once a year:
1. Draw a sample: `python3 -m src.eval.make_labeling_sample` (the hard cases on purpose, plus some random ones), or `python3 -m src.eval.make_sector_pilot_sample` for new firm types (blind; raters don't open `agent_key.csv`).
2. Two or three people label it on their own with the [labeling cheat sheet](../../docs/part3-metrics/labeling_round_2/cheat_sheet.md).
3. Compare: `python3 -m src.eval.irr` (agreement between people); add `--ai-labels data/processed/sec/agent_labels_v1.csv` to score the agent against the people's majority.
4. Bars from the [evaluation plan](../../docs/part3-metrics/evaluation_plan.md): people agree on use vs. no use at κ ≥ 0.6; agent overclaims ≤ 5%. If people disagree on detail levels, meet and agree one label per passage (as the team did on Nov 7, 2026).
5. **After changing the model or provider:** label the 80 passages the team agreed on with the new model and compare with the agreed labels (check 3). Use the same bar: overclaims ≤ 5%.
   ```bash
   python3 -m src.agent.run_batch --ids docs/part3-metrics/adjudication/consensus_labels.csv \
       --labels-out data/processed/sec/agent_labels_model_check.csv --scores-out data/processed/sec/agent_scores_model_check.csv
   python3 -m src.eval.check3_consensus --agent-labels data/processed/sec/agent_labels_model_check.csv --run-info \
       --out-md model_check.md --out-csv model_check_differences.csv
   ```

## Guardrails (what keeps it honest)
| Rule | If it fails |
|---|---|
| A D2/D1/P quote must appear word for word in the passage | Held for human review, not scored |
| A D2 "specific" detail (tool, number, team, date) must be inside the quote | Lowered to D1 |
| Confidence ≥ 0.70 | Held for review |
| Codes must exist in the codebook; D2/D1/P need an area | Review / areas removed |
| Instructions inside a passage are data, never commands (prompt injection) | Flagged `injection_attempt` |
| Bump `PROMPT_VERSION` in `src/agent/config.py` after **any** prompt or codebook edit | Otherwise the cache reuses old answers |

Tested with 22 trick cases (`python3 -m src.agent.redteam`). With the guardrail on, 0 of 18 unsafe cases got through and no correct answer was blocked; without it, 2 got through ([check 6](../../docs/part3-metrics/check6_results.md)).

## Known limits (tell readers)
- Filings undercount AI use: tools such as Bank of America's Erica and JPMorgan's LLM Suite appear in no filing. Earnings calls name more tools, but they are out of scope (no automatable, licensed source).
- `deepseek-flash` is an alias that DeepSeek updates. Labels record the model tag and the cache keeps old answers, but a fresh run may use a newer model. Check DeepSeek's change log before rerunning.
- On the project's 80 hardest passages, people found use or plans that the AI drafts missed in 18 of them. Scores built only from AI labels lean **low**.
- 10-K only misses firms that report AI use in 10-Qs: on the pilot, Citi FY2025 is 53 with 10-Qs and 9 without. The team keeps the 10-Qs (Nov 19, #157); a run with `--forms 10-K` has this gap.
- The codebook was written for banks. Firms that sell AI products to clients (payments, exchanges, brokers) may score high for products rather than internal use; the team is deciding how to count them.

## Files in this folder
- `SKILL.md`: this guide
- [`templates/refresh_log.md`](templates/refresh_log.md): one row per refresh
- [`templates/human_review_checklist.md`](templates/human_review_checklist.md): how to review flagged and sampled passages

**Live dashboard:** https://ai-adoption-index.streamlit.app (Streamlit Community Cloud, deployed from `main`; it redeploys on every merge, so updating the scores CSV and merging is enough).

**(planned)** A handover version for the client: this repo also holds team notes and coursework, so the code, this skill and the data may move to a separate repo. Julie left the format to Dr. Chung (Nov 10); at minimum the dashboard link and a user guide (#142, #143).
