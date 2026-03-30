# Tablas: autenticación y permisos (RBAC)

Modelo relacional básico para usuarios, roles y permisos. Las reglas de negocio (quién puede asignar roles, creación de permisos, etc.) se implementan en la API o en procesos administrativos; aquí solo se describe el esquema físico.

## Diagrama lógico

```text
users ──────< user_roles >────── roles ──────< role_permissions >────── permissions
```

- Un **usuario** puede tener varios **roles** (N:M vía `user_roles`).
- Un **rol** agrupa varios **permisos** (N:M vía `role_permissions`).
- Los permisos efectivos de un usuario son la unión de los códigos de permiso de todos sus roles.
- `is_superuser` en `users` permite atajos en código (p. ej. omitir comprobación de permisos); debe usarse con criterio.

## Tabla `users`

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `id` | `INTEGER` | PK, autoincremental | Identificador interno. |
| `email` | `VARCHAR(320)` | NOT NULL, UNIQUE, índice | Correo de acceso y comunicación. |
| `username` | `VARCHAR(64)` | NOT NULL, UNIQUE, índice | Alias único en el sistema. |
| `hashed_password` | `VARCHAR(255)` | NOT NULL | Hash bcrypt (librería `bcrypt`), nunca texto plano. |
| `is_active` | `BOOLEAN` | NOT NULL, default `true` | Si es `false`, no puede autenticarse. |
| `is_superuser` | `BOOLEAN` | NOT NULL, default `false` | Bypass de autorización fina si la API lo contempla. |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, default `now()` | Alta del registro. |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL, default `now()` | Última actualización (ORM puede refrescar en escritura). |

## Tabla `roles`

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `id` | `INTEGER` | PK, autoincremental | Identificador del rol. |
| `name` | `VARCHAR(100)` | NOT NULL, UNIQUE, índice | Nombre estable (`admin`, `editor`, …). |
| `description` | `VARCHAR(500)` | NULL | Texto orientado a humanos. |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, default `now()` | Creación del rol. |

## Tabla `permissions`

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `id` | `INTEGER` | PK, autoincremental | Identificador del permiso. |
| `code` | `VARCHAR(120)` | NOT NULL, UNIQUE, índice | Código estable para la API (`users.read`, `reports.export`, …). |
| `description` | `TEXT` | NULL | Explicación del alcance del permiso. |
| `created_at` | `TIMESTAMPTZ` | NOT NULL, default `now()` | Creación del permiso. |

## Tabla `user_roles` (asociación)

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `user_id` | `INTEGER` | PK, FK → `users.id` ON DELETE CASCADE | Usuario. |
| `role_id` | `INTEGER` | PK, FK → `roles.id` ON DELETE CASCADE | Rol asignado. |

Clave primaria compuesta (`user_id`, `role_id`).

## Tabla `role_permissions` (asociación)

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `role_id` | `INTEGER` | PK, FK → `roles.id` ON DELETE CASCADE | Rol. |
| `permission_id` | `INTEGER` | PK, FK → `permissions.id` ON DELETE CASCADE | Permiso incluido en el rol. |

Clave primaria compuesta (`role_id`, `permission_id`).

## Convenciones sugeridas para `permissions.code`

- Formato `recurso.acción` o `módulo:acción`, en minúsculas y consistente en todo el proyecto.
- Ejemplos: `users.read`, `users.write`, `roles.assign`, `audit.view`.

## Endpoints relacionados (referencia)

Definidos bajo el prefijo configurado en `API_V1_PREFIX` (por defecto `/api/v1`):

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/auth/register` | Alta de usuario (ajustar política en producción). |
| `POST` | `/auth/token` | OAuth2 password: `username` + `password` (form); devuelve JWT. |
| `GET` | `/auth/me` | Usuario actual a partir del Bearer token; incluye nombres de roles y códigos de permiso agregados. |

La migración Alembic que crea estas tablas es `002_rbac` (archivo `alembic/versions/002_auth_rbac_tables.py`).
