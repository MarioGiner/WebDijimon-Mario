"""Modelo Digimon: entidad principal del CRUD (requisitos 6-10)."""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.digimon_ataque import digimon_ataque

if TYPE_CHECKING:
    from app.models.ataque import Ataque
    from app.models.nivel import Nivel
    from app.models.tipo import Tipo


class Digimon(Base):
    """Digimon del catálogo.

    Obligatorios: numero (único) y nombre (requisito 10).
    Opcionales: descripcion, nivel y tipo. Los ataques son una lista (N:M).
    """

    __tablename__ = "digimon"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[int] = mapped_column(unique=True)
    nombre: Mapped[str] = mapped_column(String(100), index=True)
    descripcion: Mapped[str | None] = mapped_column(Text)

    # Claves foráneas (sí crean columnas). Si se borra el nivel/tipo, quedan a NULL.
    nivel_id: Mapped[int | None] = mapped_column(ForeignKey("nivel.id", ondelete="SET NULL"))
    tipo_id: Mapped[int | None] = mapped_column(ForeignKey("tipo.id", ondelete="SET NULL"))

    # Relaciones (no crean columnas: son la navegación en Python).
    nivel: Mapped["Nivel | None"] = relationship(back_populates="digimones")
    tipo: Mapped["Tipo | None"] = relationship(back_populates="digimones")
    ataques: Mapped[list["Ataque"]] = relationship(
        secondary=digimon_ataque,
        back_populates="digimones",
    )

    def __repr__(self) -> str:
        return f"Digimon(id={self.id}, numero={self.numero}, nombre={self.nombre!r})"
