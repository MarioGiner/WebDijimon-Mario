"""Modelo Tipo: catálogo de tipos (requisito 12). Relación 1:N con Digimon."""

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.digimon import Digimon


class Tipo(Base):
    """Tipo de Digimon (Vaccine, Data, Virus...)."""

    __tablename__ = "tipo"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)

    # Lado "1" de la relación 1:N. No crea columnas: usa digimon.tipo_id.
    digimones: Mapped[list["Digimon"]] = relationship(back_populates="tipo")

    def __repr__(self) -> str:
        return f"Tipo(id={self.id}, nombre={self.nombre!r})"
