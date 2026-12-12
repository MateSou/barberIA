import os
import httpx

from dotenv import load_dotenv


load_dotenv()

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:5000/api"
).rstrip("/")


async def enviar_requisicao(endpoint, payload):

    try:

        async with httpx.AsyncClient(
            timeout=180.0
        ) as client:

            response = await client.post(
                f"{BACKEND_URL}/{endpoint}",
                json=payload
            )

        resultado = response.json()

        return resultado

    except httpx.RequestError:

        return {
            "sucesso": False,
            "erro": "Não foi possível conectar ao BarberIA."
        }

    except ValueError:

        return {
            "sucesso": False,
            "erro": "Resposta inválida do servidor."
        }


async def enviar_mensagem(telegram_id, nome, mensagem):

    payload = {
        "telegram_id": str(telegram_id),
        "nome": nome,
        "mensagem": mensagem
    }

    return await enviar_requisicao(
        "mensagem",
        payload
    )


async def reiniciar_conversa(telegram_id, nome):

    payload = {
        "telegram_id": str(telegram_id),
        "nome": nome
    }

    return await enviar_requisicao(
        "conversa/reiniciar",
        payload
    )