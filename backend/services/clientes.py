from sqlalchemy.dialects.sqlite import insert

from sqlalchemy import select

from backend.database.connection import SessionLocal

from backend.models import Cliente


def obter_ou_criar_cliente(telegram_id, nome):

    telegram_id = str(telegram_id)

    with SessionLocal.begin() as session:

        comando = insert(Cliente).values(
            telegram_id=telegram_id,
            nome=nome
        )

        comando = comando.on_conflict_do_nothing(
            index_elements=["telegram_id"]
        )

        session.execute(comando)

        cliente = session.scalar(
            select(Cliente).where(
                Cliente.telegram_id == telegram_id
            )
        )

        return {
            "id": cliente.id,
            "nome": cliente.nome,
            "telegram_id": cliente.telegram_id
        }