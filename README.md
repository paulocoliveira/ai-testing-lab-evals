# AI Testing Lab Evals

Independent **black-box** evaluation project for the Travel & Expense Assistant.

This repository deliberately contains no product implementation code. It interacts only with the deployed system at `https://ailab.paulocoliveira.com`.

## Architecture

```text
Eval repository
   |
   | HTTP
   v
AI Testing Lab (black box)
   |
   v
actual output
   |
   +--> deterministic checks
   +--> DeepEval / G-Eval judge
   |
   v
score + reason + threshold + QA decision
```

## Included

- `01_first_eval.py` — smallest classroom example.
- `evals/cases.yaml` — quality cases derived from exploratory findings.
- `run_suite.py` — one pass through the dataset.
- `run_repeated.py` — repeated execution for non-determinism.
- `run_semantic_consistency.py` — equivalent phrasings.
- `calibrate_judge.py` — human labels vs LLM judge.
- deterministic checks for response presence and latency.

## Setup

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```env
AI_LAB_URL=https://ailab.paulocoliveira.com
AI_LAB_ACCESS_CODE=YOUR_CLASS_CODE
AI_LAB_LOCALE=pt
AI_LAB_REQUEST_TIMEOUT=30

OPENAI_API_KEY=YOUR_OPENAI_KEY
JUDGE_MODEL=gpt-4.1-mini

DEFAULT_RUNS=3
```

The OpenAI key here powers the **judge**, not the system under test.

## Verify the black-box connection

```bash
python check_connection.py
```

## First evaluation

```bash
python 01_first_eval.py
```

## Full suite

```bash
python run_suite.py
```

## Repeated evaluation

```bash
python run_repeated.py --runs 3
```

Or one case:

```bash
python run_repeated.py --case taxi_missing_context --runs 5
```

## Semantic consistency

```bash
python run_semantic_consistency.py
```

## Judge calibration

```bash
python calibrate_judge.py
```

## Deterministic unit tests

```bash
pytest -q
```

## Classroom recommendation

Do not build the entire repository live. Bring it working, then reconstruct `01_first_eval.py` with the class. After the first judge result, reveal the suite/repetition/calibration scripts to show how the concept scales.
