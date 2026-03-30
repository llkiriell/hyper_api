# Primer acceso: crear usuario y obtener token

Guía para registrar el **primer usuario** y obtener un **JWT** con el que llamar a rutas protegidas (por ejemplo `GET /api/v1/auth/me`).

## Requisitos previos

1. PostgreSQL en marcha y migraciones aplicadas (`alembic upgrade head`).
2. API levantada (por defecto en este proyecto: `http://127.0.0.1:8000`).
3. El prefijo de la API lo define `API_V1_PREFIX` en `.env` (por defecto **`/api/v1`**). Si lo cambias, sustituye ese segmento en las URLs de abajo.

**Base URL de ejemplo** (ajusta host y puerto si usas otros):

```text
http://127.0.0.1:8000
```

---

## 1. Registrar un usuario

`POST` **`{BASE}/api/v1/auth/register`**  
Cuerpo: **JSON** (`Content-Type: application/json`).

### Cuerpo JSON (copiar y pegar)

Sustituye email, usuario y contraseña; la contraseña debe tener **al menos 8 caracteres**.

```json
{
  "email": "admin@example.com",
  "username": "admin",
  "password": "CambiarEstaClave123"
}
```

### cURL (Linux, macOS, Git Bash en Windows)

```bash
curl -s -X POST "http://127.0.0.1:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@example.com\",\"username\":\"admin\",\"password\":\"CambiarEstaClave123\"}"
```

### PowerShell (Windows)

```powershell
$body = @{
  email    = "admin@example.com"
  username = "admin"
  password = "CambiarEstaClave123"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/auth/register" `
  -Method Post `
  -ContentType "application/json; charset=utf-8" `
  -Body $body
```

**Respuesta esperada (201):** objeto con `id`, `email`, `username`, `is_active`, `is_superuser`, `role_names`, `permission_codes` (vacíos si aún no asignas roles en base de datos).

---

## 2. Obtener el token (login)

`POST` **`{BASE}/api/v1/auth/token`**  
Cuerpo: **`application/x-www-form-urlencoded`** (estándar OAuth2 password).  
Campos del formulario:

| Campo      | Valor |
|------------|--------|
| `username` | Email **o** nombre de usuario del usuario registrado |
| `password` | La misma contraseña usada en el registro |

### Cuerpo formulario (copiar y pegar como texto plano en un cliente tipo Insomnia/Postman: modo x-www-form-urlencoded)

```text
username=admin@example.com&password=CambiarEstaClave123
```

Si prefieres identificarte por **nombre de usuario**:

```text
username=admin&password=CambiarEstaClave123
```

### cURL

```bash
curl -s -X POST "http://127.0.0.1:8000/api/v1/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=CambiarEstaClave123"
```

### PowerShell

```powershell
$tokenResponse = Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/v1/auth/token" `
  -Method Post `
  -ContentType "application/x-www-form-urlencoded" `
  -Body "username=admin@example.com&password=CambiarEstaClave123"

$tokenResponse.access_token
```

**Respuesta esperada (200):**

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

Copia el valor de `access_token` para el siguiente paso.

---

## 3. Llamar a la API con el token

Incluye la cabecera:

```http
Authorization: Bearer <access_token>
```

### Ejemplo: perfil del usuario actual

`GET` **`{BASE}/api/v1/auth/me`**

### cURL

Sustituye `TU_TOKEN_JWT` por el token recibido.

```bash
curl -s "http://127.0.0.1:8000/api/v1/auth/me" \
  -H "Authorization: Bearer TU_TOKEN_JWT"
```

### PowerShell

```powershell
$jwt = "TU_TOKEN_JWT"
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/auth/me" `
  -Headers @{ Authorization = "Bearer $jwt" }
```

---

## Alternativa: Swagger UI

Con el servidor en marcha, abre **`http://127.0.0.1:8000/docs`**.

1. Expande **`POST /api/v1/auth/register`**, pulsa *Try it out*, pega el JSON del registro y ejecuta.
2. En **`POST /api/v1/auth/token`**, rellena `username` y `password` en el formulario y ejecuta; copia `access_token`.
3. Pulsa **Authorize** (candado), escribe: `Bearer <access_token>` (incluye la palabra `Bearer` y un espacio), confirma.
4. Prueba **`GET /api/v1/auth/me`**.

---

## Notas

- En **producción** conviene restringir o eliminar el registro público y crear usuarios por procesos controlados.
- Los **roles y permisos** no se asignan en el registro; se gestionan en tablas (`roles`, `permissions`, `user_roles`, `role_permissions`). Detalle: [tables-auth-permissions.md](tables-auth-permissions.md).
- La caducidad del token la marca `ACCESS_TOKEN_EXPIRE_MINUTES` en `.env`.
