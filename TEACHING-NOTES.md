# Teaching notes

## Recommended classroom strategy

Bring the repository **already working**.

Do not type the full suite from scratch.

### Build live

Use `01_first_eval.py` and reconstruct only:

```text
input
↓
call black-box SUT
↓
actual_output
↓
LLMTestCase
↓
GEval criterion
↓
score + threshold
↓
PASS / FAIL
```

Target: 10–15 minutes.

### Then reveal the prepared scaling

```bash
python run_suite.py
python run_repeated.py --case taxi_missing_context --runs 5
```

Discuss:

- A score is not quality itself.
- A threshold is a decision.
- Pass rate is evidence, not automatically a release decision.
- Critical criteria may require zero tolerated failures.

### Judges

Show three categories:

1. deterministic judge — response exists, latency;
2. LLM-as-a-Judge — G-Eval;
3. human judge — calibration labels.

Then:

```bash
python calibrate_judge.py
```

Ask:

> Who judges the judge?

### Black-box point

Show that this repository contains no application source code, system prompt or product implementation. It needs only the deployed URL, access code and observable responses.
