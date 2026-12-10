"""Crea en la base de datos las tablas que todavía no existan.

Uso (desde la raíz del proyecto, con el venv activado):

    python scripts/crear_tablas.py

Es seguro ejecutarlo varias veces: create_all() no borra ni modifica
tablas existentes. Si cambias un modelo de una tabla que ya existe,
este script NO aplica el cambio (habría que borrar la tabla o usar migraciones).
"""

import sys
from pathlib import Path

# Permite importar el paquete app al ejecutar el script directamente.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import inspect  # noqa: E402

import app.models  # noqa: E402,F401  (registra los modelos en Base.metadata)
from app.db.base import Base  # noqa: E402
from app.db.sesion import engine  # noqa: E402


def main() -> None:
    """Crea las tablas y muestra cuáles hay en la base de datos."""
    Base.metadata.create_all(engine)

    tablas = sorted(inspect(engine).get_table_names())
    print(f"\nTablas en la base de datos ({len(tablas)}): {', '.join(tablas)}")


if __name__ == "__main__":
    main()
