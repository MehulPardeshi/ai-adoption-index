# AI Adoption Index: Financial Services

**How much do large U.S. financial firms actually *use* AI, as opposed to just *talking* about it?** We read every 10-K and 10-Q of the 76 S&P 500 Financials firms with an AI agent, had people check its work, and turned it into a yearly index on a [live dashboard](https://ai-adoption-index.streamlit.app).

**Quick links:** [live dashboard + Agent Demo tab](https://ai-adoption-index.streamlit.app) · [demo code](src/agent/demo.py) · [agent demo video](docs/part6-agent/agent_demo.mp4) · [project board](https://github.com/users/MehulPardeshi/projects/1) · [where each course requirement is met](#technical-requirements)

**Headline (FY2025):** sector AI Use Score **8.9** (equal-weighted) / **10.2** (market-cap-weighted), up from 6.4 / 6.6 in FY2024. 65 of 76 firms disclose some AI use or plans; 11 disclose none.

```mermaid
flowchart LR
  A[SEC 10-K and 10-Q filings<br/>76 firms, FY2024–25] --> B[Extract AI passages<br/>2,353]
  B --> C[AI agent labels each passage<br/>level + business area + quote]
  C --> D{Guardrails:<br/>quote found? confident?}
  D -- yes --> F[Score each firm<br/>points ÷ 33 × 100]
  D -- no --> E[A person decides<br/>200 of 2,353]
  E --> F
  F --> G[Sector index<br/>equal- and cap-weighted]
  G --> H[Live dashboard]
```

## 1. The problem and our scope
Our client, Julie Agnew (William & Mary; named with her permission), is writing a book chapter on AI in financial services and retirement. She needs to know which large financial firms **actually use AI** and where, not just which ones mention it. That's hard to see from the outside: press releases are marketing, and counting the word "AI" mostly counts risk warnings. In our first test run, only **1 in 8** AI passages in SEC filings described something the company actually does with AI.

So we built a repeatable, public-data measure of **disclosed AI use**: what each firm says, in its own SEC filings, that it does with AI, how specific it is, and in which part of the business.

- **Firms:** the **76 S&P 500 Financials**: banks, insurers, asset managers and brokers, payments and consumer finance, exchanges and data firms. We built and tested the method on 6 firms first (JPMorgan, Bank of America, Capital One, Wells Fargo, Schwab, Principal), with Citi as a benchmark, then scaled up.
- **Source:** SEC **10-K and 10-Q** filings, FY2024–2025: **606 filings** (152 10-Ks, 454 10-Qs), **2,353 AI passages**. All free and public, so anyone can rerun and check it.
- **Why 10-Qs too:** our scoring counts each business area once a year, so repeats across filings add nothing; but some firms put their most specific AI news only in a 10-Q (Citi's FY2025 score falls from 48 to 12 without them). The client approved this on Nov 23.
- **What a score is, and isn't:** it measures what a firm *discloses* about its own AI use. It isn't a measure of all AI inside the firm (well-known tools such as Bank of America's Erica don't appear in any filing), and it isn't investment advice.
- **Out of scope:** earnings-call transcripts (licensed through Bloomberg, so they can't feed a public index; team decision Nov 8, kept as future work), job postings, firms outside the S&P 500 Financials, and FY2026 (incomplete).

## 2. How it works
1. **Find (data):** for each firm, download every 10-K and 10-Q from SEC EDGAR for the period (SEC's public API, a declared User-Agent, no scraping of paid sites), then pull out every paragraph that mentions AI terms (artificial intelligence, machine learning, generative AI, LLM, chatbot and similar), with duplicates removed. Each passage keeps its company, filing, period and source link, so every score traces back to a sentence in a filing.
2. **Label:** an AI agent (DeepSeek, 7 custom tools) labels each passage with one of 11 business areas and a level: specific use (D2), general use (D1), plans, risk talk, or not about AI. It must quote the filing word for word.
3. **Guardrail:** labels under 0.70 confidence, or whose quote isn't found in the filing, go to a person (200 of 2,353).
4. **Score:** each area counts once a year at its highest level; the firm's AI Use Score = points ÷ 33 × 100.
5. **Index:** two yearly sector numbers from the same firm scores. **AI-EW** (equal-weighted) is the simple average: how a typical financial firm uses AI. **AI-CW** (cap-weighted) weights each firm by its **public float**, the market value held by outside investors that every 10-K reports on its cover page (as of the end of Q2). We take it from the same 10-K we score, so size and score come from the same year, through SEC's free XBRL API. A plausibility check flags any float under $1B or a year-over-year jump beyond ×0.4–×2.5; a hand-correction file fixes the rare filing error and is reapplied on every rerun (one so far: Ares Management's FY2025 cover page lists $0.33B, a typo; we use ×100 = $32.7B, marked as an estimate).
6. **Dashboard:** Streamlit, with firm drill-down, an Agent Demo tab, the method, and CSV downloads.

### Technical requirements
| # | Requirement | Where we meet it |
|---|---|---|
| 1 | Agentic workflow | Two modes share the same tools. **Batch:** find → label → check → person → score, for all 2,353 passages. **Chat:** the model plans which tools to call and answers with cited quotes ([`chat.py`](src/agent/chat.py), [design](docs/part6-agent/agent_design.md)). Replayed in the dashboard's **Agent Demo** tab |
| 2 | Pretrained model | DeepSeek (`deepseek-flash`, temperature 0), used as is, with no training of our own ([`llm.py`](src/agent/llm.py)) |
| 3 | At least five custom tools with docstrings for the LLM | Seven, in [`tools.py`](src/agent/tools.py): `fetch_sec_filings`, `find_ai_passages`, `classify_passage`, `verify_label`, `score_companies`, `lookup_baseline`, `get_labels` |
| 4 | Skill folder | [`skills/ai-adoption-index/`](skills/ai-adoption-index/SKILL.md): the yearly refresh, with templates |
| 5 | Evaluation methods | Six checks with bars set in advance ([section 4](#4-evaluation), [full text](docs/tp3/evaluation_section.md)) |
| 6 | Data protection or simulation | No client data and no simulated data in the results: only public SEC filings ([responsible AI, section 5](docs/tp3/responsible_ai.md)) |
| 7 | Safety guardrails | `verify_label`, plain rules with no AI: the quote must be in the filing word for word, "specific" claims must name something specific, and low confidence goes to a person ([`verify.py`](src/agent/verify.py)) |
| 8 | With vs. without guardrails | 18 unsafe trick cases: **2** got through without guardrails, **0** with them ([results](docs/part3-metrics/check6_results.md)). Try the "Tamper" switch in the Agent Demo tab |

## 3. Results
![Sector AI Use Score FY2024 vs FY2025, and FY2025 average by firm type](docs/img/sector_index_fy2024_fy2025.png)

| Fiscal year | Firms | AI-EW (equal-weighted) | AI-CW (cap-weighted) |
| --- | --- | --- | --- |
| FY2024 | 76 | 6.4 | 6.6 |
| **FY2025** | 76 | **8.9** | **10.2** |

- **Disclosed AI use is rising, from a low base.** Both indexes rose from FY2024 to FY2025 (AI-EW +39%, AI-CW +55%). A score of 100 would mean specific, real use in all 11 areas; the typical firm describes real use in a few areas, mostly in general terms.
- **Big firms aren't the leaders.** In FY2025 the cap-weighted index is higher only because **Visa** (45, 7.8% of total float) and **Mastercard** (27, 6.6%) score high and are large. The two largest firms, **Berkshire Hathaway** (0, 11.7%) and **JPMorgan** (3, 10.3%), describe little specific AI use in their filings.
- **Highest FY2025 scores:** Citi 48, Robinhood 48, Visa 45, FactSet 45, Nasdaq 38, Interactive Brokers 36.
- **By firm type (FY2025 average):** exchanges and data 16.1 · payments and consumer finance 14.2 · asset managers and brokers 10.5 · banks 6.9 · insurers 3.5. Insurers disclose the least: 7 of 24 score 0. Overall, 11 of 76 firms disclose no AI use or plans.
- **Talk ≠ use:** on the pilot, the AI word count from Dong et al. tracks talk (ρ 0.78) more than use (ρ 0.58). Counting mentions would have ranked Capital One, the firm with the most AI mentions and no specific use, near the top.
- **Data:** [`sector_index.csv`](data/processed/sec/sp500_financials/sector_index.csv) (one row per year) and [`sector_index_firms.csv`](data/processed/sec/sp500_financials/sector_index_firms.csv) (score, float and weight per firm), also downloadable on the dashboard.

## 4. Evaluation
Full text: [evaluation_section.md](docs/tp3/evaluation_section.md) . Short version: six checks, each with a bar set in advance; the one that matters most is **overclaims ≤ 5%**. The agent matched people on 81% of unseen passages with **0 overclaims**; scores reproduce exactly from a fresh copy; the guardrail stopped all 18 unsafe trick cases (2 got through without it); people decided all 200 held labels (on the first 195 they kept the agent's level 72% of the time).

## 5. Responsible AI
- **Full text:** [responsible_ai.md](docs/tp3/responsible_ai.md). Short version: designed against overclaiming named companies; people check the AI at every scale; only public SEC text goes to the model; transcripts stay out; every score traces to a quoted sentence; no investment advice.
- **Data storage and retention:** Keep permitted raw documents in gitignored `data/raw/` on access-controlled team devices, not in GitHub. Retain permitted derived labels, scores and cited paraphrases in `data/processed/`; necessary SEC excerpts may remain in `data/interim/` with source links. The ethics memo proposes deleting raw copies within 30 days after final grading unless a documented reproducibility need and applicable permissions justify longer retention; this schedule remains subject to team adoption. Bloomberg copies follow the separate library-approved retention arrangement and remain in restricted CMU-only storage, with no public transcript text. The proposed deletion schedule applies to team-held copies, not data retained by the AI provider.

- **Attribution and citation:** Record each source's company, document type, reporting period, filing/publication date, source URL, passage locator and retrieval date. Preserve source notices and clearly distinguish direct quotations from paraphrases. Cite the original filing alongside retained SEC excerpts so readers can trace the evidence. Educational use or a short quotation alone does not establish permission to reuse other material. See the [ethics memo, §§4–5](docs/part1-sourcing/ethics_memo.md#4-data-storage-and-retention).

## 6. Research foundation
**Main paper**: Babina, T., Fedyk, A., He, A., & Hodson, J. (2024). Artificial intelligence, firm growth, and product innovation. Journal of Financial Economics, 151, 103745. [Paper and original abstract](https://doi.org/10.1016/j.jfineco.2023.103745)

**Abstract summary**: The authors measure firm-level AI investment using employees' AI skills. AI-investing firms show greater growth in sales, employment and market value, with evidence pointing to product innovation as the main channel. Results remain robust with an instrumental-variable strategy based on university AI talent supply; growth is concentrated among initially larger firms (pp. 1–3).
- **Motivation**: Their measurement problem also matters to our client: AI adoption is difficult to observe consistently across firms. We ask a narrower question—what financial firms disclose about their AI use—without estimating AI's effect on growth.
- **Method versus ours**: Their primary measure is the share of AI-skilled employees in Cognism résumés. Burning Glass job postings identify AI-related skills and provide a secondary hiring-demand measure (pp. 5–7). Our inputs are public SEC 10-K/10-Q passages, classified as specific use, general use, plans, talk, or non-AI.
- **How we build on it**: We carry the emphasis on measurable evidence into an agent-assisted filing workflow. This is a shift from workforce-data measurement to repeatable reading of disclosures, not a replication of their measure or a replacement for a purely manual method: their paper already uses algorithmic classification with manual validation.
- **What we add:** Filing-linked quotes, deterministic checks, human evaluation and review of flagged labels make our disclosure scores auditable. Public inputs and saved labels allow rescoring without new model calls; fresh AI labeling can incur API charges. Quote checks establish textual support, not actual deployment. Our equal- and public-float-weighted views describe different perspectives on the sector; neither tests the paper's growth result.

**Related work — [Evident AI Index](https://evidentinsights.com/ai-index/)**: The Evident AI Index assesses banks' AI maturity across Talent, Innovation, Leadership and Transparency using multiple public sources. Our narrower SEC-only measure tracks disclosed use, with human checks; the two rankings measure different constructs.

**How we differ from Dong et al.:** Dong, Doukas & Zhang (2026, SSRN working paper) score each firm's AI engagement by counting about 500 AI terms in the full 10-K text, which shows how much a firm talks about AI but not whether it uses it. We read each AI passage with an agent that decides whether it describes the firm's own use, a plan or just risk talk, and must quote the sentence it relied on. On our six pilot firms, their count tracks talk (ρ 0.78) more than our use score (ρ 0.58), a direction rather than a finding with six firms, and it is why Capital One, with the most AI mentions and no specific use, would rank near the top on a word count.

## 7. What's next
- Show AI in products sold to clients as its own figure. Today it counts as the firm's own use (team decision, Nov 24), which lifts payment firms, exchanges and brokers; Visa alone is 7.8% of FY2025 float.
- Add retirement-plan recordkeepers outside the S&P 500 (the client's chapter focus) and FY2026 once complete.
- Add earnings-call transcripts if a licence allows public use.
- Grow the human answer key beyond 80 passages, especially for insurers and exchanges.
- Yearly refresh with the [skill folder](skills/ai-adoption-index/SKILL.md) (about an hour, under $1).

## 8. How we worked
Full text: [how_we_worked.md](docs/tp3/how_we_worked.md). Tasks were issues on a [public project board](https://github.com/users/MehulPardeshi/projects/1); over 150 merged pull requests from all five of us; every meeting and decision filed in the repo.

## 9. Handoff
- **Live dashboard:** [ai-adoption-index.streamlit.app](https://ai-adoption-index.streamlit.app): sector index, every firm's score by business area, the scoring method, and CSV downloads. How to read it: [user guide](docs/user_guide.md).
- **Yearly refresh:** the [skill file](skills/ai-adoption-index/SKILL.md) walks a research assistant, or an AI coding assistant, through download → agent → human review → score → dashboard. About an hour and under $1 of model use per new year, plus a person reviewing the passages the agent wasn't sure about.
- **Agent demo:** the dashboard's Agent Demo tab, the [video](docs/part6-agent/agent_demo.mp4), or `python3 -m src.agent.demo --saved` replays one passage → label → score → index offline, with no API key.
- **Code and data:** this repository; setup and commands are under [For developers](#for-developers).

## 10. References
1. Babina, T., Fedyk, A., He, A., & Hodson, J. (2024). Artificial intelligence, firm growth, and product innovation. *Journal of Financial Economics, 151*, Article 103745. [https://doi.org/10.1016/j.jfineco.2023.103745](https://doi.org/10.1016/j.jfineco.2023.103745).

2. Dong, F., Doukas, J. A., & Zhang, R. (2026, January 9). *Artificial intelligence engagement, firm value, and risk transformation* [Working paper; not peer-reviewed]. SSRN. [https://doi.org/10.2139/ssrn.6051714](https://doi.org/10.2139/ssrn.6051714). Associated data: *AI intensity dataset* [Data set], [GitHub repository](https://github.com/FengDong-Elon/ai-intensity-dataset). Retrieved November 30, 2026.

3. Evident Insights. (2026). *Evident AI Index | Banks* (2026 edition; including methodology). Retrieved November 30, 2026, from [https://evidentinsights.com/ai-index/](https://evidentinsights.com/ai-index/).

4. U.S. Securities and Exchange Commission. (n.d.). *EDGAR* [Database of company filings, including Forms 10-K and 10-Q]. Retrieved November 30, 2026, from [https://www.sec.gov/edgar.shtml](https://www.sec.gov/edgar.shtml). Technical access reference: U.S. Securities and Exchange Commission. (2024, June 6). *EDGAR application programming interfaces (APIs)*. [API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

5. DeepSeek. (n.d.). *DeepSeek API documentation* [API documentation; project model alias: `deepseek-flash`]. Retrieved November 30, 2026, from [https://api-docs.deepseek.com/](https://api-docs.deepseek.com/).

6. Streamlit. (n.d.). *Streamlit documentation* [Software documentation]. Retrieved November 30, 2026, from [https://docs.streamlit.io/](https://docs.streamlit.io/).

## Authors
- **Mehul Pardeshi** ([@MehulPardeshi](https://github.com/MehulPardeshi)): project manager and Responsible AI + evaluation lead. Ran the client relationship with Snehal, designed the six evaluation checks and the human-review step, and kept the board, minutes and decisions in the repo.
- **Yen-Chu Chen** ([@teddy0-0y](https://github.com/teddy0-0y)): Master of Information Systems Management student at CMU Heinz College, with a background in cybersecurity and AI governance (EY, Calamos Investments). On this project she built the SEC filing dataset and the equal- and cap-weighted sector index.
- **Logan(Jialong) Mai** ([@MaiJialong](https://github.com/MaiJialong)): Master of Artificial Intelligence Systems Management at CMU Heinz College, with a background in computer science and AI product management. On this project, he contributed to AI ethics through data sourcing, retention, and attribution policies, and supported safety evaluation through human labeling, adjudication, and reproducibility checks.
- **Shu Pu** ([@seanpushu](https://github.com/seanpushu)): M.S. in Artificial Intelligence Systems Management (AIM) student at CMU Heinz College, with a background in LLM engineering from internships at China Telecom AI Technology. On this project he built the AI agent (DeepSeek, 7 custom tools and the quote-checking guardrail), ran it on all 76 S&P 500 Financials firms' 10-Ks and 10-Qs, and wrote the yearly refresh routine.
- **Snehal Paliwal** ([@snehalpaliwal](https://github.com/snehalpaliwal)): Master of Information Systems Management concentrating in AI Management at CMU Heinz College, with a background in AI product prototyping. Led client communication and scheduling, developed the dashboard interface and features connecting to the data, and supported evaluation through labeling.

**Use of generative AI.** DeepSeek's model labels the filing passages inside our agent (that is the product). The team also used AI assistants, mainly Claude Code, plus OpenAI Codex and GitHub Copilot, to write and check code, draft documents (including parts of this README), file meeting notes, update the board, and check and merge many of the pull requests. Team rule: human rater labels come from people, never from AI. The team is responsible for everything here.

CMU Heinz College, 95-891 Introduction to AI, Fall 2026 (Team 5). Faculty advisor: Dr. Tingting (Rachel) Chung. Client: Julie Agnew, William & Mary.

> Public repo. Julie Agnew gave permission on Oct 1, 2026 to name her and the book chapter. No transcript text, licensed material, Zoom links or private emails go in this repo.

---

## For developers
### Setup (5 minutes)
```bash
git clone https://github.com/MehulPardeshi/ai-adoption-index.git
cd ai-adoption-index
git config core.hooksPath .githooks          # team guardrails (stops commits/pushes to main and out-of-date branches)
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                          # only needed for the agent: add DEEPSEEK_API_KEY
```

### Common commands (run from the repo root)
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

The dashboard reads reviewed company scores from `data/processed/sec/sp500_financials/agent_scores_reviewed.csv` and `sector_index_firms.csv`, with the sector series from `data/processed/sec/sp500_financials/sector_index.csv`. The Agent Demo tab replays recorded model choices and runs the no-model tools and the guardrail live, with no API key. The Six-Firm Pilot tab retains the earlier pilot data. The dashboard hides partial FY2026, keeps unavailable details distinct from zero, and does not provide passage-level evidence drill-down beyond the Agent Demo tab's three examples.

### Where things live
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

### Working on this repo (team)
1. **What should I do?** See the pinned issue [#45 "Who does what"](https://github.com/MehulPardeshi/ai-adoption-index/issues/45) or [`memory/11-action-items.md`](memory/11-action-items.md). Each task is an issue on the [project board](https://github.com/users/MehulPardeshi/projects/1).
2. **What happened lately?** Read the newest file in [`meetings/`](meetings/). Or ask your AI tool: *"Read memory/09 and 11, and tell me what changed on main since <date>."*
3. **Using Claude Code, Cursor or Codex?** It reads [`CLAUDE.md`](CLAUDE.md) / [`AGENTS.md`](AGENTS.md) automatically. It turns on the team guardrails, keeps you off `main` and opens PRs for you. New to this? See [`ONBOARDING_FOR_NON_CODERS.md`](ONBOARDING_FOR_NON_CODERS.md).
4. **Changing something?** Make a branch `<yourname>/<topic>`, then open a pull request. Never push to `main`. Details: [`CONTRIBUTING.md`](CONTRIBUTING.md).

**🌐 Live dashboard:** https://ai-adoption-index.streamlit.app (redeploys automatically on every merge to `main`).
