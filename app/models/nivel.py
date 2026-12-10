"""Modelo Nivel: catálogo de niveles (requisito 11). Relación 1:N con Digimon."""

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:  # solo para el editor; evita importaciones circulares
    from app.models.digimon import Digimon


class Nivel(Base):
    """Nivel evolutivo (Rookie, Champion...).

    `orden` sirve para mostrar el desplegable en orden lógico y no alfabético.
    """

    __tablename__ = "nivel"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)
    orden: Mapped[int]

    # Lado "1" de la relación 1:N. No crea columnas: usa digimon.nivel_id.
    digimones: Mapped[list["Digimon"]] = relationship(back_populates="nivel")

    def __repr__(self) -> str:
        return f"Nivel(id={self.id}, nombre={self.nombre!r}, orden={self.orden})"
