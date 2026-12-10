# CONTEXTO DEL PROYECTO
(Pega este archivo al inicio de cada conversación con la IA)
 
## 1. Proyecto
- Nombre: Panel de administración de Digimon
- Objetivo: CRUD de digimones con búsqueda y login, con base de datos y ORM
- Fase actual: Fase 1 - Requisitos, modelo de datos y estructura (cerrada)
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
- Base de datos actual: [SQLite: archivo xxx.db]  |  Futuro: MariaDB/MySQL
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
│   ├── config.py             (lee .env: URL de BD, tamaño de página)
│   ├── estado.py             (usuario con sesión iniciada)
│   ├── db/                   (base.py: DeclarativeBase; sesion.py: engine y sesiones)
│   ├── models/               (usuario, nivel, tipo, ataque, digimon + digimon_ataque)
│   ├── schemas/              (dataclasses que viajan a la interfaz; sin hash)
│   ├── repositories/         (usuario, digimon, catalogo: únicas consultas SQL)
│   ├── services/             (auth_servicio, digimon_servicio: reglas, validación, permisos)
│   ├── views/                (login, registro, listado, detalle, formulario)
│   └── components/           (barra_superior, barra_busqueda, fila_digimon, paginador, dialogo_confirmacion)
└── scripts/                  (crear_tablas, cargar_datos_iniciales, crear_admin)
```
Dependencias: views/components → services → repositories → models + db → config. schemas los usan todas las capas.
 
## 5. Modelo de datos (Alternativa A - mínimo normalizado)
| Tabla | Campos principales | Relaciones |
|-------|--------------------|------------|
| usuario | id PK, nombre_usuario (único, obligatorio), hash_password, rol ("admin" / "usuario") | - |
| nivel | id PK, nombre (único), orden (para ordenar el desplegable) | 1:N con digimon |
| tipo | id PK, nombre (único) | 1:N con digimon |
| ataque | id PK, nombre (único) | N:M con digimon vía digimon_ataque |
| digimon | id PK, numero (único, obligatorio), nombre (obligatorio), descripcion (opcional), nivel_id FK (nullable), tipo_id FK (nullable) | N:1 con nivel, N:1 con tipo, N:M con ataque |
| digimon_ataque | digimon_id PK+FK, ataque_id PK+FK | Tabla intermedia (Table, no clase); relationship(secondary=...) |
 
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
 
## 7. Convenciones de código
- Nombres en español (dominio) y docstrings en español
- La interfaz (views y components) NO importa SQLAlchemy ni repositorios: solo usa services y schemas
- Una clase por pantalla; componentes reutilizables en app/components
- Credenciales siempre en .env (nunca en el código ni en el chat)
- Solo config.py lee la URL de la base de datos
 
## 8. Estado actual
- Hecho: entorno (venv, Flet 1.0.4, SQLAlchemy 2.0.57, .gitignore, Hola mundo); requisitos funcionales; modelo de datos elegido; estructura de carpetas definida
- Funciona: Hola mundo de Flet
- Errores abiertos: [..]
- Pendiente de decidir: cómo encajan los JSON de la Digimon API (LEEME.md: name, img, level) con el modelo
 
## 9. Siguiente tarea
- Fase 2: crear los modelos SQLAlchemy de la Alternativa A, la conexión a SQLite y un script que cree las tablas y cargue los datos iniciales (niveles, tipos, ataques y admin inicial)
 
## 10. Código de referencia
(Pega solo los archivos necesarios para la tarea, completos)
 