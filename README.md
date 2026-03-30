# hyper_api

API REST construida con **FastAPI**, **SQLAlchemy 2**, **Alembic** y **PostgreSQL**, con autenticación basada en **PyJWT** y **passlib** (bcrypt), configuración mediante variables de entorno y logging estándar de Python.

**Historial del scaffolding y decisiones:** [docs/plan-historial.md](docs/plan-historial.md)

## Stack

| Componente | Tecnología |
|------------|------------|
| Framework web | FastAPI |
| Servidor ASGI (desarrollo) | Uvicorn |
| Servidor (producción) | Gunicorn + workers Uvicorn |
| ORM | SQLAlchemy 2.x |
| Migraciones | Alembic |
| Base de datos | PostgreSQL (driver psycopg 3) |
| Configuración | pydantic-settings (`.env`) |
| JWT | PyJWT |
| Hash de contraseñas | passlib + bcrypt |
| Logging | `logging` (stdlib), archivo rotativo + consola |
| Python | 3.11+ recomendado |

## Requisitos previos

- Python 3.11 o superior
- PostgreSQL accesible (local o remoto)
- `pip`

## Despliegue local

1. **Clonar o situar el proyecto** en tu máquina y entrar en la raíz del repositorio (`hyper_api/`).

2. **Crear y activar el entorno virtual `localenv`:**

   ```text
   python -m venv localenv
   ```

   Windows (PowerShell o CMD):

   ```text
   localenv\Scripts\activate
   ```

   Linux / macOS:

   ```text
   source localenv/bin/activate
   ```

3. **Instalar dependencias** (puede tardar según red y disco):

   ```text
   pip install -r requirements.txt
   ```

4. **Variables de entorno:** copia `.env.example` a `.env` y ajusta al menos `DATABASE_URL`, `SECRET_KEY` y, si aplica, `CORS_ORIGINS`.

5. **Crear la base de datos** en PostgreSQL (usuario, contraseña y nombre acordes con `DATABASE_URL`).

6. **Migraciones** (requiere `.env` válido y dependencias instaladas):

   ```text
   alembic upgrade head
   ```

7. **Arrancar en desarrollo** con recarga automática:

   ```text
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   Comprueba `GET http://127.0.0.1:8000/health`.

### Logs en local

- Variables: `LOG_LEVEL` (p. ej. `INFO`, `DEBUG`) y `LOG_FILE_PATH` (por defecto `logs/app.log`; puedes usar una ruta absoluta).
- **Seguir el archivo en tiempo real:**
  - Linux / macOS: `tail -f logs/app.log` (o `tail -F` si el archivo se rota y se recrea).
  - Windows (PowerShell): `Get-Content -Path logs\app.log -Wait -Tail 50`
- Con Uvicorn en primer plano también verás salida en consola.

## Despliegue en producción

1. Definir **variables de entorno** en el sistema, `systemd`, panel del PaaS o orquestador (no commitear `.env` con secretos).
2. Instalar dependencias en el entorno de ejecución (`pip install -r requirements.txt` o imagen que lo haga en build).
3. Ejecutar migraciones contra la base de producción:

   ```text
   alembic upgrade head
   ```

4. **Servir la aplicación con Gunicorn y workers Uvicorn**, por ejemplo:

   ```text
   gunicorn app.main:app -k uvicorn.workers.UvicornWorker -w 4 -b 0.0.0.0:8000
   ```

   Ajusta `-w` (número de workers) según CPUs y carga.

5. **Buenas prácticas:** proxy inverso (nginx, Caddy, etc.) con HTTPS, `SECRET_KEY` fuerte y única, `ENVIRONMENT=production`, revisar `CORS_ORIGINS` para los orígenes reales del front. **No** uses `--reload` en producción.

### Logs en producción

- Configura `LOG_FILE_PATH` en una ruta con permisos de escritura para el usuario del servicio (p. ej. bajo `/var/log/...`).
- Para inspección en el servidor: mismos comandos `tail -f` o `Get-Content -Wait -Tail`.

## Comandos delegados (operaciones que pueden tardar)

La instalación con `pip`, las migraciones contra bases remotas y el servidor en primer plano pueden ser lentos o bloqueantes. En flujos automatizados conviene ejecutarlos tú mismo y confirmar el resultado antes de seguir. Detalle en [docs/plan-historial.md](docs/plan-historial.md).

## Estructura principal

- `app/` — aplicación FastAPI (`main.py`, `api/`, `core/`, `db/`, `models/`, `schemas/`)
- `alembic/` — migraciones
- `logs/` — directorio de logs (los `.log` no se versionan)
- `docs/` — documentación de historial del proyecto
