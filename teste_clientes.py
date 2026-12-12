from pprint import pprint

from backend.services.clientes import (
    obter_ou_criar_cliente
)


cliente = obter_ou_criar_cliente(
    telegram_id="123456789",
    nome="Rafael"
)

pprint(cliente)