"""Modelo Usuario: cuentas para entrar al panel (requisitos 1-5)."""

from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

ROL_ADMIN = "admin"
ROL_USUARIO = "usuario"


class Usuario(Base):
    """Cuenta de acceso al panel.

    La contraseña nunca se guarda en texto plano: solo su hash.
    El rol es "admin" o "usuario"; el registro abierto siempre crea "usuario".
    """

    __tablename__ = "usuario"
    __table_args__ = (
        CheckConstraint(
            f"rol IN ('{ROL_ADMIN}', '{ROL_USUARIO}')",
            name="ck_usuario_rol",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre_usuario: Mapped[str] = mapped_column(String(50), unique=True)
    hash_password: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(20), default=ROL_USUARIO)

    def __repr__(self) -> str:
        return f"Usuario(id={self.id}, nombre_usuario={self.nombre_usuario!r}, rol={self.rol!r})"
