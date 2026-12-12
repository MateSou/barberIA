from backend.database.connection import Base, engine

import backend.models


def inicializar_banco():

    Base.metadata.create_all(bind=engine)

    print("Banco de dados inicializado com sucesso.")


if __name__ == "__main__":

    inicializar_banco()