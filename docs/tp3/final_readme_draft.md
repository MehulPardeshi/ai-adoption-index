# Final README draft (TP3 project report, #166)

> **Status:** skeleton v0.1, Mehul, Nov 24. Each section names its owner. **Rewrite your section in place by Sun Nov 29**; Mehul swaps this into `README.md` on Tue Dec 1 (the current README's setup and commands move to a "For developers" section at the end). Starter text marked *(starter)* is a placeholder for the owner to replace. Course list of what the README needs: concept visuals, narrow scope, project details, What's next, Responsible AI, references with ≥1 recent research paper, authors with GitHub links and bios.

---

# AI Adoption Index: Financial Services

**How much do large U.S. financial firms actually *use* AI, as opposed to just *talking* about it?** We read every 10-K and 10-Q of the 76 S&P 500 Financials firms with an AI agent, had people check its work, and turned it into a yearly index on a [live dashboard](https://ai-adoption-index.streamlit.app).

**Headline (FY2025):** sector AI Use Score **8.9** (equal-weighted) / **10.2** (market-cap-weighted), up from 6.4 / 6.6 in FY2024. 65 of 76 firms disclose some AI use or plans; 11 disclose none.

<!-- Snehal: concept visual here (pipeline diagram: filings → agent → human check → score → dashboard) -->

## 1. The problem and our scope · owner: Yen-Chu
Our client, Julie Agnew (William & Mary; named with her permission), is writing a book chapter on AI in financial services and retirement. She needs to know which large financial firms **actually use AI** and where, not just which ones mention it. That's hard to see from the outside: press releases are marketing, and counting the word "AI" mostly counts risk warnings. In our first test run, only **1 in 8** AI passages in SEC filings described something the company actually does with AI.

So we built a repeatable, public-data measure of **disclosed AI use**: what each firm says, in its own SEC filings, that it does with AI, how specific it is, and in which part of the business.

- **Firms:** the **76 S&P 500 Financials**: banks, insurers, asset managers and brokers, payments and consumer finance, exchanges and data firms. We built and tested the method on 6 firms first (JPMorgan, Bank of America, Capital One, Wells Fargo, Schwab, Principal), with Citi as a benchmark, then scaled up.
- **Source:** SEC **10-K and 10-Q** filings, FY2024–2025: **606 filings** (152 10-Ks, 454 10-Qs), **2,353 AI passages**. All free and public, so anyone can rerun and check it.
- **Why 10-Qs too:** our scoring counts each business area once a year, so repeats across filings add nothing; but some firms put their most specific AI news only in a 10-Q (Citi's FY2025 score falls from 48 to 12 without them). The client approved this on Nov 23.
- **What a score is, and isn't:** it measures what a firm *discloses* about its own AI use. It isn't a measure of all AI inside the firm (well-known tools such as Bank of America's Erica don't appear in any filing), and it isn't investment advice.
- **Out of scope:** earnings-call transcripts (licensed through Bloomberg, so they can't feed a public index; team decision Nov 8, kept as future work), job postings, firms outside the S&P 500 Financials, and FY2026 (incomplete).

## 2. How it works · owner: Shu (agent), Yen-Chu (data + index)
*(starter)*
1. **Find (data):** for each firm, download every 10-K and 10-Q from SEC EDGAR for the period (SEC's public API, a declared User-Agent, no scraping of paid sites), then pull out every paragraph that mentions AI terms (artificial intelligence, machine learning, generative AI, LLM, chatbot and similar), with duplicates removed. Each passage keeps its company, filing, period and source link, so every score traces back to a sentence in a filing.
2. **Label:** an AI agent (DeepSeek, 7 custom tools) labels each passage with one of 11 business areas and a level: specific use (D2), general use (D1), plans, risk talk, or not about AI. It must quote the filing word for word.
3. **Guardrail:** labels under 0.70 confidence, or whose quote isn't found in the filing, go to a person (200 of 2,353).
4. **Score:** each area counts once a year at its highest level; the firm's AI Use Score = points ÷ 33 × 100.
5. **Index:** two yearly sector numbers from the same firm scores. **AI-EW** (equal-weighted) is the simple average: how a typical financial firm uses AI. **AI-CW** (cap-weighted) weights each firm by its **public float**, the market value held by outside investors that every 10-K reports on its cover page (as of the end of Q2). We take it from the same 10-K we score, so size and score come from the same year, through SEC's free XBRL API. A plausibility check flags any float under $1B or a year-over-year jump beyond ×0.4–×2.5; a hand-correction file fixes the rare filing error and is reapplied on every rerun (one so far: Ares Management's FY2025 cover page lists $0.33B, a typo; we use ×100 = $32.7B, marked as an estimate).
6. **Dashboard:** Streamlit, with firm drill-down, the method, and CSV downloads.

## 3. Results · owner: Yen-Chu (+ Snehal: chart)
<!-- Snehal: chart here (AI-EW and AI-CW, FY2024 → FY2025; or a bar of FY2025 scores by firm type) -->

| Fiscal year | Firms | AI-EW (equal-weighted) | AI-CW (cap-weighted) |
| --- | --- | --- | --- |
| FY2024 | 76 | 6.4 | 6.6 |
| **FY2025** | 76 | **8.9** | **10.2** |

- **Disclosed AI use is rising, from a low base.** Both indexes rose from FY2024 to FY2025 (AI-EW +39%, AI-CW +55%). A score of 100 would mean specific, real use in all 11 areas; the typical firm describes real use in a few areas, mostly in general terms.
- **Big firms aren't the leaders.** In FY2025 the cap-weighted index is higher only because **Visa** (45, 7.8% of total float) and **Mastercard** (27, 6.6%) score high and are large. The two largest firms, **Berkshire Hathaway** (0, 11.7%) and **JPMorgan** (3, 10.3%), describe little specific AI use in their filings.
- **Highest FY2025 scores:** Citi 48, Robinhood 48, Visa 45, FactSet 45, Nasdaq 38, Interactive Brokers 36.
- **By firm type (FY2025 average):** exchanges and data 16.1 · payments and consumer finance 14.2 · asset managers and brokers 10.5 · banks 6.9 · insurers 3.5. Insurers disclose the least: 7 of 24 score 0. Overall, 11 of 76 firms disclose no AI use or plans.
- **Talk ≠ use:** on the pilot, the AI word count from Dong et al. tracks talk (ρ 0.78) more than use (ρ 0.58). Counting mentions would have ranked Capital One, the firm with the most AI mentions and no specific use, near the top.
- **Data:** [`sector_index.csv`](../../data/processed/sec/sp500_financials/sector_index.csv) (one row per year) and [`sector_index_firms.csv`](../../data/processed/sec/sp500_financials/sector_index_firms.csv) (score, float and weight per firm), also downloadable on the dashboard.

## 4. Evaluation · owner: Mehul ✅
Full text: [evaluation_section.md](evaluation_section.md) (v0.4, with round 3). Short version: six checks, each with a bar set in advance; the one that matters most is **overclaims ≤ 5%**. The agent matched people on 81% of unseen passages with **0 overclaims**; scores reproduce exactly from a fresh copy; the guardrail stopped all 18 unsafe trick cases (2 got through without it); people decided all 200 held labels (on the first 195 they kept the agent's level 72% of the time).

## 5. Responsible AI · owner: Mehul ✅ (+ Logan: retention and attribution)
- **Full text:** [responsible_ai.md](responsible_ai.md) (v0.5). Short version: designed against overclaiming named companies; people check the AI at every scale; only public SEC text goes to the model; transcripts stay out; every score traces to a quoted sentence; no investment advice.
- **Data storage and retention:** Keep permitted raw documents in gitignored `data/raw/` on access-controlled team devices, not in GitHub. Retain permitted derived labels, scores and cited paraphrases in `data/processed/`; necessary SEC excerpts may remain in `data/interim/` with source links. The ethics memo proposes deleting raw copies within 30 days after final grading unless a documented reproducibility need and applicable permissions justify longer retention; this schedule remains subject to team adoption. Bloomberg copies follow the separate library-approved retention arrangement and remain in restricted CMU-only storage, with no public transcript text. The proposed deletion schedule applies to team-held copies, not data retained by the AI provider.

- **Attribution and citation:** Record each source's company, document type, reporting period, filing/publication date, source URL, passage locator and retrieval date. Preserve source notices and clearly distinguish direct quotations from paraphrases. Cite the original filing alongside retained SEC excerpts so readers can trace the evidence. Educational use or a short quotation alone does not establish permission to reuse other material. See the [ethics memo, §§4–5](../part1-sourcing/ethics_memo.md#4-data-storage-and-retention).

## 6. Research foundation · owner: Logan (+ Shu: Dong lines)
**Main paper**: Babina, T., Fedyk, A., He, A., & Hodson, J. (2024). Artificial intelligence, firm growth, and product innovation. Journal of Financial Economics, 151, 103745. [Paper and original abstract](https://doi.org/10.1016/j.jfineco.2023.103745)

**Abstract summary**: The authors measure firm-level AI investment using employees' AI skills. AI-investing firms show greater growth in sales, employment and market value, with evidence pointing to product innovation as the main channel. Results remain robust with an instrumental-variable strategy based on university AI talent supply; growth is concentrated among initially larger firms (pp. 1–3).
- **Motivation**: Their measurement problem also matters to our client: AI adoption is difficult to observe consistently across firms. We ask a narrower question—what financial firms disclose about their AI use—without estimating AI's effect on growth.
- **Method versus ours**: Their primary measure is the share of AI-skilled employees in Cognism résumés. Burning Glass job postings identify AI-related skills and provide a secondary hiring-demand measure (pp. 5–7). Our inputs are public SEC 10-K/10-Q passages, classified as specific use, general use, plans, talk, or non-AI.
- **How we build on it**: We carry the emphasis on measurable evidence into an agent-assisted filing workflow. This is a shift from workforce-data measurement to repeatable reading of disclosures, not a replication of their measure or a replacement for a purely manual method: their paper already uses algorithmic classification with manual validation.
- **What we add:** Filing-linked quotes, deterministic checks, human evaluation and review of flagged labels make our disclosure scores auditable. Public inputs and saved labels allow rescoring without new model calls; fresh AI labeling can incur API charges. Quote checks establish textual support, not actual deployment. Our equal- and public-float-weighted views describe different perspectives on the sector; neither tests the paper's growth result.

**Related work — [Evident AI Index](https://evidentinsights.com/ai-index/)**: The Evident AI Index assesses banks' AI maturity across Talent, Innovation, Leadership and Transparency using multiple public sources. Our narrower SEC-only measure tracks disclosed use, with human checks; the two rankings measure different constructs.

**How we differ from Dong et al. (Shu):** Dong, Doukas & Zhang (2026, SSRN working paper) score each firm's AI engagement by counting about 500 AI terms in the full 10-K text, which shows how much a firm talks about AI but not whether it uses it. We read each AI passage with an agent that decides whether it describes the firm's own use, a plan or just risk talk, and must quote the sentence it relied on. On our six pilot firms, their count tracks talk (ρ 0.78) more than our use score (ρ 0.58), a direction rather than a finding with six firms, and it is why Capital One, with the most AI mentions and no specific use, would rank near the top on a word count.

## 7. What's next · owner: Mehul (starter) → team
*(starter)*
- Show AI in products sold to clients as its own figure. Today it counts as the firm's own use (team decision, Nov 24), which lifts payment firms, exchanges and brokers; Visa alone is 7.8% of FY2025 float.
- Add retirement-plan recordkeepers outside the S&P 500 (the client's chapter focus) and FY2026 once complete.
- Add earnings-call transcripts if a licence allows public use.
- Grow the human answer key beyond 80 passages, especially for insurers and exchanges.
- Yearly refresh with the [skill folder](../../skills/ai-adoption-index/SKILL.md) (about an hour, under $1).

## 8. How we worked · owner: Mehul ✅
Full text: [how_we_worked.md](how_we_worked.md). Every task was an issue with one owner and a date on a public board; 127 reviewed pull requests from all five of us; every meeting filed in the repo.

## 9. Handoff · owner: Snehal + Shu
Live dashboard · this repo (and the public final-product repo, #190) · user guide (`docs/user_guide.md`, #142) · skill folder for the yearly refresh (#135).

## 10. References · owner: Logan
1. Babina, T., Fedyk, A., He, A., & Hodson, J. (2024). Artificial intelligence, firm growth, and product innovation. *Journal of Financial Economics, 151*, Article 103745. [https://doi.org/10.1016/j.jfineco.2023.103745](https://doi.org/10.1016/j.jfineco.2023.103745).

2. Dong, F., Doukas, J. A., & Zhang, R. (2026, January 9). *Artificial intelligence engagement, firm value, and risk transformation* [Working paper; not peer-reviewed]. SSRN. [https://doi.org/10.2139/ssrn.6051714](https://doi.org/10.2139/ssrn.6051714). Associated data: *AI intensity dataset* [Data set], [GitHub repository](https://github.com/FengDong-Elon/ai-intensity-dataset). Retrieved November 30, 2026.

3. Evident Insights. (2026). *Evident AI Index | Banks* (2026 edition; including methodology). Retrieved November 30, 2026, from [https://evidentinsights.com/ai-index/](https://evidentinsights.com/ai-index/).

4. U.S. Securities and Exchange Commission. (n.d.). *EDGAR* [Database of company filings, including Forms 10-K and 10-Q]. Retrieved November 30, 2026, from [https://www.sec.gov/edgar.shtml](https://www.sec.gov/edgar.shtml). Technical access reference: U.S. Securities and Exchange Commission. (2024, June 6). *EDGAR application programming interfaces (APIs)*. [API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

5. DeepSeek. (n.d.). *DeepSeek API documentation* [API documentation; project model alias: `deepseek-flash`]. Retrieved November 30, 2026, from [https://api-docs.deepseek.com/](https://api-docs.deepseek.com/).

6. Streamlit. (n.d.). *Streamlit documentation* [Software documentation]. Retrieved November 30, 2026, from [https://docs.streamlit.io/](https://docs.streamlit.io/).

## Authors · everyone: 2–3 lines + GitHub link
- **Mehul Pardeshi** ([@MehulPardeshi](https://github.com/MehulPardeshi)): project manager and Responsible AI + evaluation lead. Ran the client relationship with Snehal, designed the six evaluation checks and the human-review step, and kept the board, minutes and decisions in the repo.
- **Yen-Chu Chen** ([@teddy0-0y](https://github.com/teddy0-0y)): Master of Information Systems Management student at CMU Heinz College, with a background in cybersecurity and AI governance (EY, Calamos Investments). On this project she built the SEC filing dataset and the equal- and cap-weighted sector index.
- **Logan(Jialong) Mai** ([@MaiJialong](https://github.com/MaiJialong)): Master of Artificial Intelligence Systems Management at CMU Heinz College, with a background in computer science and AI product management. On this project, he contributed to AI ethics through data sourcing, retention, and attribution policies, and supported safety evaluation through human labeling, adjudication, and reproducibility checks.
- **Shu Pu** ([@seanpushu](https://github.com/seanpushu)): M.S. in Artificial Intelligence Systems Management (AIM) student at CMU Heinz College, with a background in LLM engineering from internships at China Telecom AI Technology. On this project he built the AI agent (DeepSeek, 7 custom tools and the quote-checking guardrail), ran it on all 76 S&P 500 Financials firms' 10-Ks and 10-Qs, and wrote the yearly refresh routine.
- **Snehal Paliwal** ([@snehalpaliwal](https://github.com/snehalpaliwal)): *(bio)*

CMU Heinz College, 95-891 Introduction to AI, Fall 2026 (Team 5). Faculty advisor: Dr. Tingting (Rachel) Chung. Client: Julie Agnew, William & Mary.
