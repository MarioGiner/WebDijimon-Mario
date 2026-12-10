"""Configuración de la aplicación.

Es el ÚNICO módulo que lee variables de entorno (archivo .env).
El resto de la aplicación importa las constantes de aquí.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Carpeta raíz del proyecto (WebDijimon-Mario/), un nivel por encima de app/
RAIZ_PROYECTO = Path(__file__).resolve().parent.parent

# Carga el .env de la raíz del proyecto (si no existe, no pasa nada)
load_dotenv(RAIZ_PROYECTO / ".env")

# URL de conexión. Si .env no la define, se usa un SQLite en la raíz del proyecto.
# Ruta absoluta para que funcione igual se ejecute el programa desde donde se ejecute.
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{RAIZ_PROYECTO / 'dijimon.db'}",
)

# Número de Digimon por página en el listado (requisito 18)
TAMANO_PAGINA: int = int(os.getenv("TAMANO_PAGINA", "10"))
