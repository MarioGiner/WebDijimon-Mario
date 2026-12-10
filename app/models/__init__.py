"""Modelos ORM (Alternativa A del modelo de datos).

Se importan todos aquí para que, con un solo `import app.models`,
queden registrados en Base.metadata y create_all() cree las 6 tablas.
"""

from app.models.ataque import Ataque
from app.models.digimon import Digimon
from app.models.digimon_ataque import digimon_ataque
from app.models.nivel import Nivel
from app.models.tipo import Tipo
from app.models.usuario import Usuario

__all__ = ["Ataque", "Digimon", "Nivel", "Tipo", "Usuario", "digimon_ataque"]
