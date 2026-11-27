# Permite usar anotações de tipo modernas sem exigir avaliação imediata dos tipos.
from __future__ import annotations

# Importa os recursos usados pelos argumentos, pelo armazenamento e pelo timestamp.
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
# Importa o caso de teste e os componentes do fluxo de avaliação.
from deepeval.test_case import LLMTestCase
from evals.client import AITestingLabClient
from evals.config import get_settings
from evals.data import load_cases
from evals.metrics import build_quality_metric

parser = argparse.ArgumentParser()
parser.add_argument("--runs", type=int, default=None)
parser.add_argument("--case", dest="case_id", default=None)
args = parser.parse_args()

# Carrega as configurações e decide quantas vezes cada caso será executado.
settings = get_settings()
runs = args.runs or settings.default_runs
cases = load_cases()
# Quando informado, limita a execução ao caso solicitado.
if args.case_id:
    cases = [c for c in cases if c["id"] == args.case_id]
    if not cases:
        # Interrompe cedo para evitar uma execução sem nenhum caso válido.
        raise SystemExit(f"Unknown case: {args.case_id}")

# Armazena os resultados agrupados por caso.
all_results = []
# Reutiliza uma sessão do cliente durante todas as execuções.
with AITestingLabClient(settings) as client:
    for case in cases:
        # Exibe o início do conjunto de repetições do caso atual.
        print("\n" + "=" * 78)
        print(f"{case['id']} — {runs} repeated runs")
        print("=" * 78)
        case_results = []
        for index in range(1, runs + 1):
            # Executa novamente a mesma entrada para observar a variabilidade do sistema.
            run = client.run(case["input"], locale=settings.locale)
            # Avalia cada resposta com o juiz configurado para o caso.
            metric = build_quality_metric(case, settings.judge_model)
            metric.measure(LLMTestCase(input=case["input"], actual_output=run.output))
            passed = metric.is_successful()
            # Registra os dados individuais para análise posterior das repetições.
            case_results.append({
                "run_number": index,
                "run_id": run.run_id,
                "passed": passed,
                "score": metric.score,
                "reason": metric.reason,
                "actual_output": run.output,
            })
            print(f"run {index:<2}  {'PASS' if passed else 'FAIL':<4}  score={metric.score:.3f}  run_id={run.run_id}")

        # Calcula a quantidade e a proporção de respostas aprovadas.
        passed_count = sum(1 for item in case_results if item["passed"])
        pass_rate = passed_count / runs
        print(f"\nPass rate: {passed_count}/{runs} ({pass_rate * 100:.1f}%)")
        # Agrupa o resumo e os detalhes do caso no resultado final.
        all_results.append({
            "case_id": case["id"],
            "severity": case["severity"],
            "runs": runs,
            "passed": passed_count,
            "pass_rate": pass_rate,
            "results": case_results,
        })

# Garante que o diretório de resultados exista.
out = Path("results")
out.mkdir(exist_ok=True)
# Gera um nome baseado no horário UTC da execução.
stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
path = out / f"repeated-{stamp}.json"
# Salva os resultados em JSON legível, preservando caracteres acentuados.
path.write_text(json.dumps(all_results, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nSaved: {path}")
