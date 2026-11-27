# Importa o formato de caso usado para enviar exemplos ao juiz.
from deepeval.test_case import LLMTestCase
# Importa as configurações, os exemplos rotulados e a fábrica da métrica de qualidade.
from evals.config import get_settings
from evals.data import load_calibration_samples
from evals.metrics import build_quality_metric

# Carrega o modelo juiz e os exemplos que possuem rótulo humano.
settings = get_settings()
samples = load_calibration_samples()
# Conta quantos julgamentos automáticos coincidem com os rótulos humanos.
agreements = 0

# Identifica no terminal o relatório de calibração que será exibido.
print("HUMAN ↔ LLM JUDGE CALIBRATION")
print("=" * 78)

for sample in samples:
    # Mantém apenas os campos necessários para construir a métrica deste exemplo.
    case = {"id": sample["id"], "criterion": sample["criterion"], "threshold": sample["threshold"]}
    # Avalia a resposta previamente registrada com o juiz configurado.
    metric = build_quality_metric(case, settings.judge_model)
    metric.measure(LLMTestCase(input=sample["input"], actual_output=sample["actual_output"]))
    # Converte o resultado do juiz em um rótulo comparável ao rótulo humano.
    judge_label = "pass" if metric.is_successful() else "fail"
    human_label = sample["human_label"]
    # Verifica se o juiz automático tomou a mesma decisão do avaliador humano.
    agreed = judge_label == human_label
    agreements += int(agreed)

    print(f"\n{sample['id']}")
    print(f"Human: {human_label.upper()}")
    print(f"Judge: {judge_label.upper()}  score={metric.score:.3f}")
    print(f"Agree: {'YES' if agreed else 'NO'}")
    print(f"Reason: {metric.reason}")

# Calcula a taxa de concordância sem dividir por zero quando não há amostras.
rate = agreements / len(samples) if samples else 0.0
print("\n" + "=" * 78)
print(f"Agreement: {agreements}/{len(samples)} ({rate * 100:.1f}%)")
print("This small set is a teaching example, not enough evidence to claim production calibration.")
