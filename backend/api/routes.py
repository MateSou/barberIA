from flask import Blueprint, request, jsonify, current_app

from requests.exceptions import RequestException

from backend.services.orquestrador import (
    processar_mensagem,
    reiniciar_conversa
)


api = Blueprint("api", __name__, url_prefix="/api")

@api.get("/health")
def health():

    return jsonify({
        "sucesso": True,
        "servico": "BarberIA",
        "status": "online"
    }), 200


@api.post("/mensagem")
def mensagem():

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):

        return jsonify({
            "sucesso": False,
            "erro": "JSON inválido."
        }), 400

    telegram_id = dados.get("telegram_id")
    nome = dados.get("nome")
    mensagem = dados.get("mensagem")

    if (
        not isinstance(telegram_id, str)
        or not telegram_id.isdigit()
        or len(telegram_id) > 30
        or not isinstance(nome, str)
        or not nome.strip()
        or len(nome) > 100
        or not isinstance(mensagem, str)
        or not mensagem.strip()
    ):

        return jsonify({
            "sucesso": False,
            "erro": "Dados obrigatórios ausentes ou inválidos."
        }), 400

    try:

        resultado = processar_mensagem(
            telegram_id=telegram_id,
            nome=nome,
            mensagem=mensagem
        )

        if not resultado["sucesso"]:

            return jsonify(resultado), 400

        return jsonify(resultado), 200

    except RequestException:

        current_app.logger.exception(
            "Falha na comunicação com o Gemini."
        )

        return jsonify({
            "sucesso": False,
            "erro": "Serviço de inteligência artificial indisponível."
        }), 503

    except Exception:

        current_app.logger.exception(
            "Erro ao processar mensagem."
        )

        return jsonify({
            "sucesso": False,
            "erro": "Erro interno do servidor."
        }), 500



@api.post("/conversa/reiniciar")
def reiniciar():

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):

        return jsonify({
            "sucesso": False,
            "erro": "JSON inválido."
        }), 400

    telegram_id = dados.get("telegram_id")
    nome = dados.get("nome")

    if (
        not isinstance(telegram_id, str)
        or not telegram_id.isdigit()
        or len(telegram_id) > 30
        or not isinstance(nome, str)
        or not nome.strip()
        or len(nome) > 100
    ):

        return jsonify({
            "sucesso": False,
            "erro": "Dados obrigatórios ausentes ou inválidos."
        }), 400

    try:

        resultado = reiniciar_conversa(
            telegram_id=telegram_id,
            nome=nome
        )

        return jsonify(resultado), 200

    except Exception:

        current_app.logger.exception(
            "Erro ao reiniciar conversa."
        )

        return jsonify({
            "sucesso": False,
            "erro": "Erro interno do servidor."
        }), 500