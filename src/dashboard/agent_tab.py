"""Agent Demo tab: the agent's steps, replayed in the browser with no API key.

What is recorded and what runs live is stated on the page:
  - recorded: the model's choices (which tools to call; its label for a passage)
  - live:     the tools that need no model (labels, scores, baseline) and the verify_label guardrail
"""
import streamlit as st

from src.agent import config, store, tools
from src.agent.demo import HELD_ID, LEVEL, PASSAGES, SECTOR, TALK_ID, USE_ID
from src.agent.verify import verify_label
from src.nlp.taxonomy_v0 import ALL_SCENARIOS

QUESTION = "How does JPMorgan use AI in FY2025, and how does it compare with Dong?"
# The four calls DeepSeek chose on Oct 23, 2026 (docs/part6-agent/first_run_results.md, "Chat mode check").
PLAN = [
    ("get_labels", {"ticker": "JPM", "fiscal_year": 2025, "evidence": ["D2", "D1"]},
     "Find the passages where JPMorgan says it uses AI."),
    ("score_companies", {"tickers": ["JPM"], "fiscal_year": 2025},
     "Turn the labels into JPMorgan's score."),
    ("lookup_baseline", {"ticker": "JPM", "fiscal_year": 2023},
     "Get the outside comparison (Dong et al. stop at FY2023)."),
    ("get_labels", {"ticker": "JPM", "fiscal_year": 2025},
     "Read all of JPMorgan's FY2025 labels, including the ones that only talk about AI."),
]
EXAMPLES = {
    "Citigroup: describes real use": USE_ID,
    "Citigroup: only talks about AI": TALK_ID,
    "BNY Mellon: held for a person": HELD_ID,
}
FAKE_QUOTE = "Our AI tools now approve every loan without human review"


def _plain(text):
    """Filing text goes into Markdown: stop $ and * from being read as formatting."""
    for ch in "\\$*_`[]#~<>":
        text = text.replace(ch, "\\" + ch)
    return " ".join(text.split())


def _stepper(key, total):
    """Next / Start over buttons. Returns how many steps to show."""
    st.session_state.setdefault(key, 0)

    def forward():
        st.session_state[key] = min(total, st.session_state[key] + 1)

    def restart():
        st.session_state[key] = 0

    left, right, _ = st.columns([1, 1, 3])
    left.button("Next step", key=f"{key}_next", type="primary", on_click=forward,
                disabled=st.session_state[key] >= total)
    right.button("Start over", key=f"{key}_reset", on_click=restart)
    return st.session_state[key]


@st.cache_data
def _saved():
    labels = {r["passage_id"]: r for r in store.read_csv(SECTOR / "agent_labels.csv")}
    queue = {r["passage_id"]: r for r in store.read_csv(SECTOR / "review_queue.csv")}
    scores = {(r["ticker"], r["fiscal_year"]): r for r in store.read_csv(SECTOR / "agent_scores_reviewed.csv")}
    return labels, queue, scores


def _planning():
    st.markdown("#### 1. The agent plans: one question, four tool calls")
    st.info(
        "**Replay.** On Oct 23, 2026 we asked the agent this question and DeepSeek chose these four "
        "tool calls by itself. The choices are recorded. Each tool **runs live** here on the current "
        "pilot data, so scores can differ from that day's (the labels were re-run on Nov 4 with the final codebook)."
    )
    st.markdown(f"**Question:** {QUESTION}")
    shown = _stepper("agent_plan_step", len(PLAN) + 1)
    for n, (name, args, why) in enumerate(PLAN[:shown], 1):
        result = tools.dispatch(name, args)
        with st.expander(f"Step {n}: {name}. {why}", expanded=n == shown):
            st.code(f"{name}({', '.join(f'{k}={v!r}' for k, v in args.items())})", language="python")
            st.json(result, expanded=4 if name != "get_labels" else 1)
    if shown > len(PLAN):
        st.markdown(
            "**Step 5: the agent answered.** Its full wording wasn't saved; our notes from that day record that it:\n"
            "- cited JPMorgan's two verified use passages, each with its ID and quote;\n"
            "- reported that day's scores: AI Use 9, readiness 44, talk ratio 89%;\n"
            "- gave Dong et al.'s FY2023 AI Intensity correctly (0.0571 core);\n"
            "- explained that Dong counts words while our labels test for use;\n"
            "- ended by saying this isn't a view on investment merit."
        )


def _labelling():
    st.markdown("#### 2. The agent acts: from a filing passage to a score")
    st.info(
        "**Replay.** The model's label is the one saved by the 76-firm run. The guardrail "
        "(`verify_label`, plain rules, no AI) **runs live** on it here."
    )
    choice = st.selectbox("Passage", list(EXAMPLES), key="agent_example")
    pid = EXAMPLES[choice]
    labels, queue, scores = _saved()
    row = labels[pid]
    passage = store.passage_index(str(PASSAGES))[pid]
    tamper = st.checkbox(
        "Tamper: swap the agent's quote for a made-up one", key="agent_tamper", disabled=row["evidence_raw"] == "N",
        help="Shows what the guardrail does when a quote isn't in the filing.",
    ) and row["evidence_raw"] != "N"
    shown = _stepper("agent_label_step", 4)

    if shown >= 1:
        st.markdown(f"**Step 1: find the passage.** {passage['company']}, {passage['form']} for the period ending "
                    f"{passage['period']} ([SEC filing]({passage['source_url']}))")
        st.markdown("> " + _plain(passage["passage"]))
    quote = FAKE_QUOTE if tamper else row["quote"]
    checked = verify_label(
        {"evidence": row["evidence_raw"], "scenarios": row["scenarios_raw"], "topic": row["topic_v0"],
         "quote": quote, "specific": row["specific"], "confidence": row["confidence"]},
        passage["passage"],
    )
    if shown >= 2:
        areas = ", ".join(ALL_SCENARIOS.get(s, s) for s in row["scenarios_raw"].split(";") if s) or "none"
        st.markdown(
            f"**Step 2: the model labels it** ({row['model']}, saved {row['run_at'][:10]}).\n"
            f"- Level: **{row['evidence_raw']}**, {LEVEL[row['evidence_raw']]}\n"
            f"- Business area: {areas}\n- Confidence: {float(row['confidence']):.2f}\n"
            f"- Quote: {_plain(quote) if quote else 'none needed'}" + (" **(made up)**" if tamper else "")
        )
    if shown >= 3:
        st.markdown("**Step 3: the guardrail checks it** (live).")
        if checked["verify_status"] == "needs_review":
            st.error(f"Held for a person, scores 0 for now: {checked['verify_reason']}.")
            if tamper:
                st.write(f"Without the guardrail, this made-up claim would have counted as {row['evidence_raw']}.")
        else:
            st.success(f"{checked['verify_status'].capitalize()}: counts as {checked['evidence']}, "
                       f"{LEVEL[checked['evidence']]}.")
    if shown >= 4:
        person = queue.get(pid, {})
        if tamper:
            st.markdown("**Step 4: stop.** The made-up claim never reaches the score.")
            return
        if person.get("review_evidence"):
            st.markdown(f"**Step 4: a person decides, then the firm is scored.** The reviewer chose "
                        f"**{person['review_evidence']}**, {LEVEL[person['review_evidence']]}.")
        else:
            st.markdown("**Step 4: the firm is scored.**")
        year = str(store.row_fiscal_year(passage))
        st.metric(f"{passage['company']} AI Use Score, FY{year} (all its passages)",
                  scores[(passage["ticker"], year)]["ai_use_score"])


def render():
    st.subheader("Watch the Agent Work")
    st.write(
        "Our agent is DeepSeek plus seven tools we built. It plans which tools to call, labels each "
        "passage, and must pass a guardrail before anything counts. This page replays real runs "
        "step by step; no login or API key is needed."
    )
    _planning()
    st.divider()
    _labelling()
    st.caption(
        f"Model {config.MODEL_SNAPSHOT}. To run the agent itself on new questions, use "
        "python3 -m src.agent.chat --trace with a DeepSeek key (see the README)."
    )
