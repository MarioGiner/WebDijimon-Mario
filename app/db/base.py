"""Clase base de todos los modelos ORM.

Todas las clases de app/models heredan de Base. Así Base.metadata conoce
todas las tablas y puede crearlas con Base.metadata.create_all(engine).
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarativa (estilo SQLAlchemy 2.0). No define columnas propias."""
