from copy import deepcopy


HISTORICOS = {}

LIMITE_MENSAGENS = 20


def obter_historico(cliente_id):

    return deepcopy(
        HISTORICOS.get(cliente_id, [])
    )


def adicionar_interacao(cliente_id, mensagem, resposta):

    historico = HISTORICOS.setdefault(
        cliente_id,
        []
    )

    historico.append({
        "role": "user",
        "parts": [
            {"text": mensagem}
        ]
    })

    historico.append({
        "role": "model",
        "parts": [
            {"text": resposta}
        ]
    })

    HISTORICOS[cliente_id] = historico[-LIMITE_MENSAGENS:]


def limpar_historico(cliente_id):

    HISTORICOS.pop(cliente_id, None)