"""ITS8020 System Programming (C/Rust) — exam-style study app.

Run:  streamlit run app.py     (opens on http://localhost:8501)
"""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import streamlit as st

BANK_PATH = Path(__file__).parent / "questions.json"

# Nord palette
NORD = {
    "bg": "#2E3440", "bg2": "#3B4252", "bg3": "#434C5E",
    "fg": "#ECEFF4", "fg_dim": "#D8DEE9",
    "frost": "#88C0D0", "blue": "#81A1C1", "teal": "#8FBCBB",
    "green": "#A3BE8C", "red": "#BF616A", "yellow": "#EBCB8B", "purple": "#B48EAD",
}

CUSTOM_CSS = f"""
<style>
.stApp {{ background-color: {NORD['bg']}; color: {NORD['fg']}; }}
h1, h2, h3 {{ color: {NORD['frost']}; }}
.stButton > button {{
    background-color: {NORD['bg3']}; color: {NORD['fg']};
    border: 1px solid {NORD['blue']}; border-radius: 6px;
}}
.stButton > button:hover {{ background-color: {NORD['blue']}; color: {NORD['bg']}; }}
div[data-testid="stAlert"] {{ border-radius: 6px; }}
</style>
"""

# Tab inserts 2 spaces, Shift+Tab dedents, inside any textarea (code answers).
# Must be injected via st.components.v1.html: st.markdown strips <script> tags.
# components.html renders in a same-origin iframe, so we attach the listener
# to parent.document where the app textareas live. The native value setter +
# input event make the React-controlled st.text_area pick up the change.
TAB_INDENT_JS = """
<script>
(function () {
  var doc = window.parent.document;
  if (doc.__tabIndentInstalled) return;
  doc.__tabIndentInstalled = true;
  var NL = String.fromCharCode(10);
  doc.addEventListener('keydown', function (e) {
    if (e.key !== 'Tab') return;
    var el = e.target;
    if (!el || el.tagName !== 'TEXTAREA') return;
    e.preventDefault();
    var start = el.selectionStart, end = el.selectionEnd;
    var val = el.value;
    var newVal, caret;
    if (e.shiftKey) {
      var lineStart = val.lastIndexOf(NL, start - 1) + 1;
      var remove = val.slice(lineStart, lineStart + 2) === '  ' ? 2 : (val[lineStart] === ' ' ? 1 : 0);
      newVal = val.slice(0, lineStart) + val.slice(lineStart + remove);
      caret = Math.max(lineStart, start - remove);
    } else {
      newVal = val.slice(0, start) + '  ' + val.slice(end);
      caret = start + 2;
    }
    var setter = Object.getOwnPropertyDescriptor(window.parent.HTMLTextAreaElement.prototype, 'value').set;
    setter.call(el, newVal);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.selectionStart = el.selectionEnd = caret;
  }, true);
})();
</script>
"""

TYPE_LABELS = {
    "mcq": "Multiple choice",
    "multi": "Select all that apply",
    "fill_blanks": "Fill in the blanks",
    "spot_bug": "Spot the bug",
    "write_code": "Write code",
}


@st.cache_data
def load_bank():
    with open(BANK_PATH, encoding="utf-8") as f:
        return json.load(f)


def sample_session(questions, length, mix, seed):
    """Sample `length` questions, keeping the type mix roughly proportional."""
    rng = random.Random(seed)
    by_type = defaultdict(list)
    for q in questions:
        by_type[q["type"]].append(q)
    # quota per type, largest remainder so the total equals `length`
    raw = {t: mix.get(t, 0) * length for t in by_type}
    counts = {t: min(len(pool), int(v)) for t, (v, pool) in
              ((t, (raw[t], by_type[t])) for t in by_type)}
    while sum(counts.values()) < length:
        for t in sorted(by_type, key=lambda t: raw[t] - counts[t], reverse=True):
            if counts[t] < len(by_type[t]):
                counts[t] += 1
                if sum(counts.values()) == length:
                    break
    picked = []
    for t, n in counts.items():
        picked.extend(rng.sample(by_type[t], n))
    rng.shuffle(picked)
    return picked[:length]


def reset_session(length, seed):
    bank = load_bank()
    st.session_state.bank = bank
    st.session_state.session = sample_session(
        bank["questions"], length, bank["meta"]["type_mix"], seed
    )
    st.session_state.idx = 0
    st.session_state.results = []  # list of dicts: {q, picked, correct_bool, detail}
    st.session_state.phase = "quiz"  # quiz | done
    st.session_state.answered = False


def header(q, idx, total):
    st.progress((idx + (1 if st.session_state.answered else 0)) / total)
    col1, col2 = st.columns([4, 1])
    with col1:
        st.caption(f"Question {idx + 1} of {total} — {TYPE_LABELS[q['type']]} — {q['topic']}")
    with col2:
        lang_color = {"C": NORD["blue"], "Rust": NORD["yellow"], "both": NORD["purple"]}[q["language"]]
        st.markdown(f"<div style='text-align:right;color:{lang_color};font-weight:600'>{q['language']}</div>",
                    unsafe_allow_html=True)
    st.subheader(q["prompt"])
    if q.get("code"):
        lang = "rust" if q["language"] == "Rust" else "c"
        st.code(q["code"], language=lang)


def show_feedback(q, picked):
    """picked: set of chosen option indices (mcq/multi) or None."""
    if picked is None:
        return
    correct_set = set(q["correct"])
    ok = picked == correct_set
    if ok:
        st.success("Correct.")
    else:
        st.error("Not quite.")
        wrong = sorted(picked - correct_set)
        missed = sorted(correct_set - picked)
        for i in wrong:
            st.markdown(f"- **{chr(65 + i)}** — {q['explanations'][i]}")
        for i in missed:
            st.markdown(f"- You missed **{chr(65 + i)}**: {q['options'][i]} — {q['explanations'][i]}")
    with st.expander("All options with explanations"):
        for i, opt in enumerate(q["options"]):
            marker = "✅" if i in correct_set else "❌"
            st.markdown(f"{marker} **{chr(65 + i)}.** {opt} — {q['explanations'][i]}")


def render_mcq(q):
    picked = st.radio(
        "Choose one:",
        options=list(range(len(q["options"]))),
        format_func=lambda i: f"{chr(65 + i)}. {q['options'][i]}",
        index=None,
        key=f"mcq_{q['id']}",
    )
    if st.button("Submit answer", key=f"sub_{q['id']}"):
        if picked is None:
            st.warning("Pick an option first.")
        else:
            st.session_state.answered = True
            st.session_state.results.append({
                "q": q, "picked": {picked}, "ok": picked in q["correct"],
            })
            st.rerun()
    if st.session_state.answered and st.session_state.results and st.session_state.results[-1]["q"]["id"] == q["id"]:
        show_feedback(q, st.session_state.results[-1]["picked"])


def render_multi(q):
    picked = st.multiselect(
        "Select all that apply:",
        options=list(range(len(q["options"]))),
        format_func=lambda i: f"{chr(65 + i)}. {q['options'][i]}",
        key=f"multi_{q['id']}",
    )
    if st.button("Submit answer", key=f"sub_{q['id']}"):
        if not picked:
            st.warning("Pick at least one option.")
        else:
            st.session_state.answered = True
            st.session_state.results.append({
                "q": q, "picked": set(picked), "ok": set(picked) == set(q["correct"]),
            })
            st.rerun()
    if st.session_state.answered and st.session_state.results and st.session_state.results[-1]["q"]["id"] == q["id"]:
        show_feedback(q, st.session_state.results[-1]["picked"])


def render_fill_blanks(q):
    st.write("Fill in each blank:")
    picks = {}
    for bi, blank in enumerate(q["blanks"]):
        picks[bi] = st.selectbox(
            blank["label"],
            options=list(range(len(blank["options"]))),
            format_func=lambda i, b=blank: b["options"][i],
            index=None,
            key=f"blank_{q['id']}_{bi}",
        )
    if st.button("Submit answers", key=f"sub_{q['id']}"):
        if any(v is None for v in picks.values()):
            st.warning("Fill in every blank.")
        else:
            ok = all(picks[bi] == b["correct"] for bi, b in enumerate(q["blanks"]))
            st.session_state.answered = True
            st.session_state.results.append({"q": q, "picked": picks, "ok": ok})
            st.rerun()
    if st.session_state.answered and st.session_state.results and st.session_state.results[-1]["q"]["id"] == q["id"]:
        res = st.session_state.results[-1]
        if res["ok"]:
            st.success("All blanks correct.")
        else:
            st.error("Some blanks are wrong:")
            for bi, b in enumerate(q["blanks"]):
                if res["picked"][bi] != b["correct"]:
                    chosen = b["options"][res["picked"][bi]]
                    st.markdown(f"- **{b['label']}**: you chose \"{chosen}\" — {b['explanation']}")
        with st.expander("Correct answers"):
            for b in q["blanks"]:
                st.markdown(f"- **{b['label']}** → {b['options'][b['correct']]}")


def render_open(q):
    st.text_area("Your answer:", key=f"open_{q['id']}", height=150)
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("Show model answer", key=f"show_{q['id']}"):
            st.session_state[f"reveal_{q['id']}"] = True
            st.rerun()
    with c2:
        if st.button("Mark myself correct", key=f"ok_{q['id']}"):
            st.session_state.answered = True
            st.session_state.results.append({"q": q, "picked": None, "ok": True})
            st.rerun()
    with c3:
        if st.button("Mark myself wrong", key=f"bad_{q['id']}"):
            st.session_state.answered = True
            st.session_state.results.append({"q": q, "picked": None, "ok": False})
            st.rerun()
    if st.session_state.get(f"reveal_{q['id']}"):
        st.info("Model answer:")
        st.code(q["model_answer"], language="rust" if q["language"] == "Rust" else "c")


def next_button(total):
    label = "See results" if st.session_state.idx == total - 1 else "Next question"
    if st.button(label, key="next_btn"):
        st.session_state.idx += 1
        st.session_state.answered = False
        if st.session_state.idx >= total:
            st.session_state.phase = "done"
        st.rerun()


def quiz_screen():
    session = st.session_state.session
    total = len(session)
    q = session[st.session_state.idx]
    st.title("ITS8020 System Programming — Study Session")
    header(q, st.session_state.idx, total)
    if not st.session_state.answered:
        if q["type"] == "mcq":
            render_mcq(q)
        elif q["type"] == "multi":
            render_multi(q)
        elif q["type"] == "fill_blanks":
            render_fill_blanks(q)
        else:
            render_open(q)
    else:
        # show the feedback for the question just answered
        if q["type"] in ("mcq", "multi"):
            show_feedback(q, st.session_state.results[-1]["picked"])
        elif q["type"] == "fill_blanks":
            res = st.session_state.results[-1]
            if res["ok"]:
                st.success("All blanks correct.")
            else:
                st.error("Some blanks are wrong:")
                for bi, b in enumerate(q["blanks"]):
                    if res["picked"][bi] != b["correct"]:
                        chosen = b["options"][res["picked"][bi]]
                        st.markdown(f"- **{b['label']}**: you chose \"{chosen}\" — {b['explanation']}")
            with st.expander("Correct answers"):
                for b in q["blanks"]:
                    st.markdown(f"- **{b['label']}** → {b['options'][b['correct']]}")
        else:
            st.info("Self-assessed. Model answer:")
            st.code(q["model_answer"], language="rust" if q["language"] == "Rust" else "c")
        next_button(total)


def results_screen():
    results = st.session_state.results
    total = len(results)
    n_ok = sum(1 for r in results if r["ok"])
    st.title("Session results")
    st.metric("Score", f"{n_ok} / {total}", f"{100 * n_ok / total:.0f}%")

    per_topic = defaultdict(lambda: [0, 0])
    for r in results:
        per_topic[r["q"]["topic"]][1] += 1
        per_topic[r["q"]["topic"]][0] += int(r["ok"])
    st.subheader("By topic")
    for topic, (ok, n) in sorted(per_topic.items(), key=lambda kv: kv[1][0] / kv[1][1]):
        st.markdown(f"- **{topic}** — {ok}/{n}")
        st.progress(ok / n)

    st.subheader("Review missed questions")
    missed = [r for r in results if not r["ok"]]
    if not missed:
        st.success("Perfect session — nothing missed.")
    for r in missed:
        q = r["q"]
        with st.expander(f"{q['id']} — {q['topic']} ({TYPE_LABELS[q['type']]})"):
            st.markdown(q["prompt"])
            if q.get("code"):
                st.code(q["code"], language="rust" if q["language"] == "Rust" else "c")
            if q["type"] in ("mcq", "multi"):
                for i, opt in enumerate(q["options"]):
                    marker = "✅" if i in q["correct"] else "❌"
                    st.markdown(f"{marker} **{chr(65 + i)}.** {opt} — {q['explanations'][i]}")
            elif q["type"] == "fill_blanks":
                for b in q["blanks"]:
                    st.markdown(f"- **{b['label']}** → {b['options'][b['correct']]} — {b['explanation']}")
            else:
                st.code(q["model_answer"], language="rust" if q["language"] == "Rust" else "c")

    if st.button("Start a new session"):
        default_len = st.session_state.bank["meta"]["default_session_length"]
        reset_session(default_len, seed=random.randint(0, 10**9))
        st.rerun()


def main():
    st.set_page_config(page_title="ITS8020 Study App", page_icon="❄", layout="centered")
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    import streamlit.components.v1 as components
    components.html(TAB_INDENT_JS, height=0, width=0)
    if "bank" not in st.session_state:
        st.session_state.bank = load_bank()
    if "phase" not in st.session_state:
        st.session_state.phase = "setup"

    if st.session_state.phase == "setup":
        bank = st.session_state.bank
        st.title("ITS8020 System Programming — Study App")
        st.markdown(
            "Practice C and Rust exam-style questions from the course materials, "
            "the practice exam and previous exam screenshots. One session = exam-length "
            "set of mixed question types. Wrong answers come with an explanation."
        )
        st.info(f"Question bank: **{len(bank['questions'])} variants** "
                f"({', '.join(f'{v} {k}' for k, v in Counter(q['type'] for q in bank['questions']).items())})")
        length = st.slider("Questions per session (exam length)",
                           min_value=5, max_value=len(bank["questions"]),
                           value=bank["meta"]["default_session_length"])
        seed = st.number_input("Random seed (same seed = same session)", min_value=0, value=42)
        if st.button("Start session", type="primary"):
            reset_session(length, int(seed))
            st.rerun()
    elif st.session_state.phase == "quiz":
        quiz_screen()
    else:
        results_screen()


if __name__ == "__main__":
    main()
