from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.orm import relationship

from backend.models.profissional_servico import profissional_servico

from backend.database.connection import Base


class Profissional(Base):

    __tablename__ = "profissionais"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    servicos = relationship(
        "Servico",
        secondary=profissional_servico,
        back_populates="profissionais"
    )