from datetime import datetime, timezone

from sqlalchemy import (
    ForeignKey,
    String,
    DateTime,
    CheckConstraint
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.database.connection import Base


class Agendamento(Base):

    __tablename__ = "agendamentos"

    __table_args__ = (
        CheckConstraint(
            "fim > inicio",
            name="ck_agendamento_intervalo"
        ),
        CheckConstraint(
            "status IN ('confirmado', 'cancelado', 'concluido')",
            name="ck_agendamento_status"
        )
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("clientes.id"),
        nullable=False
    )

    profissional_id: Mapped[int] = mapped_column(
        ForeignKey("profissionais.id"),
        nullable=False
    )

    servico_id: Mapped[int] = mapped_column(
        ForeignKey("servicos.id"),
        nullable=False
    )

    inicio: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    fim: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="confirmado",
        nullable=False
    )

    data_criacao: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False
    )