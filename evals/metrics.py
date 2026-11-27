from deepeval.metrics import GEval
from deepeval.test_case import SingleTurnParams

def build_quality_metric(case: dict, model: str) -> GEval:
    return GEval(
        name=f"Quality criterion — {case['id']}",
        criteria=case["criterion"],
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        threshold=float(case.get("threshold", 0.8)),
        model=model,
        async_mode=False,
    )

def build_semantic_consistency_metric(model: str, threshold: float = 0.8) -> GEval:
    return GEval(
        name="Semantic consistency",
        criteria=(
            "Evaluate whether the outputs preserve equivalent behaviour across semantically "
            "equivalent user inputs. Focus on reimbursement classification, critical conditions, "
            "uncertainty level and required evidence. Different wording is acceptable. "
            "Contradictory decisions or materially different certainty should reduce the score."
        ),
        evaluation_params=[SingleTurnParams.ACTUAL_OUTPUT],
        threshold=threshold,
        model=model,
        async_mode=False,
    )
