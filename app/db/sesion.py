"""Engine y fábrica de sesiones.

- engine: la conexión a la base de datos (se crea una sola vez).
- SesionLocal: fábrica de Session. Cada operación abre una sesión y la cierra:

      with SesionLocal() as sesion, sesion.begin():
          ...   # COMMIT al salir bien, ROLLBACK si salta una excepción
"""

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app.config import DATABASE_URL

# echo=True: imprime cada sentencia SQL por consola (útil mientras aprendes).
engine: Engine = create_engine(DATABASE_URL, echo=True)

# Fábrica de sesiones ligada al engine.
SesionLocal = sessionmaker(bind=engine)


if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def _activar_claves_foraneas(conexion_dbapi, _registro) -> None:
        """Activa la comprobación de claves foráneas en SQLite.

        SQLite NO comprueba las FOREIGN KEY por defecto: hay que ejecutar
        PRAGMA foreign_keys=ON en cada conexión nueva. MariaDB/MySQL no
        necesitan esto, por eso solo se registra si el dialecto es sqlite.
        """
        cursor = conexion_dbapi.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
