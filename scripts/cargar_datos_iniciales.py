"""Carga los catálogos iniciales: niveles, tipos y ataques.

Uso (desde la raíz del proyecto, con el venv activado):

    python scripts/crear_tablas.py              # antes, una sola vez
    python scripts/cargar_datos_iniciales.py

Es seguro ejecutarlo varias veces: solo inserta lo que falte (busca por nombre).
Si un nivel ya existe con otro `orden`, se corrige.
Para añadir datos, basta con ampliar las listas de abajo y volver a ejecutarlo.
"""

import sys
from pathlib import Path

# Permite importar el paquete app al ejecutar el script directamente.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import inspect, select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

import app.models  # noqa: E402,F401
from app.db.sesion import SesionLocal, engine  # noqa: E402
from app.models import Ataque, Nivel, Tipo  # noqa: E402

# (nombre, orden) - el orden decide cómo aparece en el desplegable
NIVELES = [
    ("Fresh", 1),
    ("In-Training", 2),
    ("Rookie", 3),
    ("Champion", 4),
    ("Ultimate", 5),
    ("Mega", 6),
    ("Armor", 7),
]

TIPOS = ["Vaccine", "Data", "Virus", "Free"]

ATAQUES = [
    "Pepper Breath",
    "Nova Blast",
    "Blue Blaster",
    "Howling Blaster",
    "Boom Bubble",
    "Air Shot",
    "Poison Ivy",
    "Super Shocker",
    "Spiral Twister",
    "Marching Fishes",
]


def cargar_niveles(sesion: Session) -> int:
    """Inserta los niveles que falten y corrige el orden de los existentes."""
    existentes = {n.nombre: n for n in sesion.scalars(select(Nivel))}
    nuevos = 0
    for nombre, orden in NIVELES:
        nivel = existentes.get(nombre)
        if nivel is None:
            sesion.add(Nivel(nombre=nombre, orden=orden))
            nuevos += 1
        elif nivel.orden != orden:
            nivel.orden = orden
    return nuevos


def cargar_por_nombre(sesion: Session, modelo, nombres: list[str]) -> int:
    """Inserta en la tabla de `modelo` los nombres que todavía no existan."""
    existentes = set(sesion.scalars(select(modelo.nombre)))
    faltan = [nombre for nombre in nombres if nombre not in existentes]
    sesion.add_all(modelo(nombre=nombre) for nombre in faltan)
    return len(faltan)


def main() -> None:
    """Carga los tres catálogos en una única transacción."""
    tablas = set(inspect(engine).get_table_names())
    if not {"nivel", "tipo", "ataque"} <= tablas:
        print("Faltan tablas. Ejecuta primero: python scripts/crear_tablas.py")
        sys.exit(1)

    with SesionLocal() as sesion, sesion.begin():
        n_niveles = cargar_niveles(sesion)
        n_tipos = cargar_por_nombre(sesion, Tipo, TIPOS)
        n_ataques = cargar_por_nombre(sesion, Ataque, ATAQUES)

    print(
        f"\nInsertados: {n_niveles} niveles, {n_tipos} tipos, {n_ataques} ataques "
        "(0 = ya existían)."
    )


if __name__ == "__main__":
    main()
