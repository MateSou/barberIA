import os
import requests

from dotenv import load_dotenv

from backend.services.providers import gemini, groq


load_dotenv()


LLM_PRINCIPAL = os.getenv(
    "LLM_PRINCIPAL", "gemini"
)

LLM_FALLBACK = os.getenv(
    "LLM_FALLBACK", "groq"
)


PROVEDORES = {
    "gemini": gemini.gerar_resposta,
    "groq": groq.gerar_resposta
}


ERROS_TEMPORARIOS = {
    429,
    500,
    502,
    503,
    504
}


def gerar_resposta(
    mensagem,
    historico=None,
    contexto=None
):

    if LLM_PRINCIPAL not in PROVEDORES:

        raise RuntimeError(
            "Provedor principal inválido."
        )

    if LLM_FALLBACK not in PROVEDORES:

        raise RuntimeError(
            "Provedor alternativo inválido."
        )

    estado = {
        "escrita_iniciada": False
    }

    try:

        print(
            f"[LLM] Provedor principal: {LLM_PRINCIPAL}"
        )

        return PROVEDORES[LLM_PRINCIPAL](
            mensagem,
            historico,
            contexto,
            estado
        )

    except requests.exceptions.RequestException as erro:

        if isinstance(
            erro,
            requests.exceptions.HTTPError
        ):

            if erro.response is None:
                raise

            if (
                erro.response.status_code
                not in ERROS_TEMPORARIOS
            ):

                raise

        elif not isinstance(
            erro,
            (
                requests.exceptions.ConnectionError,
                requests.exceptions.Timeout
            )
        ):

            raise

        if estado["escrita_iniciada"]:

            print(
                "[LLM] Fallback bloqueado: "
                "operação de escrita já iniciada."
            )

            return (
                "Ocorreu uma falha durante o processamento "
                "do seu agendamento. Não foi possível "
                "confirmar o resultado. Entre em contato "
                "com a barbearia antes de tentar novamente."
            )

        if LLM_PRINCIPAL == LLM_FALLBACK:
            raise

        print(f"[LLM] Falha no provedor principal: {erro}")

        print(
            f"[LLM] Acionando Fallback: {LLM_FALLBACK}"
        )

        return PROVEDORES[LLM_FALLBACK](
            mensagem,
            historico,
            contexto,
            estado
        )