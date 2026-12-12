from pprint import pprint

from backend.services.clientes import (
    obter_ou_criar_cliente
)

from backend.services.agendamento import (
    criar_agendamento
)


cliente = obter_ou_criar_cliente(
    telegram_id="123456789",
    nome="Rafael"
)


resultado = criar_agendamento(

    cliente_id=cliente["id"],

    profissional_id=1,

    servico_id=2,

    data="2026-12-11",

    horario="14:00"
)


pprint(resultado)