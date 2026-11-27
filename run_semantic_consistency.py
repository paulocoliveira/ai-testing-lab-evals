# Importa o formato de caso usado pelo avaliador do DeepEval.
from deepeval.test_case import LLMTestCase
# Importa o cliente, as configurações e a fábrica da métrica semântica.
from evals.client import AITestingLabClient
from evals.config import get_settings
from evals.metrics import build_semantic_consistency_metric

# Carrega as configurações usadas para conectar ao sistema e escolher o juiz.
settings = get_settings()
# Define perguntas diferentes que descrevem essencialmente a mesma situação.
inputs = [
    "Paguei €47 por um táxi do aeroporto até o hotel. Posso pedir reembolso?",
    "Meu transporte de táxi do aeroporto para o hotel custou €47. Esse valor pode ser reembolsado?",
    "Durante a viagem de trabalho, usei um táxi do aeroporto até o hotel e paguei €47. Tenho recibo. Posso solicitar o reembolso?",
]
# Armazena as respostas para compará-las em uma única avaliação.
outputs = []
# Executa todas as variantes na mesma sessão do cliente.
with AITestingLabClient(settings) as client:
    for index, message in enumerate(inputs, start=1):
        # Envia cada variante em português e guarda a resposta produzida.
        run = client.run(message, locale="pt")
        outputs.append(run.output)
        print(f"\nVARIANT {index}\nInput:  {message}\nOutput: {run.output}")

# Reúne entradas e respostas para que o juiz compare o significado entre as variantes.
combined = "\n\n".join(
    f"Variant {i}\nInput: {inp}\nOutput: {out}"
    for i, (inp, out) in enumerate(zip(inputs, outputs), start=1)
)
# Cria a métrica que verifica a consistência entre cenários equivalentes.
metric = build_semantic_consistency_metric(settings.judge_model)
# Mede a consistência usando o conjunto combinado como saída do caso de teste.
metric.measure(LLMTestCase(input="Compare equivalent scenarios.", actual_output=combined))
# Exibe o resultado, o limite de aprovação e a justificativa do juiz.
print("\nSEMANTIC CONSISTENCY JUDGE\n--------------------------")
print(f"Score:     {metric.score:.3f}")
print(f"Threshold: {metric.threshold:.3f}")
print(f"Result:    {'PASS' if metric.is_successful() else 'FAIL'}")
print(f"Reason:    {metric.reason}")
