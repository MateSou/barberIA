import os
import json
import requests

from copy import deepcopy
from dotenv import load_dotenv

from backend.services.tools import TOOLS, executar_funcao
from backend.services.providers.gemini import obter_system_prompt


load_dotenv()

API_KEY = os.getenv("API_KEY_GROQ")
MODEL = os.getenv("GROQ_MODEL")

print(API_KEY)
print(MODEL)

URL = "https://api.groq.com/openai/v1/chat/completions"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

MAX_INTERACOES_LLM = 10

def converter_schema(schema):

    if isinstance(schema, dict):

        resultado = {}

        for chave, valor in schema.items():

            if chave == "type" and isinstance(valor, str):

                resultado[chave] = valor.lower()

            else:

                resultado[chave] = converter_schema(valor)

        return resultado

    if isinstance(schema, list):

        return [
            converter_schema(item)
            for item in schema
        ]

    return schema


def converter_tools():

    ferramentas = []

    for grupo in TOOLS:

        for declaracao in grupo.get(
            "functionDeclarations", []
        ):

            funcao = deepcopy(declaracao)

            if "parameters" in funcao:

                funcao["parameters"] = converter_schema(
                    funcao["parameters"]
                )

            ferramentas.append({
                "type": "function",
                "function": funcao
            })

    return ferramentas


GROQ_TOOLS = converter_tools()


def converter_historico(historico):

    mensagens = []

    for item in historico or []:

        role = item.get("role")

        if role == "model":
            role = "assistant"

        if role not in ("user", "assistant"):
            continue

        textos = [
            parte["text"]
            for parte in item.get("parts", [])
            if parte.get("text")
            and not parte.get("thought")
        ]

        if textos:

            mensagens.append({
                "role": role,
                "content": "\n".join(textos)
            })

    return mensagens


def criar_payload(mensagem, historico=None):

    mensagens = [
        {
            "role": "system",
            "content": obter_system_prompt()
        }
    ]

    mensagens.extend(
        converter_historico(historico)
    )

    mensagens.append({
        "role": "user",
        "content": mensagem
    })

    payload = {
        "model": MODEL,
        "messages": mensagens,
        "tools": GROQ_TOOLS,
        "tool_choice": "auto",
        "temperature": 0.2,
        "max_completion_tokens": 4096
    }

    return payload


def enviar_requisicao(payload):

    if not API_KEY or not MODEL:

        raise RuntimeError(
            "Configurações da API Groq incompletas."
        )

    response = requests.post(
        URL,
        headers=HEADERS,
        json=payload,
        timeout=30
    )

    if not response.ok:

        print(
            f"[Groq] Erro HTTP {response.status_code}"
        )

        print(f"[Groq] Detalhes: {response.text}")

    response.raise_for_status()

    return response.json()


def gerar_resposta(
    mensagem,
    historico=None,
    contexto=None,
    estado=None
):

    if not isinstance(mensagem, str) or not mensagem.strip():

        raise ValueError("Mensagem inválida.")

    payload = criar_payload(mensagem, historico)

    for tentativa in range(MAX_INTERACOES_LLM):

        print(
            f"[Groq] Interação "
            f"{tentativa + 1}/{MAX_INTERACOES_LLM}"
        )

        dados = enviar_requisicao(payload)

        choices = dados.get("choices", [])

        if not choices:

            raise ValueError(
                "A Groq não retornou respostas."
            )

        resposta = choices[0]["message"]

        chamadas = resposta.get("tool_calls") or []

        # Caso não existam chamadas de ferramentas,
        # retornamos a resposta textual.

        if not chamadas:

            texto = resposta.get("content")

            if not texto:

                raise ValueError(
                    "A Groq não retornou conteúdo textual."
                )

            return texto

        # Adiciona a chamada original ao contexto.

        payload["messages"].append({
            "role": "assistant",
            "content": resposta.get("content"),
            "tool_calls": chamadas
        })

        # Executa as ferramentas solicitadas.

        for chamada in chamadas:

            funcao = chamada["function"]

            nome = funcao["name"]

            try:

                argumentos = json.loads(
                    funcao.get("arguments", "{}")
                )

            except json.JSONDecodeError:

                argumentos = None

            print(f"[Groq - Function Calling] {nome}")
            print(f"[Argumentos] {argumentos}")

            if not isinstance(argumentos, dict):

                resultado = {
                    "erro": "Argumentos inválidos."
                }

            else:

                if (
                    estado is not None
                    and nome == "criar_agendamento"
                ):

                    estado["escrita_iniciada"] = True

                resultado = executar_funcao(
                    nome,
                    argumentos,
                    contexto
                )

            print(f"[Resultado] {resultado}")

            # Envia o resultado da ferramenta à Groq.

            payload["messages"].append({
                "role": "tool",
                "tool_call_id": chamada["id"],
                "content": json.dumps(
                    resultado,
                    ensure_ascii=False
                )
            })

    raise RuntimeError(
        "Limite de interações com a Groq atingido."
    )