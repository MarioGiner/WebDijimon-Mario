# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)

## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Fase actual: Fase 2 - Modelos, conexión y scripts de datos (cerrada)
- Última actualización: 10/12/2026

## 1b. Requisitos funcionales
Usuarios y acceso
1. Login con usuario y contraseña para entrar al panel.
2. Dos roles: administrador y usuario normal.
3. Registro abierto; las cuentas creadas ahí son siempre de usuario normal.
4. Al menos un administrador inicial creado con un script; nadie puede registrarse como admin desde la app.
5. El usuario puede cerrar sesión.

Digimon (CRUD)
6. Cada Digimon tiene: número (único), nombre, nivel, tipo, descripción y ataques especiales.
7. El administrador puede crear, editar y borrar Digimon.
8. El usuario normal solo consulta listado y detalle; no ve los botones de crear/editar/borrar.
9. Confirmación antes de borrar.
10. Validación: número y nombre obligatorios; el número no se puede repetir.

Tablas relacionadas
11. Nivel: tabla aparte, 1:N con Digimon.
12. Tipo: tabla aparte, 1:N con Digimon.
13. Ataque: tabla aparte, N:M con Digimon (tabla intermedia).
14. Formulario: nivel y tipo con desplegable; ataques con selección múltiple.

Búsqueda y listado
15. Búsqueda por nombre con texto parcial ("agu" encuentra "Agumon").
16. Filtros por nivel y tipo, combinables con la búsqueda.
17. Ordenación como mínimo por número y por nombre.
18. Resultados paginados (N por página, botones anterior/siguiente).

## 2. Versiones (OBLIGATORIO RESPETAR)
- Python: 3.12.3
- Flet: 1.0.4 (instalada con pip, fijada en requirements.txt)
- SQLAlchemy: 2.0.57, estilo 2.0 (DeclarativeBase, Mapped, mapped_column, select())
- python-dotenv: 1.2.4 (ya instalada como dependencia de Flet)
- Base de datos actual: SQLite, archivo dijimon.db en la raíz del proyecto (valor por defecto si .env no define DATABASE_URL)  |  Futuro: MariaDB/MySQL
- Sistema operativo / editor: Linux / VS Code

## 3. PROHIBIDO (sintaxis antigua)
- Flet: ft.app(target=main), ElevatedButton, ft.colors, error_text, page.go, page.open, Dropdown on_change
- SQLAlchemy: declarative_base(), session.query(), sintaxis 1.x
- Si no estás seguro de que algo exista en mi versión, dímelo. No lo inventes.

## 4. Estructura de carpetas (objetivo)
```
WebDijimon-Mario/
├── .env                      (no se sube: DATABASE_URL real, claves)
├── .env.example              (plantilla sin valores reales)
├── .gitignore
├── requirements.txt
├── main.py                   (punto de entrada)
├── app/
│   ├── config.py             (lee .env: URL de BD, tamaño de página)        [HECHO]
│   ├── estado.py             (usuario con sesión iniciada)
│   ├── db/                   (base.py: DeclarativeBase; sesion.py: engine y SesionLocal)   [HECHO]
│   ├── models/               (usuario, nivel, tipo, ataque, digimon, digimon_ataque)       [HECHO]
│   ├── schemas/              (dataclasses que viajan a la interfaz; sin hash)
│   ├── repositories/         (usuario, digimon, catalogo: únicas consultas SQL)
│   ├── services/             (auth_servicio, digimon_servicio: reglas, validación, permisos)   [auth_servicio: solo hash]
│   ├── views/                (login, registro, listado, detalle, formulario)
│   └── components/           (barra_superior, barra_busqueda, fila_digimon, paginador, dialogo_confirmacion)
└── scripts/                  (probar_orm, crear_tablas, cargar_datos_iniciales, crear_admin)   [HECHO]
```
Dependencias: views/components → services → repositories → models + db → config. schemas los usan todas las capas.
- Lo de app/ se importa; lo de scripts/ se ejecuta (`python scripts/xxx.py` desde la raíz, con el venv activado).
- app/models/__init__.py importa todos los modelos: basta `import app.models` para registrarlos en Base.metadata.

## 5. Modelo de datos (Alternativa A - mínimo normalizado)
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| usuario | id PK, nombre_usuario (único, obligatorio), hash_password, rol ("admin" / "usuario") | - |
| nivel | id PK, nombre (único), orden (para ordenar el desplegable) | 1:N con digimon |
| tipo | id PK, nombre (único) | 1:N con digimon |
| ataque | id PK, nombre (único) | N:M con digimon vía digimon_ataque |
| digimon | id PK, numero (único, obligatorio), nombre (obligatorio), descripcion (opcional), nivel_id FK (nullable), tipo_id FK (nullable) | N:1 con nivel, N:1 con tipo, N:M con ataque |
| digimon_ataque | digimon_id PK+FK, ataque_id PK+FK | Tabla intermedia (Table, no clase); relationship(secondary=...) |

Detalles implementados:
- Longitudes: nombre_usuario 50, hash_password 255, rol 20, nivel/tipo.nombre 50, ataque.nombre 100, digimon.nombre 100; descripcion es Text.
- usuario.rol: CHECK (rol IN ('admin','usuario')), valor por defecto "usuario". Constantes ROL_ADMIN y ROL_USUARIO en models/usuario.py.
- digimon.nivel_id y tipo_id: ON DELETE SET NULL. digimon_ataque: ON DELETE CASCADE en ambas FK.
- Índice en digimon.nombre (búsquedas, req. 15).

## 6. Decisiones tomadas
- 03/12/2026 Mantener Flet 1.0.4 en vez de 0.86 - ya estaba instalada y fijada en requirements.txt
- 10/12/2026 Modelo de datos: Alternativa A (6 tablas, rol como columna, N:M con tabla intermedia simple) - cubre los 18 requisitos sin complejidad extra; la B (tabla rol, association object, auditoría) se descarta por ahora
- 10/12/2026 Ataques N:M - un mismo ataque puede estar en varios Digimon
- 10/12/2026 Nivel, tipo y ataque vienen precargados con un script; sin CRUD propio en el panel
- 10/12/2026 Contraseñas siempre con hash, nunca en texto plano
- 10/12/2026 Sin imagen en el Digimon
- 10/12/2026 nivel_id y tipo_id admiten nulos (solo número y nombre son obligatorios, requisito 10)
- 10/12/2026 Capa services entre vistas y repositorios - validación (req. 10) y permisos (req. 7) fuera de la interfaz y fuera del SQL
- 10/12/2026 Capa schemas (dataclasses) - la interfaz no recibe objetos SQLAlchemy (evita DetachedInstanceError) y nunca ve el hash
- 10/12/2026 Carpetas en inglés (models, views...), archivos y código en español
- 10/12/2026 Preparar MariaDB desde el principio: String con longitud, búsquedas con ilike, URL solo en .env
- 10/12/2026 Importación desde los JSON de la Digimon API (LEEME.md) aparcada de momento - no se tiene en cuenta en el modelo actual
- 10/12/2026 Un archivo por modelo en app/models/ (no un único models.py), siguiendo la estructura de la sección 4
- 10/12/2026 SQLite: PRAGMA foreign_keys=ON en cada conexión (en db/sesion.py, solo si el dialecto es sqlite) - SQLite no comprueba las FK por defecto
- 10/12/2026 Borrar un nivel o tipo deja sus Digimon con NULL (SET NULL) en vez de impedir el borrado
- 10/12/2026 engine con echo=True mientras aprendo; quitarlo o pasarlo a config antes de entregar
- 10/12/2026 Sesiones con `with SesionLocal() as sesion, sesion.begin():` (COMMIT automático, ROLLBACK si hay excepción)
- 10/12/2026 Relaciones en listados con selectinload para evitar N+1
- 10/12/2026 Hash de contraseñas con hashlib.scrypt (biblioteca estándar, sin dependencias) en app/services/auth_servicio.py: generar_hash() y verificar_password(); formato scrypt$n$r$p$sal$hash; contraseña mínima de 8 caracteres
- 10/12/2026 Catálogos iniciales: 7 niveles (Fresh 1 ... Mega 6, Armor 7), 4 tipos (Vaccine, Data, Virus, Free), 10 ataques; se amplían editando las listas de cargar_datos_iniciales.py
- 10/12/2026 crear_admin.py pide la contraseña con getpass (nunca como argumento) y no sobrescribe un usuario existente
- 10/12/2026 No usar passive_deletes por ahora: al borrar un Digimon el ORM borra sus filas de digimon_ataque una a una (pocas filas, no compensa)

## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views y components) NO importa SQLAlchemy ni repositorios: solo usa services y schemas
- Una clase por pantalla; componentes reutilizables en app/components
- Credenciales siempre en .env (nunca en el código ni en el chat)
- Solo config.py lee la URL de la base de datos
- Imports entre modelos solo bajo `if TYPE_CHECKING:` (evita importaciones circulares); en relationship se usan nombres en texto ("Digimon")
- Los scripts añaden la raíz del proyecto a sys.path para poder hacer `import app...`

## 8. Estado actual
- Hecho: entorno (venv, Flet 1.0.4, SQLAlchemy 2.0.57, .gitignore, Hola mundo); requisitos funcionales; modelo de datos elegido; estructura de carpetas definida; app/config.py, app/db/ (base.py, sesion.py), app/models/ (6 tablas); app/services/auth_servicio.py (hash); scripts crear_tablas.py, cargar_datos_iniciales.py y crear_admin.py; scripts/probar_orm.py (crea tablas, inserta 4 Digimon de prueba, lista, busca por nombre, filtra por nivel con JOIN, actualiza y borra un Digimon temporal)
- Funciona: Hola mundo de Flet; los 4 scripts (todos se pueden ejecutar varias veces)
- Orden para preparar una BD nueva: crear_tablas.py → cargar_datos_iniciales.py → crear_admin.py
- Errores resueltos: ModuleNotFoundError: No module named 'sqlalchemy' - se ejecutaba sin el venv activado
- Errores abiertos: [..]
- Aparcado: importación de los JSON de la Digimon API

## 9. Siguiente tarea
- Fase 3: [por definir] - según la estructura, lo siguiente son schemas, repositories y services (login, registro y CRUD de Digimon) antes de las pantallas

## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)
