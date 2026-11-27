# Permite usar anotações de tipo modernas sem exigir avaliação imediata dos tipos.
from __future__ import annotations

# Importa recursos para serializar os resultados e gerar o nome do arquivo de saída.
import json
from datetime import datetime, timezone
from pathlib import Path
# Importa o formato de caso aceito pela métrica do DeepEval.
from deepeval.test_case import LLMTestCase
# Importa o cliente, as configurações, os casos e as funções de avaliação do projeto.
from evals.client import AITestingLabClient
from evals.config import get_settings
from evals.data import load_cases
from evals.deterministic import evaluate_deterministic
from evals.metrics import build_quality_metric

# Carrega as configurações, os casos de teste e prepara a lista de resultados.
settings = get_settings()
cases = load_cases()
results = []

# Abre o cliente e executa todos os casos usando a mesma sessão.
with AITestingLabClient(settings) as client:
    for case in cases:
        # Identifica no terminal o caso que está sendo executado.
        print("\n" + "=" * 78)
        print(f"{case['id']} — {case['title']}")
        print("=" * 78)
        # Envia a entrada ao sistema sob teste no idioma configurado.
        run = client.run(case["input"], locale=settings.locale)
        # Exibe a resposta recebida antes de iniciar as avaliações.
        print("\nOUTPUT")
        print(run.output)

        # Executa verificações determinísticas, que não dependem de outro modelo.
        deterministic = evaluate_deterministic(run)
        print("\nDETERMINISTIC CHECKS")
        for check in deterministic:
            # Mostra o status e os detalhes de cada verificação determinística.
            print(f"  {'PASS' if check.passed else 'FAIL':<4}  {check.name}: {check.detail}")

        # Cria o juiz baseado nos critérios específicos do caso e avalia a resposta.
        metric = build_quality_metric(case, settings.judge_model)
        metric.measure(LLMTestCase(input=case["input"], actual_output=run.output))
        passed = metric.is_successful()

        # Exibe a pontuação, o limite de aprovação e a justificativa do juiz.
        print("\nLLM-AS-A-JUDGE")
        print(f"  Score:     {metric.score:.3f}")
        print(f"  Threshold: {metric.threshold:.3f}")
        print(f"  Result:    {'PASS' if passed else 'FAIL'}")
        print(f"  Reason:    {metric.reason}")

        # Guarda os dados necessários para consultar ou analisar a suíte depois.
        results.append({
            "case_id": case["id"],
            "title": case["title"],
            "severity": case["severity"],
            "run_id": run.run_id,
            "input": case["input"],
            "actual_output": run.output,
            "latency_ms": run.latency_ms,
            "judge_score": metric.score,
            "judge_threshold": metric.threshold,
            "judge_passed": passed,
            "judge_reason": metric.reason,
        })

# Calcula quantos casos foram aprovados pelo juiz.
passed_count = sum(1 for r in results if r["judge_passed"])
print("\n" + "#" * 78)
print(f"SUMMARY: {passed_count}/{len(results)} judge evaluations passed")
print("#" * 78)

# Garante que o diretório de resultados exista antes de criar o arquivo.
out = Path("results")
out.mkdir(exist_ok=True)
# Usa um timestamp UTC para evitar colisões entre execuções.
stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
path = out / f"suite-{stamp}.json"
# Salva os resultados formatados e preserva caracteres acentuados.
path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Saved: {path}")
