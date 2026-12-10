"""Tabla intermedia digimon_ataque (N:M entre Digimon y Ataque).

Es un objeto Table y no una clase porque solo guarda las dos claves foráneas.
Nunca se usa directamente: el ORM inserta y borra sus filas cuando se
modifica la lista digimon.ataques.
"""

from sqlalchemy import Column, ForeignKey, Table

from app.db.base import Base

digimon_ataque = Table(
    "digimon_ataque",
    Base.metadata,
    Column(
        "digimon_id",
        ForeignKey("digimon.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "ataque_id",
        ForeignKey("ataque.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)
