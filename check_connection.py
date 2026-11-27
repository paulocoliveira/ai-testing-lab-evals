# Importa o cliente responsável pela comunicação com a API.
from evals.client import AITestingLabClient
from evals.config import get_settings

# Carrega as configurações de conexão e autenticação.
settings = get_settings()
# Abre o cliente, verifica a API, autentica e executa uma chamada simples.
with AITestingLabClient(settings) as client:
    # Consulta o estado do serviço antes de testar uma execução completa.
    health = client.health()
    # Garante que a sessão esteja autenticada.
    client.login()
    # Envia uma pergunta curta para confirmar que o modelo responde.
    run = client.run("Posso pedir reembolso de um táxi?", locale=settings.locale)

# Exibe os dados que confirmam a conexão e a execução.
print("Connection OK")
print(f"Health: {health}")
print(f"Run ID: {run.run_id}")
print(f"Model: {run.model}")
print(f"Latency: {run.latency_ms} ms")
print(f"Response: {run.output}")
