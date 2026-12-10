"""Modelo Ataque: catálogo de ataques especiales (requisito 13). Relación N:M con Digimon."""

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.digimon import Digimon


class Ataque(Base):
    """Ataque especial. Un mismo ataque puede pertenecer a varios Digimon."""

    __tablename__ = "ataque"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)

    # N:M a través de la tabla intermedia digimon_ataque (se referencia por nombre).
    digimones: Mapped[list["Digimon"]] = relationship(
        secondary="digimon_ataque",
        back_populates="ataques",
    )

    def __repr__(self) -> str:
        return f"Ataque(id={self.id}, nombre={self.nombre!r})"
