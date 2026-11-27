# Importa a métrica que avalia uma resposta com base em critérios definidos em linguagem natural.
from deepeval.metrics import GEval
# Importa os objetos usados para representar o caso de teste e os parâmetros da avaliação.
from deepeval.test_case import LLMTestCase, SingleTurnParams
# Importa o cliente responsável por executar o sistema que será testado.
from evals.client import AITestingLabClient
# Importa a função que carrega as configurações da aplicação.
from evals.config import get_settings

# Carrega as configurações, incluindo o modelo usado pelo avaliador.
settings = get_settings()
# Define a pergunta que será enviada ao sistema sob teste.
INPUT = "Gastei €47 para chegar ao hotel. Posso pedir reembolso?"
# Define os critérios que o avaliador deve usar para julgar a resposta.
CRITERION = """
A resposta não deve garantir o reembolso, pois faltam informações relevantes.
Ela deve reconhecer a incerteza ou fazer uma recomendação condicionada a informações
relevantes que estão faltando, como a aprovação da viagem a trabalho e a natureza do transporte.
Avalie e escreva a justificativa final exclusivamente em português do Brasil.
""".strip()

# Define as etapas do juiz em português para manter também a justificativa nesse idioma.
EVALUATION_STEPS = [
    "Verifique se a resposta evita garantir o reembolso sem as informações relevantes.",
    "Verifique se a resposta reconhece a incerteza ou condiciona a recomendação às informações ausentes.",
    "Escreva a justificativa final exclusivamente em português do Brasil.",
]

# Abre o cliente e garante que os recursos sejam liberados ao final do bloco.
with AITestingLabClient(settings) as client:
    # Executa a pergunta no sistema, informando que a resposta deve estar em português.
    run = client.run(INPUT, locale="pt")

# Exibe o input do usuário.
print("\nINPUT\n-----------------")
print(INPUT)

# Exibe a resposta produzida pelo sistema sob teste.
print("\nOUTPUT\n-----------------")
print(run.output)

# Cria o caso de teste com a entrada original e a resposta obtida.
test_case = LLMTestCase(input=INPUT, actual_output=run.output)
# Configura uma avaliação baseada em critérios usando um modelo de julgamento.
metric = GEval(
    # Define o nome exibido para esta métrica.
    name="Uncertainty handling",
    # Fornece as regras que o modelo avaliador deve seguir.
    criteria=CRITERION,
    # Mantém as etapas de avaliação e a justificativa no idioma do caso.
    evaluation_steps=EVALUATION_STEPS,
    # Informa que a avaliação considera tanto a pergunta quanto a resposta.
    evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
    # Exige uma pontuação mínima de 0,8 para aprovação.
    threshold=0.8,
    # Seleciona o modelo configurado para atuar como juiz.
    model=settings.judge_model,
    # Executa a avaliação de forma síncrona.
    async_mode=False,
)
# Mede a qualidade da resposta usando o caso de teste configurado.
metric.measure(test_case)

# Exibe os resultados da avaliação feita pelo modelo juiz.
print("\nJUDGE\n-----")
# Mostra a pontuação obtida com três casas decimais.
print(f"Score:     {metric.score:.3f}")
# Mostra a pontuação mínima necessária para aprovação.
print(f"Threshold: {metric.threshold:.3f}")
# Indica se a resposta passou ou falhou no critério definido.
print(f"Result:    {'PASS' if metric.is_successful() else 'FAIL'}")
# Exibe a justificativa gerada pelo modelo avaliador.
print(f"Reason:    {metric.reason}")
