# Poster pitch + Q&A sheet (Dec 3 poster session)

> **Status:** v0.3, Nov 30 (cost answer made exact after Shu's #222); v0.2 Nov 30, after the Nov 29 meeting ([minutes](../../meetings/2026-11-29-internal.md)): every question now has an owner. **Before Tue Dec 1, 10 am:** read your rows below, fix anything wrong (PR or WhatsApp to Mehul), and practice the 60-second pitch out loud once. We go through it together at the run-through. Every number comes from main as of Nov 30.

**Poster headline (agreed Nov 29, option A):** "Financial firms talk about AI a lot; few say how they use it."

## Who answers what (Dec 3)
Everyone gives the short answers; the owner takes the follow-up if a visitor digs deeper.

| Person | Poster panel | Your questions below |
|---|---|---|
| **Yen-Chu** | Data and Scope · How the Scoring Works | Why 10-Qs too · Cap- vs equal-weighted · Berkshire scores 0 · Which firm types lead |
| **Shu** | Agent Workflow (+ live agent demo) | What the agent does · Cost to rerun |
| **Logan** | Research (question + paper connection) | Difference from the research · Why not earnings calls or job postings |
| **Snehal** | Overall design (+ live dashboard) | Can I use the dashboard myself · Dashboard tour |
| **Mehul** | Responsible AI · Evaluation | Is the AI right · Why not count mentions · Client-product AI · What's private or risky |
| **Anyone** | Results · Interpretation | What would you do next |

## The 60-second pitch (anyone can give it)

> Lots of banks and insurers *mention* AI. Our client, Julie Agnew, is writing a book chapter and needs to know which financial firms *actually use* it, and where.
>
> We read every 10-K and 10-Q that the 76 S&P 500 Financials firms filed for 2024 and 2025: 606 filings, 2,353 passages about AI. An AI agent labels each passage. Does it describe real use, a plan, or just risk talk? Which part of the business? It has to quote the sentence it relied on. When it's unsure, a person decides.
>
> The headline: only about **1 in 4** AI passages describes the company's own AI use, and only about **1 in 13** says anything specific. The sector score rose from **6.4 to 8.9** out of 100 in a year: rising, from a low base.
>
> The biggest firms aren't the leaders. Robinhood, Citi, Visa and FactSet are; Berkshire and JPMorgan say very little specific. *(point at the dashboard)* Everything is live here, and Julie can rerun it every year in about an hour for under a dollar.

**Short version (15 seconds):** "We measure how much big financial firms actually *use* AI, not just talk about it, from their SEC filings. An AI agent reads them, and people check its work. Only about 1 in 4 AI passages describes real use, and 1 in 13 is specific."

## Q&A: likely questions, short answers

Panel owner = who takes the follow-up if it goes deep. Everyone should be able to give the short answer.

| Question | Short answer | Owner |
|---|---|---|
| **How do you know the AI is right?** | We checked it against labels people agreed on. On 48 passages it had never seen, it matched 81% exactly and never claimed use that wasn't there. On new firm types (insurers, exchanges, payments, asset managers), it overclaimed 2 times in 40 (5%), which meets our bar. Anything it's unsure about goes to a person. On this run that was 200 labels, and people decided all 200. | Mehul |
| **Why not just count how often firms say "AI"?** | Counting mentions mostly counts risk warnings. On our pilot, a word count tracked talk much more than use. Capital One had the most AI mentions and no specific use. | Mehul |
| **What does the agent actually do?** | It labels each passage with one of 11 business areas and a level: specific use, general use, a plan, risk talk, or not about AI. It must quote the exact sentence, and 7 tools check that the quote is in the filing and the company is right. Low-confidence or unverified labels go to a person. | Shu |
| **Why read 10-Qs too, not just 10-Ks?** | Some firms put their most specific AI news only in a quarterly report. Citi's FY2025 score falls from 48 to 12 without its 10-Qs. Repeats add no points: each business area counts once a year. Julie approved this. | Yen-Chu |
| **Why is the cap-weighted score higher than the equal-weighted one?** | Visa (score 45) and Mastercard (27) are large and score high. The two largest firms, Berkshire (0) and JPMorgan (3), describe little specific AI use in their filings. | Yen-Chu |
| **Berkshire scores 0. Does it not use AI?** | A 0 means its filings describe no specific use, not that it uses no AI. We measure what firms *disclose*. Bank of America's Erica chatbot, for example, isn't in any filing. | Yen-Chu |
| **Does AI in products sold to clients count?** | Yes, as the firm's own use. That's partly why payment firms, exchanges and brokers score high. We say so on the dashboard. Splitting it out is on our "what's next" list. | Mehul |
| **How is this different from the research?** | Babina et al. (2024) measured firms' AI investment from job postings and résumés, which is licensed data, and linked it to growth. We measure disclosed use from free public filings, with an AI agent doing the reading that used to be manual. We also cite the Evident AI Index, which ranks banks' AI capability. | Logan |
| **Why not earnings calls or job postings?** | Earnings-call transcripts are licensed (Bloomberg), so they can't feed a public index. We left them for future work, along with job postings. | Logan |
| **Which firm types lead?** | FY2025 averages: exchanges and data 16.1, payments 14.2, asset managers and brokers 10.5, banks 6.9, insurers 3.5. 7 of 24 insurers score 0. | Yen-Chu |
| **What does it cost to rerun? Can the client do it?** | About an hour and under $1 a year (about 30–65 cents of AI model use per year of filings; $1–2 to relabel all three years from scratch), plus a person reviewing the labels the agent was unsure about. The steps are in our skill file (SKILL.md), with a user guide for the dashboard. | Shu |
| **Can I use the dashboard myself?** | Yes: it's live at ai-adoption-index.streamlit.app (QR code on the poster). Pick a firm and year, see its score by business area, and download the data as CSV. A user guide explains every number. | Snehal |
| **Can you show me around the dashboard?** | Sector Index tab (8.9 / 10.2 and the trend) → Company Scores (any of the 76 firms) → Agent Demo (click through the steps, then tick Tamper) → Scoring Method (how points work) → About the Data (limits). | Snehal |
| **What's private or risky here?** | Only public SEC text goes to the model, and no transcript text is in the repo. Every score traces back to a quoted sentence. We designed it to avoid overclaiming about named companies. | Mehul |
| **What would you do next?** | Show client-product AI as its own number, add retirement recordkeepers outside the S&P 500 (Julie's chapter focus), add FY2026 when complete, and grow the human answer key. | Anyone |

## Numbers to remember (only these)
76 firms · 606 filings · 2,353 AI passages · FY2025 **8.9** equal-weighted / **10.2** cap-weighted (FY2024 6.4 / 6.6) · ~1 in 4 AI passages = the firm's own use (616 of 2,353), ~1 in 13 = specific use (181); 1 in 8 was the first test run only · 81% match, 0 overclaims on unseen passages · 2 overclaims in 40 (5%) on new firm types · 200 of 200 held labels decided by people · 65 of 76 firms disclose some use or plans.

## Julie's handover Zoom (Thu Dec 3, 10 am, if she confirms; recorded)
Snehal is following up with Julie (she hasn't answered the invite yet). Proposed split, about 30 minutes:

| Minutes | What | Who |
|---|---|---|
| 0–3 | Welcome, what she's getting today | Snehal |
| 3–10 | Poster walk-through: question, method, results | Snehal (Yen-Chu on data and the index) |
| 10–15 | Live dashboard tour | Snehal |
| 15–20 | Agent demo: one passage → label → score | Shu |
| 20–25 | How far to trust the scores; Responsible AI | Mehul |
| 25–30 | Handover: live link, public repo, user guide, SKILL.md for the yearly refresh; her questions | Mehul (Shu on the refresh) |

### Mehul's talking points for Julie's Zoom (minutes 20–30)
**20–25: how far to trust the scores**
- A score shows what a firm *discloses* in its SEC filings, not verified adoption. A 0 means "says nothing specific", not "uses no AI".
- How we checked the agent: on 48 passages it had never seen it matched people's agreed labels 81% of the time with **0 overclaims**; on the new firm types, 2 overclaims in 40 (5%), at our preset limit. People decided all 200 labels the agent was unsure about.
- Every score traces to a quoted sentence and a link to the filing (in the labels CSV), so any number in her chapter can be checked.
- Only public SEC text goes to the model; earnings calls are left out because they're licensed.
- AI in products sold to clients counts as the firm's own use, which lifts payments, exchanges and brokers. Read those scores with that in mind.
- Safe to cite: the sector trend (6.4 → 8.9) and the firm-type pattern. Treat small gaps between single firms with care.

**25–30: handover (Shu takes the refresh steps)**
- What she gets: the live dashboard, the public repo, the user guide and the skill file (SKILL.md).
- Yearly refresh: after the 10-Ks are filed (by the end of March), a research assistant or an AI coding assistant follows SKILL.md. About an hour and under $1, plus a person reviewing the passages the agent was unsure about (200 this year).
- Questions for her: who would run the refresh next year? Does she want the dashboard moved to her own account? Which charts or firm examples does the chapter need from us before the term ends?
