import traceback

from backend.services.orquestrador import (
    processar_mensagem,
    reiniciar_conversa
)


TELEGRAM_ID = "123456789"

NOME = "Rafael"


while True:

    mensagem = input("Cliente: ")

    if mensagem.lower() == "sair":
        break

    try:

        if mensagem.lower() == "limpar":

            resultado = reiniciar_conversa(
                TELEGRAM_ID,
                NOME
            )

        else:

            resultado = processar_mensagem(
                TELEGRAM_ID,
                NOME,
                mensagem
            )

        if resultado["sucesso"]:

            print(f"BarberIA: {resultado['resposta']}")

        else:

            print(f"Erro: {resultado['erro']}")

    except Exception:

        traceback.print_exc()