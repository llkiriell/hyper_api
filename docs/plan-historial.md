# Historial del scaffolding — hyper_api

**Propósito:** documento persistente con el plan seguido para montar el entorno base del proyecto, decisiones técnicas y pasos que el desarrollador ejecuta en su máquina. Actualízalo manualmente cuando el stack o el despliegue cambien.

**Fecha de creación del scaffolding:** 2026-03-29

## Resumen del plan

Se generó un scaffolding de API con:

- **FastAPI** como framework HTTP.
- **SQLAlchemy 2** (sesión síncrona) y **Alembic** para migraciones.
- **PostgreSQL** con **psycopg** v3; la URL de conexión se **construye en código** a partir de variables independientes (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_DRIVER`).
- **PyJWT** para tokens JWT y **bcrypt** para hash de contraseñas (sin passlib: compatible con Python 3.13 y bcrypt 4.x).
- **pydantic-settings** para leer `.env`.
- **Uvicorn** en desarrollo; **Gunicorn** con `uvicorn.workers.UvicornWorker` en producción.
- **Logging** del estándar de Python: `dictConfig`, consola + archivo rotativo; `LOG_FILE_PATH`.
- **Autenticación y RBAC básico:** tablas `users`, `roles`, `permissions`, `user_roles`, `role_permissions`; rutas `/auth/register`, `/auth/token`, `/auth/me` bajo `API_V1_PREFIX`.

## Decisiones clave

| Tema | Decisión |
|------|----------|
| JWT / contraseñas | PyJWT + bcrypt |
| Async vs sync ORM | Sync en la primera versión del scaffolding |
| Driver PostgreSQL | psycopg 3 (`postgresql+psycopg` por defecto en `DB_DRIVER`) |
| Conexión a BD | Variables separadas + `Settings.database_url` (URL codificada con `quote_plus` para usuario/contraseña) |
| Autorización | RBAC: permisos por rol; `is_superuser` como atajo opcional |
| OpenAPI / docs | Disponibles en `/docs` y `/redoc` por defecto |

## Estructura de carpetas relevante

```
hyper_api/
  app/
    api/routes/auth.py   # registro, token, /me
    models/rbac.py       # User, Role, Permission y tablas de asociación
    schemas/auth.py      # DTOs de auth
  alembic/               # Migraciones (env.py usa get_settings().database_url)
  logs/
  docs/
    plan-historial.md
    tables-auth-permissions.md   # Especificación de tablas RBAC
  localenv/
```

## Variables de entorno (referencia)

Definidas en `.env.example` (sin secretos reales en el repositorio):

**Base de datos (independientes; la URL no se define en el `.env`):**

- `DB_DRIVER` (por defecto `postgresql+psycopg`)
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`

**Resto:**

- `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`
- `ENVIRONMENT`, `DEBUG`, `API_V1_PREFIX`, `CORS_ORIGINS`
- `LOG_LEVEL`, `LOG_FILE_PATH`

Si migras desde una versión anterior con `DATABASE_URL` única, copia los valores en estas variables y elimina `DATABASE_URL`.

## Logging

- Carpeta por defecto: `logs/` con `LOG_FILE_PATH=logs/app.log`.
- `LOG_FILE_PATH` puede ser absoluta; el código crea el directorio padre si no existe.
- Tiempo real: `tail -f` (Unix) o `Get-Content ... -Wait -Tail` (PowerShell); ver README.

## Alembic

- `alembic.ini` usa `prepend_sys_path = .` para importar `app` desde la raíz del proyecto.
- `env.py` obtiene la URL con `get_settings().database_url`.
- Revisiones: `001_initial` (vacía), `002_rbac` (tablas de auth y permisos).

## Despliegue

- Pasos detallados en [README.md](../README.md) (local y producción).

## Comandos habitualmente delegados al desarrollador

1. `python -m venv localenv` y activación del venv.
2. `pip install -r requirements.txt`
3. `alembic upgrade head` (con PostgreSQL disponible y `.env` con `DB_*` correctas).
4. `uvicorn app.main:app --reload ...` o **Gunicorn** en producción.

Cuando termines cada bloque, confirma que el comando terminó correctamente antes de pasar al siguiente en un flujo guiado.

## Mantenimiento

Edita este archivo cuando cambien dependencias mayores, convenciones de despliegue o la lista de variables de entorno, para que el historial siga siendo la fuente de verdad del “cómo se construyó” el entorno base.

**Especificación de tablas RBAC:** [tables-auth-permissions.md](tables-auth-permissions.md)
