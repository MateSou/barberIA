from backend.services.llm import gerar_resposta

from backend.services.clientes import (
    obter_ou_criar_cliente
)

from backend.services.historico import (
    obter_historico,
    adicionar_interacao,
    limpar_historico
)

CONFIRMACOES = {
    "sim",
    "confirmo",
    "sim, confirmo",
    "pode agendar",
    "confirmar"
}


def mensagem_de_confirmacao(mensagem):

    return mensagem.lower().strip().rstrip(".!") in CONFIRMACOES


def processar_mensagem(telegram_id, nome, mensagem):

    # 1. Validação da mensagem

    if not isinstance(mensagem, str) or not mensagem.strip():

        return {
            "sucesso": False,
            "erro": "Mensagem inválida."
        }

    mensagem = mensagem.strip()

    # 2. Identificação do cliente

    cliente = obter_ou_criar_cliente(
        telegram_id=telegram_id,
        nome=nome
    )

    cliente_id = cliente["id"]

    # 3. Construção do contexto

    contexto = {
        "cliente_id": cliente_id,
        "confirmacao": mensagem_de_confirmacao(mensagem)
    }

    # 4. Recuperação do histórico

    historico = obter_historico(cliente_id)

    # 5. Comunicação com a LLM

    resposta = gerar_resposta(
        mensagem,
        historico,
        contexto
    )

    # 6. Armazenamento da interação

    adicionar_interacao(
        cliente_id,
        mensagem,
        resposta
    )

    # 7. Retorno para a interface

    return {
        "sucesso": True,
        "resposta": resposta
    }


def reiniciar_conversa(telegram_id, nome):

    cliente = obter_ou_criar_cliente(
        telegram_id=telegram_id,
        nome=nome
    )

    limpar_historico(cliente["id"])

    return {
        "sucesso": True,
        "resposta": "Conversa reiniciada com sucesso."
    }