from decimal import Decimal

from sqlalchemy import select

from backend.database.connection import SessionLocal

from backend.models import Servico, Profissional

from backend.services.knowledge_base import (
    SERVICOS,
    PROFISSIONAIS
)


def popular_servicos(session):

    for nome, dados in SERVICOS.items():

        servico = session.scalar(
            select(Servico).where(Servico.nome == nome)
        )

        if servico is None:

            servico = Servico(
                nome=nome,
                preco=Decimal(str(dados["preco"])),
                duracao=dados["duracao"],
                ativo=True
            )

            session.add(servico)

    session.flush()


def popular_profissionais(session):

    for profissional_id, dados in PROFISSIONAIS.items():

        profissional = session.get(
            Profissional,
            profissional_id
        )

        if profissional is None:

            profissional = Profissional(
                id=profissional_id,
                nome=dados["nome"],
                ativo=True
            )

            session.add(profissional)

            for especialidade in dados["especialidades"]:

                servico = session.scalar(
                    select(Servico).where(
                        Servico.nome == especialidade
                    )
                )

                if servico is None:
                    raise ValueError(
                        f"Serviço não encontrado: {especialidade}"
                    )

                profissional.servicos.append(servico)


def popular_banco():

    with SessionLocal.begin() as session:

        popular_servicos(session)

        popular_profissionais(session)

    print("Banco de dados populado com sucesso.")


if __name__ == "__main__":

    popular_banco()