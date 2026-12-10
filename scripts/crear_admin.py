"""Crea un usuario administrador (requisito 4).

Uso (desde la raíz del proyecto, con el venv activado):

    python scripts/crear_tablas.py      # antes, una sola vez
    python scripts/crear_admin.py

Pide el nombre de usuario y la contraseña por teclado. La contraseña no se
muestra al escribirla, no se pasa como argumento (quedaría en el historial
de la terminal) y en la base de datos solo se guarda su hash.
"""

import sys
from getpass import getpass
from pathlib import Path

# Permite importar el paquete app al ejecutar el script directamente.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import inspect, select  # noqa: E402

import app.models  # noqa: E402,F401
from app.db.sesion import SesionLocal, engine  # noqa: E402
from app.models import Usuario  # noqa: E402
from app.models.usuario import ROL_ADMIN  # noqa: E402
from app.services.auth_servicio import (  # noqa: E402
    LONGITUD_MINIMA_PASSWORD,
    generar_hash,
)

LONGITUD_MAXIMA_NOMBRE = 50  # igual que String(50) en el modelo


def pedir_nombre() -> str:
    """Pide un nombre de usuario no vacío y de longitud válida."""
    while True:
        nombre = input("Nombre de usuario del administrador: ").strip()
        if not nombre:
            print("  El nombre no puede estar vacío.")
        elif len(nombre) > LONGITUD_MAXIMA_NOMBRE:
            print(f"  Máximo {LONGITUD_MAXIMA_NOMBRE} caracteres.")
        else:
            return nombre


def pedir_password() -> str:
    """Pide la contraseña dos veces y comprueba que coinciden y su longitud."""
    while True:
        password = getpass("Contraseña: ")
        if len(password) < LONGITUD_MINIMA_PASSWORD:
            print(f"  Mínimo {LONGITUD_MINIMA_PASSWORD} caracteres.")
            continue
        if getpass("Repite la contraseña: ") != password:
            print("  Las contraseñas no coinciden.")
            continue
        return password


def main() -> None:
    """Pide los datos y guarda el administrador si el nombre no está ocupado."""
    if "usuario" not in inspect(engine).get_table_names():
        print("Falta la tabla usuario. Ejecuta primero: python scripts/crear_tablas.py")
        sys.exit(1)

    nombre = pedir_nombre()

    with SesionLocal() as sesion:
        if sesion.scalar(select(Usuario).filter_by(nombre_usuario=nombre)) is not None:
            print(f"Ya existe un usuario llamado '{nombre}'. No se ha creado nada.")
            sys.exit(1)

    password = pedir_password()

    with SesionLocal() as sesion, sesion.begin():
        sesion.add(Usuario(
            nombre_usuario=nombre,
            hash_password=generar_hash(password),
            rol=ROL_ADMIN,
        ))

    print(f"\nAdministrador '{nombre}' creado correctamente.")


if __name__ == "__main__":
    main()
