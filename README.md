# AI Adoption Index: Financial Services

**A quarterly index of how financial services firms describe and use AI. It is built only from public, legally accessible sources (SEC 10-K/10-Q filings) and shown on an interactive dashboard.**

> Public repo. Julie Agnew gave permission on Oct 1, 2026 to name her and the book chapter ([minutes](meetings/2026-10-01-client.md)). No transcript text, licensed material, Zoom links or private emails go in this repo.

- **Course:** 95-891 Introduction to AI, CMU Heinz College, Fall 2026, Section C. Team 5 / Project 5. TA: Hengkai Zheng.
- **Client:** Julie Agnew, William & Mary. The dataset feeds a book chapter on **AI in retirement**, so retirement plan providers and recordkeepers are the primary sector.
- **Central caveat:** *mentioning* AI in a filing is not the same as *using* AI. Current scores use human-agreed labels for 80 of 277 passages; the rest retain AI-draft labels.

## 👋 Start here (everyone)
1. **What should I do?** See the pinned issue [#45 "Who does what"](https://github.com/MehulPardeshi/ai-adoption-index/issues/45) or [`memory/11-action-items.md`](memory/11-action-items.md). Each task is an issue on the [project board](https://github.com/users/MehulPardeshi/projects/1).
2. **What happened lately?** Read the newest file in [`meetings/`](meetings/). Or ask your AI tool: *"Read memory/09 and 11, and tell me what changed on main since <date>."*
3. **Using Claude Code, Cursor or Codex?** It reads [`CLAUDE.md`](CLAUDE.md) / [`AGENTS.md`](AGENTS.md) automatically. It turns on the team guardrails, keeps you off `main` and opens PRs for you. New to this? See [`ONBOARDING_FOR_NON_CODERS.md`](ONBOARDING_FOR_NON_CODERS.md).
4. **Changing something?** Make a branch `<yourname>/<topic>`, then open a pull request. Never push to `main`. Details: [`CONTRIBUTING.md`](CONTRIBUTING.md).

**🌐 Live dashboard:** https://ai-adoption-index.streamlit.app (redeploys automatically on every merge to `main`).

## Where we are (Nov 23, 2026)
| Milestone | Status |
|---|---|
| TP1: project scope | ✅ submitted Oct 2 |
| Categories (taxonomy) | ✅ frozen Oct 27 ([codebook](docs/part2-taxonomy/taxonomy.md)) |
| Labels: 80 passages × 3 raters, agreed labels for the 58 disagreements | ✅ Nov 7 |
| Agent (DeepSeek, 7 tools, guardrails) | ✅ runs end to end; round 2 scored against the agreed labels: 81% on unseen passages, 0 overclaims (#147); ✅ 76-firm S&P 500 Financials run with 10-Ks **and 10-Qs** (#168, #176): 606 filings, 2,353 passages, 200 held for a person (#170) |
| All 6 evaluation checks | ✅ done ([evaluation plan](docs/part3-metrics/evaluation_plan.md)) |
| Dashboard (Streamlit) | ✅ live at [ai-adoption-index.streamlit.app](https://ai-adoption-index.streamlit.app) (#30): 76-firm sector index and company scores, six-firm pilot in its own tab, scoring method, CSV downloads (#155, #156, #210); [user guide](docs/user_guide.md) (#202) |
| Sector index (equal- and market-cap-weighted) | ✅ 76-firm S&P 500 Financials index (#187, #134): FY2025 **8.9 equal-weighted / 10.2 cap-weighted**, FY2024 6.4 / 6.6; all 200 held labels decided by people (#170, #205); files in `data/processed/sec/sp500_financials/sector_index*.csv`, [run report](docs/part6-agent/sp500_financials_run.md); ✅ round 3 on the new firm types (#169): 2 overclaims in 40 (5%, [results](docs/part3-metrics/labeling_round_3/results_round3.md)); six-firm pilot (#146): FY2025 11.2 / 8.0 |
| Julie follow-up | ✅ Nov 10 ([minutes](meetings/2026-11-10-client.md)): broad headline agreed; 10-Q check done: team keeps the 10-Qs (Nov 19, #157; Julie approved Nov 23); data download ✅; ✅ method page on the dashboard (#156); proposed: handover Zoom with Julie Thu Dec 3, 10 am (#191, to confirm) |
| **TP2: progress report** | ✅ submitted Fri Nov 13 ([PDF](docs/tp2/TP2_progress_report_Team5.pdf), [text](docs/tp2/progress_report.md)) |
| **TP3: final presentation, paper discussion, SKILL.md, handover** | In-person poster prep + run-through Tue Dec 1, 10–11 am · **final Thu Dec 3** ([plan and split](docs/tp3/paper_discussion_plan.md); TP3 issues on the [board](https://github.com/users/MehulPardeshi/projects/1)) |

**Current scores (FY2025, human-agreed labels):** Citi 53 (benchmark), Capital One 20, Principal 18, Wells Fargo 11, JPMorgan 6, Schwab 6, Bank of America 6. All 80 human-checked passages complete. Ranking is stable when weights change (ρ 0.95–1.00). Sector index FY2025: 11.2 equal-weighted, 8.0 cap-weighted. See [check 4](docs/part3-metrics/check4_results.md).

## Setup (5 minutes)
```bash
git clone https://github.com/MehulPardeshi/ai-adoption-index.git
cd ai-adoption-index
git config core.hooksPath .githooks          # team guardrails (stops commits/pushes to main and out-of-date branches)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                          # only needed for the agent: add DEEPSEEK_API_KEY (ask Shu)
```

## Common commands (run from the repo root)
| I want to… | Command |
|---|---|
| Open the dashboard | `python3 -m streamlit run src/dashboard/app.py` |
| Run all tests (offline, no key) | `python3 -m unittest discover -s tests -t .` |
| Download SEC filings | `python3 -m src.edgar.download_sec_filings` |
| Run the agent on passages | `python3 -m src.agent.run_batch --tickers JPM,COF --year 2025 --forms 10-K` |
| Try the agent without a key | `AGENT_LLM_PROVIDER=mock python3 -m src.agent.run_batch --limit 20` |
| Ask the agent a question | `python3 -m src.agent.chat --trace "How does JPMorgan use AI in FY2025?"` |
| Rebuild the agreed labels | `python3 -m src.eval.make_consensus_labels` |
| Compare the agent with the agreed labels (check 3) | `python3 -m src.eval.check3_consensus` |
| Score companies | `python3 -m src.index.score_companies --labels docs/part3-metrics/adjudication/labels_v0_plus_consensus.csv --out data/processed/sec/company_scores_consensus.csv` |
| Sector index (AI-EW + AI-CW, #134) | `python3 -m src.index.sector_index` |
| S&P 500 Financials run (#133, #157): firm list → 10-Ks, 10-Qs + public float → labels → report | `python3 -m src.edgar.make_firm_list`, then `python3 -m src.edgar.download_sector --forms 10-K,10-Q`, then `python3 -m src.agent.run_batch --passages data/interim/sec/sp500_financials/ai_passages.csv --labels-out data/processed/sec/sp500_financials/agent_labels.csv --scores-out data/processed/sec/sp500_financials/agent_scores.csv --run-info-out data/processed/sec/sp500_financials/agent_run_info.json --workers 6`, then `python3 -m src.index.sector_run_report` |
| Apply people's decisions on held labels, then re-score (#170) | Fill `review_evidence`, `review_scenarios`, `reviewer` in `data/processed/sec/sp500_financials/review_queue.csv`, then `python3 -m src.index.apply_review` |
| Fix a wrong or missing public float (cover page) | add a row to `data/processed/sec/sp500_financials/public_float_corrections.csv`, then `python3 -m src.edgar.float_corrections` (the downloader also applies it on every run) |
| Pilot sample for the new firm types (labeling round 3) | `python3 -m src.eval.make_sector_pilot_sample`, then `python3 -m src.eval.make_labeling_workbook 3` |
| Check how robust the ranking is | `python3 -m src.eval.check4_sensitivity --labels docs/part3-metrics/adjudication/labels_v0_plus_consensus.csv` |

The full refresh routine (download → agent → human review → score → dashboard → check) is in the skill file [`skills/ai-adoption-index/SKILL.md`](skills/ai-adoption-index/SKILL.md). Agent details are in [`docs/part6-agent/agent_design.md`](docs/part6-agent/agent_design.md).

The dashboard reads reviewed company scores from `data/processed/sec/sp500_financials/agent_scores_reviewed.csv` and `sector_index_firms.csv`, with the sector series from `data/processed/sec/sp500_financials/sector_index.csv`. The Six-Firm Pilot tab retains the earlier pilot data. The dashboard hides partial FY2026, keeps unavailable details distinct from zero, and does not provide passage-level evidence drill-down.

## Where things live
| Folder | What's in it |
|---|---|
| [`memory/`](memory/) | Project memory for humans and AI tools. **Read [`09-decisions-log.md`](memory/09-decisions-log.md) first**, then `00`–`11`. |
| [`meetings/`](meetings/) | Minutes of every meeting. Give your AI tool a capture form or notes and it files them ([how](meetings/README.md)). |
| [`docs/part1-sourcing/`](docs/part1-sourcing/) | Data sources + ethics memo (Logan) |
| [`docs/part1.5-firm-universe/`](docs/part1.5-firm-universe/) | Which firms, by sector |
| [`docs/part2-taxonomy/`](docs/part2-taxonomy/) | The codebook: categories and scoring rules |
| [`docs/part3-metrics/`](docs/part3-metrics/) | Metrics, rater agreement, the 6 evaluation checks, red-team tests |
| [`docs/part4-index/`](docs/part4-index/) | Index method + refresh protocol |
| [`docs/part5-dashboard/`](docs/part5-dashboard/) | Dashboard spec |
| [`docs/part6-agent/`](docs/part6-agent/) | Agent design, runs, prompt tuning |
| [`docs/tp1/`](docs/tp1/) · [`docs/tp2/`](docs/tp2/) · [`docs/tp3/`](docs/tp3/) | Course submissions: scope, progress report + Julie prep, final (paper plan, Responsible AI) |
| [`docs/reviews/`](docs/reviews/) · [`docs/source-materials/`](docs/source-materials/) | Paper reviews; the client brief, syllabus and course instructions |
| [`skills/ai-adoption-index/`](skills/ai-adoption-index/) | SKILL.md (TP3 requirement): how anyone, or any AI tool, refreshes the index |
| [`src/`](src/) | Code: `edgar/` downloads, `agent/` the AI agent, `eval/` checks, `index/` scoring, `dashboard/` the app |
| [`data/processed/`](data/processed/) | Scores and labels the dashboard reads. `data/raw/` stays local (gitignored) |
| [`tests/`](tests/) | Offline tests (no API key needed) |
| [`team/`](team/) | One profile per teammate |

## Team and roles
| Member | Role | GitHub |
|---|---|---|
| Mehul Pardeshi | Project Manager + Responsible AI + Evaluation lead | @MehulPardeshi |
| Yen-Chu Chen | Dataset Builder (SEC data, sector index) | @teddy0-0y |
| Logan Mai | Market & User Researcher (ethics memo, research paper) | @MaiJialong |
| Shu Pu | AI Engineer / Solution Architect (agent) | @seanpushu |
| Snehal Paliwal | Dashboard Product Manager + client communication | @snehalpaliwal |

Roles confirmed Oct 1 ([`memory/01-team-and-roles.md`](memory/01-team-and-roles.md)).

## How we track work
- **Issues + [project board](https://github.com/users/MehulPardeshi/projects/1)**, grouped by milestone: "Sprint: Oct 18–Nov 13 (TP2)" and "TP3: Nov 14–Dec 3 (final)".
- **Shared spreadsheet:** owners and deadlines (source of truth, per the team contract). See [`docs/TASK_TRACKER.md`](docs/TASK_TRACKER.md).

## Grading
- **Client brief:** sourcing/ethics memo 10% · taxonomy + rater agreement 20% · metrics write-up 20% · backfilled dataset 20% · dashboard 20% · final presentation 10%.
- **Course:** TP1 (Oct 2), TP2 (Nov 13), final presentation (Dec 3), with agentic-AI technical requirements. See [`memory/08-deliverables-and-rubric.md`](memory/08-deliverables-and-rubric.md).
