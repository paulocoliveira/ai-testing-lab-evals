from evals.client import LabRun
from evals.deterministic import evaluate_deterministic

def test_deterministic_checks_pass_for_normal_run():
    run = LabRun(
        run_id="ABC",
        input="hello",
        output="world",
        latency_ms=1200,
        model="example",
        temperature=1.0,
        language="pt",
        raw={},
    )
    assert all(item.passed for item in evaluate_deterministic(run, max_latency_ms=5000))
