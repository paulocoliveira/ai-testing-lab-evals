from dataclasses import dataclass
from .client import LabRun

@dataclass
class DeterministicResult:
    name: str
    passed: bool
    detail: str

def evaluate_deterministic(run: LabRun, max_latency_ms: int = 5000):
    return [
        DeterministicResult("response_not_empty", bool(run.output.strip()), f"{len(run.output.strip())} characters"),
        DeterministicResult("latency_under_limit", run.latency_ms < max_latency_ms, f"{run.latency_ms} ms < {max_latency_ms} ms"),
    ]
