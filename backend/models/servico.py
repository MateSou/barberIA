from decimal import Decimal

from sqlalchemy import String, Integer, Numeric, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.orm import relationship

from backend.models.profissional_servico import profissional_servico

from backend.database.connection import Base


class Servico(Base):

    __tablename__ = "servicos"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    nome: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    preco: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    duracao: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    profissionais = relationship(
        "Profissional",
        secondary=profissional_servico,
        back_populates="servicos"
    )