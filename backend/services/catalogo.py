from sqlalchemy import select

from backend.database.connection import SessionLocal

from backend.models import Servico, Profissional


def consultar_servicos():

    with SessionLocal() as session:

        query = select(Servico).where(
            Servico.ativo.is_(True)
        )

        servicos = session.scalars(query).all()

        return {
            "servicos": [
                {
                    "id": servico.id,
                    "nome": servico.nome,
                    "preco": float(servico.preco),
                    "duracao": servico.duracao
                }

                for servico in servicos
            ]
        }


def consultar_preco(servico):

    if not isinstance(servico, str):
        return {"erro": "Serviço inválido."}

    nome_servico = servico.lower().strip()

    with SessionLocal() as session:

        query = select(Servico).where(
            Servico.nome == nome_servico,
            Servico.ativo.is_(True)
        )

        resultado = session.scalar(query)

        if resultado is None:

            return {
                "encontrado": False,
                "mensagem": "Serviço não encontrado."
            }

        return {
            "encontrado": True,
            "servico": resultado.nome,
            "preco": float(resultado.preco),
            "moeda": "BRL"
        }


def consultar_profissionais():

    with SessionLocal() as session:

        query = select(Profissional).where(
            Profissional.ativo.is_(True)
        )

        profissionais = session.scalars(query).all()

        return {
            "profissionais": [
                {
                    "id": profissional.id,
                    "nome": profissional.nome,
                    "especialidades": [
                        servico.nome

                        for servico in profissional.servicos

                        if servico.ativo
                    ]
                }

                for profissional in profissionais
            ]
        }