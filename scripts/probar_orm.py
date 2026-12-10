"""Prueba del ORM: crea las tablas, inserta datos y prueba el CRUD completo.

Uso (desde la raíz del proyecto, con el venv activado):

    python scripts/probar_orm.py

Cada operación imprime primero el SQL que escribirías a mano y después
se ejecuta, de modo que debajo aparece el SQL real (echo=True) para compararlos.

Se puede ejecutar varias veces:
- Solo inserta los registros que falten (no repite UNIQUE).
- Actualizar y borrar trabajan sobre un Digimon temporal (número 9999)
  que se crea y se elimina en cada ejecución; los datos de prueba no cambian.

Ojo: el hash de la contraseña es un texto de relleno. El hash real
lo calculará auth_servicio cuando lo implementemos.
"""

import sys
from pathlib import Path

# Permite importar el paquete app al ejecutar el script directamente.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.orm import Session, selectinload  # noqa: E402

import app.models  # noqa: E402,F401  (registra los modelos en Base.metadata)
from app.db.base import Base  # noqa: E402
from app.db.sesion import SesionLocal, engine  # noqa: E402
from app.models import Ataque, Digimon, Nivel, Tipo, Usuario  # noqa: E402
from app.models.usuario import ROL_ADMIN  # noqa: E402

NUMERO_TEMPORAL = 9999

# (numero, nombre, nivel, tipo, ataques)
DIGIMON_DE_PRUEBA = [
    (1, "Agumon", "Rookie", "Vaccine", ["Pepper Breath"]),
    (2, "Gabumon", "Rookie", "Data", ["Blue Blaster"]),
    (3, "Greymon", "Champion", "Vaccine", ["Nova Blast"]),
    (4, "Garurumon", "Champion", "Data", ["Howling Blaster"]),
]
ORDEN_NIVELES = {"Rookie": 3, "Champion": 4}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def titulo(texto: str, sql_a_mano: str) -> None:
    """Imprime la cabecera de una operación y el SQL que escribirías a mano."""
    print(f"\n{'=' * 70}\n{texto}\n{'=' * 70}")
    print("--- SQL a mano ---")
    print(sql_a_mano.strip())
    print("--- SQL generado por SQLAlchemy (echo=True) ---")


def obtener_o_crear(sesion: Session, modelo, **campos):
    """Devuelve el registro con esos campos o crea uno nuevo si no existe."""
    filtro = {k: v for k, v in campos.items() if k == "nombre"}
    existente = sesion.scalar(select(modelo).filter_by(**filtro))
    if existente is not None:
        return existente
    nuevo = modelo(**campos)
    sesion.add(nuevo)
    return nuevo


# ---------------------------------------------------------------------------
# 1. Crear tablas e insertar
# ---------------------------------------------------------------------------

def crear_tablas() -> None:
    """Crea las tablas que no existan (no modifica las que ya existen)."""
    print("\n===== CREATE TABLE =====")
    Base.metadata.create_all(engine)


def insertar_datos_de_prueba() -> None:
    """Inserta el usuario de prueba y los Digimon que falten, con su catálogo."""
    print("\n===== INSERT (solo lo que falte) =====")
    with SesionLocal() as sesion, sesion.begin():
        if sesion.scalar(select(Usuario).filter_by(nombre_usuario="admin_prueba")) is None:
            sesion.add(Usuario(
                nombre_usuario="admin_prueba",
                hash_password="HASH-DE-RELLENO-no-es-una-contrasena",
                rol=ROL_ADMIN,
            ))

        for numero, nombre, nivel, tipo, ataques in DIGIMON_DE_PRUEBA:
            if sesion.scalar(select(Digimon).filter_by(numero=numero)) is not None:
                continue
            sesion.add(Digimon(
                numero=numero,
                nombre=nombre,
                nivel=obtener_o_crear(sesion, Nivel, nombre=nivel, orden=ORDEN_NIVELES[nivel]),
                tipo=obtener_o_crear(sesion, Tipo, nombre=tipo),
                ataques=[obtener_o_crear(sesion, Ataque, nombre=a) for a in ataques],
            ))
            sesion.flush()  # para que el siguiente obtener_o_crear vea lo recién añadido


# ---------------------------------------------------------------------------
# 2. Listar todos
# ---------------------------------------------------------------------------

def listar_todos() -> None:
    """Lista todos los Digimon ordenados por número, con su nivel."""
    titulo("LISTAR TODOS (ordenados por número, con su nivel)", """
SELECT d.numero, d.nombre, n.nombre AS nivel
FROM digimon d
LEFT JOIN nivel n ON n.id = d.nivel_id
ORDER BY d.numero;
""")
    with SesionLocal() as sesion:
        consulta = (
            select(Digimon)
            .options(selectinload(Digimon.nivel))  # evita el N+1 al leer d.nivel
            .order_by(Digimon.numero)
        )
        digimones = sesion.scalars(consulta).all()
        print("--- Resultado ---")
        for d in digimones:
            nivel = d.nivel.nombre if d.nivel else "(sin nivel)"
            print(f"  #{d.numero:<4} {d.nombre:<12} {nivel}")


# ---------------------------------------------------------------------------
# 3. Buscar por nombre (texto parcial, requisito 15)
# ---------------------------------------------------------------------------

def buscar_por_nombre(texto: str) -> None:
    """Busca Digimon cuyo nombre contenga `texto`, sin distinguir mayúsculas."""
    titulo(f"BUSCAR POR NOMBRE: '{texto}'", f"""
SELECT * FROM digimon
WHERE LOWER(nombre) LIKE LOWER('%{texto}%')
ORDER BY nombre;
""")
    with SesionLocal() as sesion:
        consulta = (
            select(Digimon)
            .where(Digimon.nombre.ilike(f"%{texto}%"))
            .order_by(Digimon.nombre)
        )
        digimones = sesion.scalars(consulta).all()
        print("--- Resultado ---")
        for d in digimones:
            print(f"  #{d.numero:<4} {d.nombre}")


# ---------------------------------------------------------------------------
# 4. Filtrar por nivel (JOIN, requisito 16)
# ---------------------------------------------------------------------------

def filtrar_por_nivel(nombre_nivel: str) -> None:
    """Lista los Digimon de un nivel, haciendo JOIN con la tabla nivel."""
    titulo(f"FILTRAR POR NIVEL: '{nombre_nivel}' (JOIN)", f"""
SELECT d.*
FROM digimon d
JOIN nivel n ON n.id = d.nivel_id
WHERE n.nombre = '{nombre_nivel}'
ORDER BY d.numero;
""")
    with SesionLocal() as sesion:
        consulta = (
            select(Digimon)
            .join(Digimon.nivel)  # el ON lo deduce de la relationship
            .where(Nivel.nombre == nombre_nivel)
            .order_by(Digimon.numero)
        )
        digimones = sesion.scalars(consulta).all()
        print("--- Resultado ---")
        for d in digimones:
            print(f"  #{d.numero:<4} {d.nombre}")


# ---------------------------------------------------------------------------
# 5. Actualizar
# ---------------------------------------------------------------------------

def crear_digimon_temporal() -> None:
    """Crea el Digimon temporal (con un ataque) sobre el que se prueba UPDATE y DELETE."""
    print("\n===== Preparación: crear Digimon temporal =====")
    with SesionLocal() as sesion, sesion.begin():
        if sesion.scalar(select(Digimon).filter_by(numero=NUMERO_TEMPORAL)) is not None:
            return  # quedó de una ejecución interrumpida
        sesion.add(Digimon(
            numero=NUMERO_TEMPORAL,
            nombre="Temporalmon",
            ataques=[obtener_o_crear(sesion, Ataque, nombre="Pepper Breath")],
        ))


def actualizar() -> None:
    """Cambia el nombre y la descripción del Digimon temporal."""
    titulo("ACTUALIZAR el Digimon temporal", f"""
BEGIN;
UPDATE digimon
SET nombre = 'Temporalmon X', descripcion = 'Modificado'
WHERE numero = {NUMERO_TEMPORAL};
COMMIT;
""")
    with SesionLocal() as sesion, sesion.begin():
        d = sesion.scalars(select(Digimon).filter_by(numero=NUMERO_TEMPORAL)).one()
        d.nombre = "Temporalmon X"       # solo se cambian atributos:
        d.descripcion = "Modificado"     # el UPDATE lo genera el commit


# ---------------------------------------------------------------------------
# 6. Borrar
# ---------------------------------------------------------------------------

def borrar() -> None:
    """Borra el Digimon temporal (y sus filas en digimon_ataque)."""
    titulo("BORRAR el Digimon temporal", f"""
BEGIN;
DELETE FROM digimon_ataque
WHERE digimon_id = (SELECT id FROM digimon WHERE numero = {NUMERO_TEMPORAL});
DELETE FROM digimon WHERE numero = {NUMERO_TEMPORAL};
COMMIT;
""")
    with SesionLocal() as sesion, sesion.begin():
        d = sesion.scalars(select(Digimon).filter_by(numero=NUMERO_TEMPORAL)).one()
        sesion.delete(d)


if __name__ == "__main__":
    crear_tablas()
    insertar_datos_de_prueba()
    listar_todos()
    buscar_por_nombre("mon")
    buscar_por_nombre("GARU")
    filtrar_por_nivel("Champion")
    crear_digimon_temporal()
    actualizar()
    borrar()
    listar_todos()
