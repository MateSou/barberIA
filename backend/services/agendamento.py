from datetime import (
    datetime,
    date,
    time,
    timedelta,
    timezone
)

from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from backend.models import Cliente

from zoneinfo import ZoneInfo

from sqlalchemy import select

from backend.database.connection import SessionLocal

from backend.models import (
    Profissional,
    Servico,
    Agendamento
)

from backend.services.knowledge_base import (
    HORARIOS_FUNCIONAMENTO
)


FUSO_HORARIO = ZoneInfo("America/Sao_Paulo")

INTERVALO_MINUTOS = 15


DIAS_SEMANA = {
    0: "segunda",
    1: "terca",
    2: "quarta",
    3: "quinta",
    4: "sexta",
    5: "sabado",
    6: "domingo"
}

def converter_para_utc(data_hora):

    return data_hora.astimezone(
        timezone.utc
    ).replace(tzinfo=None)

def obter_horario_funcionamento(data_consulta):

    dia_semana = DIAS_SEMANA[
        data_consulta.weekday()
    ]

    horario = HORARIOS_FUNCIONAMENTO.get(
        dia_semana
    )

    if horario is None:
        return None

    abertura = datetime.combine(
        data_consulta,
        time.fromisoformat(horario["abertura"]),
        tzinfo=FUSO_HORARIO
    )

    fechamento = datetime.combine(
        data_consulta,
        time.fromisoformat(horario["fechamento"]),
        tzinfo=FUSO_HORARIO
    )

    return abertura, fechamento


def existe_conflito(inicio, fim, agendamentos):

    for agendamento in agendamentos:

        if (
            inicio < agendamento.fim
            and
            fim > agendamento.inicio
        ):
            return True

    return False

def consultar_disponibilidade(
    profissional_id,
    servico_id,
    data
):

    # 1. Validação dos parâmetros

    if type(profissional_id) is not int:
        return {"erro": "Identificador de profissional inválido."}

    if type(servico_id) is not int:
        return {"erro": "Identificador de serviço inválido."}

    try:

        data_consulta = date.fromisoformat(data)

    except (ValueError, TypeError):

        return {
            "erro": "Data inválida. Utilize o formato AAAA-MM-DD."
        }

    agora = datetime.now(FUSO_HORARIO)

    if data_consulta < agora.date():

        return {
            "erro": "Não é possível consultar uma data passada."
        }

    with SessionLocal() as session:

        # 2. Consulta ao profissional

        profissional = session.get(
            Profissional,
            profissional_id
        )

        if profissional is None or not profissional.ativo:

            return {
                "erro": "Profissional não encontrado ou inativo."
            }

        # 3. Consulta ao serviço

        servico = session.get(
            Servico,
            servico_id
        )

        if servico is None or not servico.ativo:

            return {
                "erro": "Serviço não encontrado ou inativo."
            }

        if servico.duracao <= 0:

            return {
                "erro": "Duração do serviço inválida."
            }

        # 4. Verifica se o profissional realiza o serviço

        if servico not in profissional.servicos:

            return {
                "erro": "O profissional não realiza este serviço."
            }

        # 5. Verifica o funcionamento da barbearia

        horario = obter_horario_funcionamento(
            data_consulta
        )

        if horario is None:

            return {
                "disponivel": False,
                "mensagem": "A barbearia não funciona nesta data.",
                "horarios": []
            }

        abertura, fechamento = horario

        # 6. Consulta aos agendamentos existentes

        query = select(Agendamento).where(

            Agendamento.profissional_id == profissional_id,

            Agendamento.status == "confirmado",

            Agendamento.inicio < converter_para_utc(fechamento),

            Agendamento.fim > converter_para_utc(abertura)
        )

        agendamentos = session.scalars(query).all()

        # 7. Configuração dos intervalos

        duracao = timedelta(
            minutes=servico.duracao
        )

        intervalo = timedelta(
            minutes=INTERVALO_MINUTOS
        )

        horario_atual = abertura

        horarios_disponiveis = []

        # 8. Cálculo dos horários disponíveis

        while horario_atual + duracao <= fechamento:

            inicio = horario_atual

            fim = inicio + duracao

            if inicio >= agora:

                conflito = existe_conflito(
                    converter_para_utc(inicio),
                    converter_para_utc(fim),
                    agendamentos
                )

                if not conflito:

                    horarios_disponiveis.append(inicio.strftime("%H:%M"))

            horario_atual += intervalo

        # 9. Retorno

        return {
            "disponivel": bool(horarios_disponiveis),

            "profissional": {
                "id": profissional.id,
                "nome": profissional.nome
            },

            "servico": {
                "id": servico.id,
                "nome": servico.nome,
                "duracao": servico.duracao
            },

            "data": data_consulta.isoformat(),

            "horarios": horarios_disponiveis
        }


def criar_agendamento(
    cliente_id,
    profissional_id,
    servico_id,
    data,
    horario
):

    # 1. Validação dos identificadores

    identificadores = [
        cliente_id,
        profissional_id,
        servico_id
    ]

    if any(
        type(valor) is not int or valor <= 0
        for valor in identificadores
    ):
        return {"erro": "Identificadores inválidos."}

    # 2. Validação da data e do horário

    try:

        data_consulta = date.fromisoformat(data)

        horario_consulta = time.fromisoformat(horario)

        if data_consulta.isoformat() != data:
            raise ValueError()

        if horario_consulta.strftime("%H:%M") != horario:
            raise ValueError()

    except (ValueError, TypeError):

        return {
            "erro": "Data ou horário inválido."
        }

    inicio = datetime.combine(
        data_consulta,
        horario_consulta,
        tzinfo=FUSO_HORARIO
    )

    # 3. Inicia a sessão

    with SessionLocal() as session:

        try:

            # Bloqueia escritas concorrentes no SQLite

            session.execute(
                text("BEGIN IMMEDIATE")
            )

            # 4. Verifica se o horário já passou

            if inicio <= datetime.now(FUSO_HORARIO):

                return {
                    "erro": "O horário solicitado já passou."
                }

            # 5. Consulta o cliente

            cliente = session.get(
                Cliente,
                cliente_id
            )

            if cliente is None:

                return {
                    "erro": "Cliente não encontrado."
                }

            # 6. Consulta o profissional

            profissional = session.get(
                Profissional,
                profissional_id
            )

            if profissional is None or not profissional.ativo:

                return {
                    "erro": "Profissional indisponível."
                }

            # 7. Consulta o serviço

            servico = session.get(
                Servico,
                servico_id
            )

            if servico is None or not servico.ativo:

                return {
                    "erro": "Serviço indisponível."
                }

            if servico.duracao <= 0:

                return {
                    "erro": "Duração do serviço inválida."
                }

            # 8. Verifica a especialidade

            if servico not in profissional.servicos:

                return {
                    "erro": "O profissional não realiza este serviço."
                }

            # 9. Calcula o horário de término

            fim = inicio + timedelta(
                minutes=servico.duracao
            )

            # 10. Verifica o funcionamento da barbearia

            funcionamento = obter_horario_funcionamento(
                data_consulta
            )

            if funcionamento is None:

                return {
                    "erro": "A barbearia está fechada nesta data."
                }

            abertura, fechamento = funcionamento

            if inicio < abertura or fim > fechamento:

                return {
                    "erro": "Horário fora do período de funcionamento."
                }

            # 11. Verifica o intervalo de 15 minutos

            diferenca = inicio - abertura

            if diferenca % timedelta(minutes=INTERVALO_MINUTOS):

                return {
                    "erro": "Horário de início inválido."
                }

            # 12. Converte os horários para UTC

            inicio_utc = converter_para_utc(inicio)

            fim_utc = converter_para_utc(fim)

            # 13. Verifica conflitos do profissional

            conflito = session.scalar(

                select(Agendamento.id).where(

                    Agendamento.profissional_id == profissional_id,

                    Agendamento.status == "confirmado",

                    Agendamento.inicio < fim_utc,

                    Agendamento.fim > inicio_utc
                ).limit(1)
            )

            if conflito is not None:

                return {
                    "erro": "O horário solicitado não está mais disponível."
                }

            # 14. Verifica conflitos do próprio cliente

            conflito_cliente = session.scalar(

                select(Agendamento.id).where(

                    Agendamento.cliente_id == cliente_id,

                    Agendamento.status == "confirmado",

                    Agendamento.inicio < fim_utc,

                    Agendamento.fim > inicio_utc
                ).limit(1)
            )

            if conflito_cliente is not None:

                return {
                    "erro": "Você já possui um agendamento neste período."
                }

            # 15. Cria o agendamento

            agendamento = Agendamento(

                cliente_id=cliente_id,

                profissional_id=profissional_id,

                servico_id=servico_id,

                inicio=inicio_utc,

                fim=fim_utc,

                status="confirmado"
            )

            session.add(agendamento)

            session.flush()

            resultado = {
                "sucesso": True,
                "agendamento_id": agendamento.id,
                "cliente": cliente.nome,
                "profissional": profissional.nome,
                "servico": servico.nome,
                "preco": float(servico.preco),
                "data": data_consulta.isoformat(),
                "inicio": inicio.strftime("%H:%M"),
                "fim": fim.strftime("%H:%M"),
                "status": "confirmado"
            }

            session.commit()

            return resultado

        except OperationalError:

            session.rollback()

            return {
                "erro": "Não foi possível concluir a operação no banco de dados."
            }