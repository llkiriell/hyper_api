# Historial del scaffolding — hyper_api

**Propósito:** documento persistente con el plan seguido para montar el entorno base del proyecto, decisiones técnicas y pasos que el desarrollador ejecuta en su máquina. Actualízalo manualmente cuando el stack o el despliegue cambien.

**Fecha de creación del scaffolding:** 2026-03-29

## Resumen del plan

Se generó un scaffolding de API con:

- **FastAPI** como framework HTTP.
- **SQLAlchemy 2** (sesión síncrona) y **Alembic** para migraciones.
- **PostgreSQL** con **psycopg** v3 (`postgresql+psycopg://...`).
- **PyJWT** para tokens JWT y **passlib[bcrypt]** para hash de contraseñas (en lugar de python-jose, por mantenimiento y uso actual en código de producción).
- **pydantic-settings** para leer `.env`.
- **Uvicorn** en desarrollo; **Gunicorn** con `uvicorn.workers.UvicornWorker` en producción.
- **Logging** del estándar de Python: `dictConfig`, salida a consola y a archivo rotativo; ruta de archivo configurable con `LOG_FILE_PATH`.

## Decisiones clave

| Tema | Decisión |
|------|----------|
| JWT / contraseñas | PyJWT + passlib (bcrypt) |
| Async vs sync ORM | Sync en la primera versión del scaffolding |
| Driver PostgreSQL | psycopg 3 (`psycopg[binary]`) |
| OpenAPI / docs | Disponibles en `/docs` y `/redoc` por defecto |

## Estructura de carpetas relevante

```
hyper_api/
  app/           # Código de la API
  alembic/       # Migraciones (env.py lee DATABASE_URL del .env)
  logs/          # Archivos de log (solo .gitkeep en repo; *.log ignorados)
  docs/          # Este historial y documentación complementaria
  localenv/      # No versionado: entorno virtual local
```

## Variables de entorno (referencia)

Definidas en `.env.example` (sin secretos reales en el repositorio):

- `DATABASE_URL`, `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`
- `ENVIRONMENT`, `DEBUG`, `API_V1_PREFIX`, `CORS_ORIGINS`
- `LOG_LEVEL`, `LOG_FILE_PATH`

## Logging

- Carpeta por defecto: `logs/` con `LOG_FILE_PATH=logs/app.log`.
- `LOG_FILE_PATH` puede ser absoluta (otro disco, `/var/log/...`, etc.); el código crea el directorio padre si no existe.
- Tiempo real: `tail -f` (Unix) o `Get-Content ... -Wait -Tail` (PowerShell); ver README.

## Alembic

- `alembic.ini` usa `prepend_sys_path = .` para importar `app` desde la raíz del proyecto.
- Primera revisión: `001_initial` (vacía, sin tablas) hasta que se añadan modelos y nuevas migraciones.

## Despliegue

- Pasos detallados en [README.md](../README.md) (local y producción).

## Comandos habitualmente delegados al desarrollador

Por tiempo de red, bloqueo o necesidad de confirmar el entorno, estos pasos se documentan para ejecutarlos en local (o en CI) en lugar de asumirlos en automatización ligera:

1. `python -m venv localenv` y activación del venv.
2. `pip install -r requirements.txt`
3. `alembic upgrade head` (con PostgreSQL disponible y `.env` correcto).
4. `uvicorn app.main:app --reload ...` o **Gunicorn** en producción.

Cuando termines cada bloque, confirma que el comando terminó correctamente antes de pasar al siguiente en un flujo guiado.

## Mantenimiento

Edita este archivo cuando cambien dependencias mayores, convenciones de despliegue o la lista de variables de entorno, para que el historial siga siendo la fuente de verdad del “cómo se construyó” el entorno base.
