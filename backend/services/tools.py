from backend.services.catalogo import (
    consultar_servicos,
    consultar_preco
)

from backend.services.agendamento import criar_agendamento

from backend.services.agendamento import (
    consultar_disponibilidade
)

from backend.services.knowledge_base import (
    consultar_base_conhecimento
)

TOOLS = [
    {
        "functionDeclarations": [

        {
        "name": "criar_agendamento",

        "description": (
            "Registra um agendamento após o cliente "
            "confirmar explicitamente os detalhes da reserva. "
            "Utilize somente horários previamente consultados."
        ),

        "parameters": {

            "type": "OBJECT",

            "properties": {

                "profissional_id": {
                    "type": "INTEGER",
                    "description": "Identificador do profissional."
                },

                "servico_id": {
                    "type": "INTEGER",
                    "description": "Identificador do serviço."
                },

                "data": {
                    "type": "STRING",
                    "description": "Data no formato AAAA-MM-DD."
                },

                "horario": {
                    "type": "STRING",
                    "description": "Horário de início no formato HH:MM."
                }
            },

            "required": [
                "profissional_id",
                "servico_id",
                "data",
                "horario"
            ]
        }
    },

        {
    "name": "consultar_disponibilidade",

    "description": (
        "Consulta os horários disponíveis de um único "
        "profissional para um único serviço em uma única data. "
        "Para consultar múltiplas datas ou profissionais, "
        "realize chamadas separadas para cada combinação."
    ),

    "parameters": {
        "type": "OBJECT",

        "properties": {

            "profissional_id": {
                "type": "INTEGER",
                "description": "Identificador do profissional."
            },

            "servico_id": {
                "type": "INTEGER",
                "description": "Identificador do serviço."
            },

            "data": {
                "type": "STRING",
                "description": (
                    "Uma única data no formato AAAA-MM-DD. "
                    "Exemplo: 2026-12-11. "
                    "Nunca envie múltiplas datas, listas, "
                    "intervalos ou valores separados por vírgula."
                )
            }
        },

        "required": [
            "profissional_id",
            "servico_id",
            "data"
        ]
    }
},

            {
                "name": "consultar_base_conhecimento",

                "description": (
                    "Consulta informações institucionais da barbearia, "
                    "como endereço, contato, formas de pagamento, "
                    "horários de funcionamento, profissionais, "
                    "políticas e perguntas frequentes."
                ),

                "parameters": {
                    "type": "OBJECT",

                    "properties": {
                        "categoria": {
                            "type": "STRING",

                            "description": "Categoria da informação desejada.",

                            "enum": [
                                "endereco",
                                "contato",
                                "pagamento",
                                "horarios",
                                "profissionais",
                                "politicas",
                                "faq"
                            ]
                        }
                    },

                    "required": ["categoria"]
                }
            },
            {
                "name": "consultar_servicos",
                "description": (
                    "Consulta todos os serviços oferecidos pela "
                    "barbearia, incluindo preços e duração."
                )
            },
            {
                "name": "consultar_preco",
                "description": (
                    "Consulta o preço de um serviço específico "
                    "oferecido pela barbearia."
                ),
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "servico": {
                            "type": "STRING",
                            "description": "Nome do serviço solicitado."
                        }
                    },
                    "required": ["servico"]
                }
            }
        ]
    }
]


FUNCOES_DISPONIVEIS = {
    "consultar_servicos": consultar_servicos,
    "consultar_preco": consultar_preco,
    "consultar_base_conhecimento": consultar_base_conhecimento,
    "consultar_disponibilidade": consultar_disponibilidade,
    "criar_agendamento": criar_agendamento,
}

FUNCOES_AUTENTICADAS = {
    "criar_agendamento"
}


def executar_funcao(nome, argumentos, contexto=None):

    if nome not in FUNCOES_DISPONIVEIS:

        return {
            "erro": "Função não disponível."
        }

    if not isinstance(argumentos, dict):

        return {
            "erro": "Argumentos inválidos."
        }

    argumentos = argumentos.copy()

    if nome in FUNCOES_AUTENTICADAS:

        if not contexto or not contexto.get("cliente_id"):

            return {
                "erro": "Cliente não identificado."
            }

        # Identidade fornecida exclusivamente pelo backend

        argumentos["cliente_id"] = contexto["cliente_id"]

    funcao = FUNCOES_DISPONIVEIS[nome]

    try:

        return funcao(**argumentos)

    except TypeError:

        return {
            "erro": "Parâmetros da função inválidos."
        }