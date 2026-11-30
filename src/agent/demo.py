"""Demo: one passage from a filing -> the agent's label -> the guardrail -> the firm's score (#140).

Four steps, on real passages from the 76-firm run. Press Enter to move to the next step.

    python3 -m src.agent.demo                 # the 4 steps
    python3 -m src.agent.demo --no-pause      # without stopping (for a test run)
    python3 -m src.agent.demo --saved         # never call the model: show the labels the full run saved
    python3 -m src.agent.demo --text "We use an AI assistant to answer client questions." --company "Acme Bank"
                                              # label any sentence live (needs the key and a connection)

Where the label comes from is printed with every label: a live model call, the local cache (same
model and prompt, no network, $0) or the label saved by the full run. If the model can't be reached,
or the run is in mock mode, the demo shows the saved label and says so.
"""
import argparse
import csv
import sys
import textwrap

from src.agent import config, llm, store, tools
from src.index.score_companies import score
from src.nlp.taxonomy_v0 import ALL_SCENARIOS, ENABLERS, EVIDENCE_WEIGHT, SCENARIOS

SECTOR = config.ROOT / "data/processed/sec/sp500_financials"
PASSAGES = config.ROOT / "data/interim/sec/sp500_financials/ai_passages.csv"
DASHBOARD = "https://ai-adoption-index.streamlit.app"

USE_ID = "C_2025-09-30_10-Q_00111"        # Citi 10-Q: 7 million uses of its generative AI tools
TALK_ID = "C_2025-12-31_10-K_00677"       # Citi 10-K risk factor: competitors may be faster with AI
HELD_ID = "BNY_2025-12-31_10-K_01352"     # BNY 10-K: held at 0.62 confidence, then decided by a person
SCORE_FIRM, SCORE_YEAR = "C", "2025"

LEVEL = {"D2": "specific use", "D1": "general use", "P": "plan", "N": "no own use (talk)", "X": "not relevant"}
PLAIN = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "•": "-", "◦": "-",
                       "–": "-", "—": "-", "®": "(R)", " ": " "})
WIDTH = 96


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def say(text="", indent=0):
    """Print wrapped text; typographic quotes and bullets become plain ones so any console shows them."""
    for line in str(text).translate(PLAIN).split("\n"):
        print(textwrap.fill(line, WIDTH, initial_indent=" " * indent, subsequent_indent=" " * indent) if line else "")


def header(n, title):
    print("\n" + "=" * WIDTH)
    print(f"STEP {n}  {title}")
    print("=" * WIDTH)


def pause(on):
    if on:
        try:
            input("\n[Enter] ")
        except EOFError:
            pass


def saved_label(pid, labels):
    """The label the full run saved for this passage, in the shape verify_label returns."""
    r = labels[pid]
    return {"evidence_raw": r["evidence_raw"], "scenarios_raw": r["scenarios_raw"], "quote": r["quote"],
            "confidence": r["confidence"], "verify_status": r["verify_status"], "verify_reason": r["verify_reason"],
            "evidence": r["evidence_v0"], "source": f"label saved by the full run ({r['run_at'][:10]}, {r['model']})"}


def agent_label(pid, labels, use_saved):
    """Label one stored passage and run the guardrail. Falls back to the saved label, and says so."""
    if use_saved or config.PROVIDER == "mock":
        return saved_label(pid, labels)
    before = dict(llm.USAGE)
    raw = tools.classify_passage(passage_id=pid)
    if raw.get("error"):
        out = saved_label(pid, labels)
        out["source"] = "model not reachable; " + out["source"]
        return out
    out = tools.verify_label(raw)
    cached = llm.USAGE["cache_hits"] > before["cache_hits"] and llm.USAGE["calls"] == before["calls"]
    out["source"] = f"{llm.model_tag()}, " + ("answer from the local cache (no network, $0)" if cached else "live call")
    return out


def show_passage(p):
    print(f"\n{p['company']} ({p['ticker']}) | {p['form']} for the period ending {p['period']} | FY{p['fiscal_year']}")
    print(f"Source: {p['source_url']}\n")
    say('"' + p["passage"].strip() + '"', indent=4)


def show_label(lab):
    ev = lab.get("evidence_raw") or lab.get("evidence", "")
    scen = lab.get("scenarios_raw")
    if scen is None:
        scen = ";".join(lab.get("scenarios") or [])
    print(f"\nAgent's label   [{lab['source']}]")
    print(f"  Level:       {ev} = {LEVEL.get(ev, ev)}")
    print("  Area:        " + (", ".join(f"{s} ({ALL_SCENARIOS.get(s, s)})" for s in scen.split(";") if s) or "none"))
    print(f"  Confidence:  {float(lab.get('confidence') or 0):.2f}")
    if lab.get("quote"):
        print("  Quote it relied on:")
        say('"' + lab["quote"].strip() + '"', indent=6)
    status = lab.get("verify_status", "")
    print(f"\nGuardrail:      {status.upper()}  ({lab.get('verify_reason', '')})")
    if status == "pass":
        pts = EVIDENCE_WEIGHT.get(ev, 0.0)
        print(f"  -> counts as {ev}: {pts:g} point{'s' if pts != 1 else ''}" + (" in that area" if pts else ""))
    elif status == "needs_review":
        print("  -> held: scores 0 until a person decides")
    else:
        print(f"  -> counts as {lab.get('evidence', '')}")


def show_score(reviewed, ticker, year):
    rows = [r for r in reviewed if r["ticker"] == ticker and str(r.get("fiscal_year") or r["period"][:4]) == year]
    best = {}
    for r in rows:
        for s in filter(None, r["scenarios_v0"].split(";")):
            if EVIDENCE_WEIGHT.get(r["evidence_v0"], 0) >= EVIDENCE_WEIGHT.get(best.get(s, "N"), 0):
                best[s] = r["evidence_v0"]
    total = 0.0
    print(f"\n{rows[0]['company']}, FY{year}: {len(rows)} AI passages. The strongest evidence in each area counts once.\n")
    for s in list(SCENARIOS) + ["ENT"]:
        ev = best.get(s)
        pts = EVIDENCE_WEIGHT.get(ev, 0.0)
        total += pts
        print(f"  {s:7s}{ALL_SCENARIOS[s]:44s}{(ev + ' ' + LEVEL[ev]) if ev else '-':22s}{pts:>4g}")
    row = next(r for r in score(rows) if r["fiscal_year"] == year)
    print(f"\n  {total:g} points / 33 x 100 = AI Use Score {row['ai_use_score']}")
    enablers = [s for s in ENABLERS if EVIDENCE_WEIGHT.get(best.get(s), 0) > 0]
    if enablers:
        print(f"  (Governance, training and investment are scored apart, as readiness: {' '.join(enablers)})")
    return row["ai_use_score"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--saved", action="store_true", help="never call the model; show the labels the full run saved")
    ap.add_argument("--no-pause", action="store_true", help="don't wait for Enter between steps")
    ap.add_argument("--text", help="label this sentence instead of running the 4 steps (live model call)")
    ap.add_argument("--company", default="Unknown company", help="company name for --text")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    config.PASSAGES = PASSAGES   # the 76-firm passages (store reads this at call time)

    if a.text:
        raw = tools.classify_passage(text=a.text, company=a.company)
        if raw.get("error"):
            print(f"The model could not be reached: {raw['error']}")
            return 1
        lab = tools.verify_label(raw, source_text=a.text)
        lab["source"] = llm.model_tag()
        print(f"\n{a.company}\n")
        say('"' + a.text.strip() + '"', indent=4)
        show_label(lab)
        return 0

    labels = {r["passage_id"]: r for r in read_csv(SECTOR / "agent_labels.csv")}
    reviewed = read_csv(SECTOR / "agent_labels_reviewed.csv")
    queue = {r["passage_id"]: r for r in read_csv(SECTOR / "review_queue.csv")}
    index = {r["fiscal_year"]: r for r in read_csv(SECTOR / "sector_index.csv")}
    held = sum(1 for r in labels.values() if r["verify_status"] == "needs_review")
    wait = not a.no_pause

    print("AI Adoption Index: what the agent does")
    print(f"{len(labels):,} AI passages from the 10-Ks and 10-Qs of {len({r['ticker'] for r in labels.values()})} "
          "S&P 500 Financials firms, FY2024-FY2025.")

    header(1, "A passage that describes real use")
    show_passage(store.get_passage(USE_ID))
    pause(wait)
    show_label(agent_label(USE_ID, labels, a.saved))
    pause(wait)

    header(2, "A passage that only talks about AI")
    show_passage(store.get_passage(TALK_ID))
    pause(wait)
    show_label(agent_label(TALK_ID, labels, a.saved))
    pause(wait)

    header(3, "A label the guardrail holds for a person")
    show_passage(store.get_passage(HELD_ID))
    pause(wait)
    show_label(agent_label(HELD_ID, labels, a.saved))
    q = queue.get(HELD_ID, {})
    if q.get("review_evidence"):
        ev = q["review_evidence"]
        print(f"\nPerson's decision ({q['reviewer']}): {ev} = {LEVEL.get(ev, ev)}"
              + (f", area {q['review_scenarios']}" if q["review_scenarios"] else ""))
        if q.get("review_note"):
            say("Note: " + q["review_note"], indent=2)
    print(f"\n{held} of {len(labels):,} labels were held like this one and went to the review queue.")
    pause(wait)

    header(4, "From labels to a score, and to the index")
    s = show_score(reviewed, SCORE_FIRM, SCORE_YEAR)
    fy = index.get(SCORE_YEAR)
    if fy:
        print(f"\nSector index FY{SCORE_YEAR}, {fy['n_firms']} firms: {fy['ai_ew']} equal-weighted, "
              f"{fy['ai_cw']} cap-weighted. This firm: {s}.")
    print(f"Dashboard: {DASHBOARD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
