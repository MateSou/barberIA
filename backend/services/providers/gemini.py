import os
import requests

from dotenv import load_dotenv
from backend.services.prompt import SYSTEM_PROMPT
from backend.services.tools import TOOLS, executar_funcao

from datetime import datetime
from zoneinfo import ZoneInfo

load_dotenv()


API_KEY = os.getenv("API_KEY_GEM")
MODEL = os.getenv("GEMINI_MODEL")

URL = (
    "https://generativelanguage.googleapis.com/"
    f"v1beta/models/{MODEL}:generateContent"
)

HEADERS = {
    "Content-Type": "application/json",
    "X-goog-api-key": API_KEY
}


def criar_payload(mensagem, historico=None):

    contents = list(historico) if historico else []

    contents.append({
        "role": "user",
        "parts": [
            {
                "text": mensagem
            }
        ]
    })

    payload = {
        "system_instruction": {
            "parts": [
                {
                    "text": obter_system_prompt()
                }
            ]
        },

        "contents": contents,

        "tools": TOOLS,

        "toolConfig": {
            "functionCallingConfig": {
                "mode": "AUTO"
            }
        }
    }

    return payload


def enviar_requisicao(payload):
    """
    Envia uma requisição HTTP à API do Gemini
    e retorna sua resposta em formato de dicionário.
    """

    if not API_KEY or not MODEL:
        raise RuntimeError(
            "As configurações da API Gemini estão incompletas."
        )

    response = requests.post(
        URL,
        headers=HEADERS,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def extrair_resposta(dados):
    """
    Extrai o conteúdo textual retornado pela LLM.
    """

    candidates = dados.get("candidates", [])

    if not candidates:
        raise ValueError("A LLM não retornou candidatos.")

    content = candidates[0].get("content", {})
    parts = content.get("parts", [])

    textos = [
        parte["text"]
        for parte in parts
        if parte.get("text") and not parte.get("thought")
    ]

    if not textos:
        raise ValueError("A LLM não retornou conteúdo textual.")

    return "\n".join(textos)


def gerar_resposta(mensagem, historico=None, contexto=None, estado=None):

    if not isinstance(mensagem, str) or not mensagem.strip():
        raise ValueError("Mensagem inválida.")

    payload = criar_payload(mensagem, historico)

    for tentativa in range(10):

        dados = enviar_requisicao(payload)

        chamadas = extrair_chamadas(dados)

        # Caso não exista uma chamada de função,
        # retornamos a resposta textual.

        if not chamadas:
            return extrair_resposta(dados)

        # Adiciona a resposta original da LLM ao contexto.

        content = dados["candidates"][0]["content"]

        payload["contents"].append(content)

        resultados = []

        # Executa as funções solicitadas pela LLM.

        for chamada in chamadas:

            nome = chamada["name"]

            argumentos = chamada.get("args", {})

            print(f"[Function Calling] {nome}")
            print(f"[Argumentos] {argumentos}")

            if estado is not None and nome == "criar_agendamento":
                estado["escrita_iniciada"] = True

            resultado = executar_funcao(nome, argumentos, contexto)

            print(f"[Resultado] {resultado}")

            resposta_funcao = {
                "name": nome,
                "response": resultado
            }

            if "id" in chamada:
                resposta_funcao["id"] = chamada["id"]

            resultados.append({
                "functionResponse": resposta_funcao
            })

        # Adiciona os resultados das funções ao contexto.

        payload["contents"].append({
            "role": "user",
            "parts": resultados
        })

    raise RuntimeError(
        "Limite de interações com a LLM atingido."
    )

def extrair_chamadas(dados):

    candidates = dados.get("candidates", [])

    if not candidates:
        raise ValueError("A LLM não retornou candidatos.")

    content = candidates[0].get("content", {})

    parts = content.get("parts", [])

    chamadas = []

    for parte in parts:

        if "functionCall" in parte:

            chamadas.append(parte["functionCall"])

    return chamadas

def obter_system_prompt():

    agora = datetime.now(
        ZoneInfo("America/Sao_Paulo")
    )

    return SYSTEM_PROMPT + f"""

CONTEXTO TEMPORAL:

Data atual: {agora.strftime("%Y-%m-%d")}
Horário atual: {agora.strftime("%H:%M")}
Dia da semana: {agora.isoweekday()} (segunda=1, domingo=7)
Fuso horário: America/Sao_Paulo

Utilize essas informações para interpretar expressões
temporais como hoje, amanhã e próxima semana.
"""