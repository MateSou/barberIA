from backend.services.catalogo import consultar_profissionais

SERVICOS = {
    "corte tradicional": {
        "preco": 40.00,
        "duracao": 30
    },
    "degradê": {
        "preco": 50.00,
        "duracao": 45
    },
    "barba": {
        "preco": 25.00,
        "duracao": 20
    },
    "corte e barba": {
        "preco": 65.00,
        "duracao": 60
    }
}

BARBEARIA = {
    "nome": "Barbearia BarberIA",
    "endereco": {
        "rua": "Rua Palmeiras",
        "numero": 45,
        "bairro": "Centro",
        "cidade": "São Paulo",
        "estado": "SP"
    },
    "contato": {
        "telefone": "(11) 00000-0000",
        "email": "contato@example.com"
    },
    "formas_pagamento": [
        "Pix",
        "Dinheiro",
        "Cartão de crédito",
        "Cartão de débito"
    ]
}

HORARIOS_FUNCIONAMENTO = {
    "segunda": None,

    "terca": {
        "abertura": "09:00",
        "fechamento": "19:00"
    },

    "quarta": {
        "abertura": "09:00",
        "fechamento": "19:00"
    },

    "quinta": {
        "abertura": "09:00",
        "fechamento": "19:00"
    },

    "sexta": {
        "abertura": "09:00",
        "fechamento": "19:00"
    },

    "sabado": {
        "abertura": "09:00",
        "fechamento": "17:00"
    },

    "domingo": None
}

PROFISSIONAIS = {
    1: {
        "nome": "Carlos",
        "especialidades": [
            "degradê",
            "barba"
        ],
        "descricao": "Especialista em cortes modernos e degradê."
    },

    2: {
        "nome": "Pedro",
        "especialidades": [
            "corte tradicional",
            "corte e barba"
        ],
        "descricao": "Especialista em cortes clássicos."
    },

    3: {
        "nome": "Lucas",
        "especialidades": [
            "degradê",
            "corte tradicional",
            "corte e barba"
        ],
        "descricao": "Especialista em cortes modernos e clássicos."
    }
}

POLITICAS = {
    "cancelamento": {
        "antecedencia_minima_horas": 2,
        "descricao": (
            "O cancelamento deve ser realizado com pelo "
            "menos duas horas de antecedência."
        )
    },

    "atraso": {
        "tolerancia_minutos": 15,
        "descricao": (
            "A tolerância máxima para atrasos é de 15 minutos. "
            "Após esse período, o atendimento poderá ser cancelado."
        )
    },

    "sem_agendamento": {
        "permitido": True,
        "descricao": (
            "Atendimentos sem agendamento estão sujeitos "
            "à disponibilidade dos profissionais."
        )
    }
}

FAQ = [
    {
        "pergunta": "A barbearia possui estacionamento?",
        "resposta": "Não possuímos estacionamento próprio."
    },
    {
        "pergunta": "Vocês realizam cortes infantis?",
        "resposta": "Sim, atendemos crianças a partir de 5 anos."
    },
    {
        "pergunta": "Preciso levar algum material?",
        "resposta": "Não, todos os materiais são fornecidos pela barbearia."
    },
    {
        "pergunta": "Posso escolher meu barbeiro?",
        "resposta": "Sim, mediante a disponibilidade do profissional."
    },
    {
        "pergunta": "A barbearia possui Wi-Fi?",
        "resposta": "Sim, disponibilizamos Wi-Fi gratuito aos clientes."
    }
]

def consultar_base_conhecimento(categoria):

    categorias = {
        "endereco": consultar_endereco,
        "contato": consultar_contato,
        "pagamento": consultar_formas_pagamento,
        "horarios": consultar_horarios_funcionamento,
        "profissionais": consultar_profissionais,
        "politicas": consultar_politicas,
        "faq": consultar_faq
    }

    if categoria not in categorias:
        return {
            "erro": "Categoria não encontrada."
        }

    return categorias[categoria]()

def consultar_endereco():
    return BARBEARIA["endereco"]


def consultar_contato():
    return BARBEARIA["contato"]


def consultar_formas_pagamento():
    return {
        "formas_pagamento": BARBEARIA["formas_pagamento"]
    }


def consultar_horarios_funcionamento():
    return HORARIOS_FUNCIONAMENTO



def consultar_politicas():
    return POLITICAS


def consultar_faq():
    return {
        "perguntas_frequentes": FAQ
    }


def consultar_servicos():
    return {
        "servicos": SERVICOS
    }


def consultar_preco(servico):

    if not isinstance(servico, str):
        return {"erro": "Serviço inválido."}

    servico = servico.lower().strip()

    if servico not in SERVICOS:
        return {
            "encontrado": False,
            "mensagem": "Serviço não encontrado."
        }

    return {
        "encontrado": True,
        "servico": servico,
        "preco": SERVICOS[servico]["preco"],
        "moeda": "BRL"
    }

def consultar_base_conhecimento(categoria):

    categorias = {
        "endereco": consultar_endereco,
        "contato": consultar_contato,
        "pagamento": consultar_formas_pagamento,
        "horarios": consultar_horarios_funcionamento,
        "profissionais": consultar_profissionais,
        "politicas": consultar_politicas,
        "faq": consultar_faq
    }

    if categoria not in categorias:
        return {
            "erro": "Categoria não encontrada."
        }

    return categorias[categoria]()