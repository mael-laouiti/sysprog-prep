# sysprog-prep — ITS8020 System Programming (C/Rust) study app

Streamlit app that quizzes you exam-style on C and Rust system programming, using a
JSON bank of question variants built from the course materials, the practice exam and
previous exam screenshots (see `materials/`). Every wrong answer comes with an
explanation. One study session = an exam-length set of mixed question types.

## Setup

Requires Python 3.10+. Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run

```bash
.venv/bin/streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## Usage

1. On the start screen, pick the number of questions per session (default 20, the
   exam length) and a random seed (same seed = same question set).
2. Answer one question at a time. Multiple choice, multi-select and fill-in-the-blank
   questions are graded automatically and show the explanation for each wrong option.
   Spot-the-bug and write-code questions are self-assessed: write your answer, reveal
   the model answer, then mark yourself correct or wrong.
3. At the end you get a score, a per-topic breakdown and a review of every missed
   question with its explanation.

## Files

- `app.py` — the Streamlit app (session sampling, quiz flow, scoring, review).
- `questions.json` — the question bank. Each entry has `id`, `topic`, `language`,
  `type` (`mcq` | `multi` | `fill_blanks` | `spot_bug` | `write_code`), `prompt`,
  optional `code`, and for graded types `options` / `correct` / per-option
  `explanations`; open types carry a `model_answer`.
- `.streamlit/config.toml` — Nord dark theme and localhost:8501 server settings.
- `materials/` — source notes, practice exam and exam screenshots.
