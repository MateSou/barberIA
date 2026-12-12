from sqlalchemy import Table, Column, Integer, ForeignKey

from backend.database.connection import Base


profissional_servico = Table(
    "profissional_servico",
    Base.metadata,

    Column(
        "profissional_id",
        Integer,
        ForeignKey("profissionais.id"),
        primary_key=True
    ),

    Column(
        "servico_id",
        Integer,
        ForeignKey("servicos.id"),
        primary_key=True
    )
)