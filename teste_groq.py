from backend.services.providers.groq import gerar_resposta


resposta = gerar_resposta(
    "Quanto custa um degradê na barbearia?"
)

print(resposta)