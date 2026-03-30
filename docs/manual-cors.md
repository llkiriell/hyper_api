# Manual de CORS en hyper_api

Este documento describe cómo está configurado **CORS** (Cross-Origin Resource Sharing) en este proyecto y cómo usarlo de forma correcta en desarrollo y producción.

## 1. ¿Qué es CORS y cuándo importa?

**CORS** es un mecanismo del **navegador**: no afecta a herramientas como `curl`, Postman o llamadas entre servidores.

Si tu **frontend** (por ejemplo una SPA en React, Vue o Angular) se sirve desde un origen distinto al de la API —por ejemplo `http://localhost:3000` frente a `http://127.0.0.1:8000`— el navegador considera la petición **cross-origin** y, antes de exponer la respuesta al JavaScript de la página, comprueba que el servidor de la API autorice ese origen mediante cabeceras HTTP (`Access-Control-Allow-Origin`, etc.).

Si la API no envía esas cabeceras (o el origen no coincide), el navegador **bloquea** el acceso al cuerpo de la respuesta desde tu front, aunque el servidor haya respondido 200.

**Cuándo no necesitas CORS en la API**

- El front y la API comparten el **mismo origen** (mismo esquema, host y puerto), p. ej. todo detrás de un proxy inverso que unifica el host.
- Solo consumes la API desde apps móviles nativas, backends u otras herramientas que no aplican la política CORS del navegador.

## 2. Cómo está implementado en este proyecto

La aplicación usa el middleware **`CORSMiddleware`** de Starlette/FastAPI, registrado en [`app/main.py`](../app/main.py) dentro de `create_app()`:

- Solo se añade el middleware si existe **al menos un origen** configurado.
- La lista de orígenes sale de la variable de entorno **`CORS_ORIGINS`**, parseada en [`app/core/config.py`](../app/core/config.py) como `cors_origins_list` (valores separados por coma, sin espacios problemáticos tras el `strip`).

Comportamiento actual del middleware:

| Parámetro | Valor en código | Significado |
|-----------|-----------------|-------------|
| `allow_origins` | Lista desde `CORS_ORIGINS` | Solo esos orígenes exactos reciben `Access-Control-Allow-Origin`. |
| `allow_credentials` | `True` | Permite cookies y credenciales en peticiones cross-origin (y exige orígenes explícitos, no `*`). |
| `allow_methods` | `["*"]` | Todos los métodos HTTP habituales permitidos en preflight. |
| `allow_headers` | `["*"]` | Permite cualquier cabecera en la petición, incluida **`Authorization`** para JWT. |

Si **`CORS_ORIGINS`** está **vacío** o solo contiene espacios, **no** se monta `CORSMiddleware`: el navegador no recibirá cabeceras CORS desde esta app y las llamadas cross-origin desde el front fallarán por política del cliente.

## 3. Variable de entorno `CORS_ORIGINS`

Definición en [`.env.example`](../.env.example):

```env
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### Reglas prácticas

1. **Un origen completo** incluye esquema (`http` o `https`), host y puerto si aplica.
2. **Varios orígenes:** sepáralos por **coma** (`,`). Los espacios alrededor de cada URL se recortan.
3. **Coincidencia exacta:** `http://localhost:3000` y `http://127.0.0.1:3000` son orígenes **distintos** para el navegador; si usas ambos en desarrollo, incluye los dos.
4. **Sin barra final:** no añadas `/` al final (`http://localhost:3000` sí, `http://localhost:3000/` no es lo mismo para algunos clientes; lo habitual es sin barra).
5. **Producción:** lista solo los dominios reales de tus aplicaciones front, por ejemplo:

   ```env
   CORS_ORIGINS=https://app.tudominio.com,https://admin.tudominio.com
   ```

### Ejemplos de valores

| Escenario | Valor sugerido |
|-----------|----------------|
| Front Vite/React en puerto 5173 | `http://localhost:5173` |
| Front en 3000 y pruebas con 127.0.0.1 | `http://localhost:3000,http://127.0.0.1:3000` |
| Solo API y Swagger en el mismo host | Puedes dejar `CORS_ORIGINS` vacío si no hay front en otro origen. |

## 4. Credenciales y JWT

Con **`allow_credentials=True`**, el front puede enviar peticiones con `credentials: 'include'` si usas cookies; en este proyecto lo habitual es **Bearer token** en la cabecera **`Authorization`**.

Eso no requiere cookies; `allow_headers=["*"]` permite la cabecera `Authorization`. Asegúrate de que el cliente envíe:

```http
Authorization: Bearer <tu_jwt>
```

Si en el futuro afinas `allow_headers` a una lista cerrada, deberás incluir explícitamente `Authorization`.

## 5. Preflight (OPTIONS)

Para ciertos métodos o cabeceras “no simples”, el navegador envía antes una petición **OPTIONS** (preflight). `CORSMiddleware` de Starlette responde a esas solicitudes de forma automática cuando el origen está en `allow_origins`.

No necesitas definir rutas OPTIONS manualmente para CORS estándar.

## 6. Errores frecuentes y cómo evitarlos

| Síntoma | Causa probable | Qué revisar |
|---------|----------------|-------------|
| “CORS policy” / bloqueo en consola del navegador | Origen del front no está en `CORS_ORIGINS` | Añade la URL exacta que muestra el navegador como origen de la página. |
| Funciona en Postman pero no en el navegador | CORS solo aplica en el navegador | Normal; configura `CORS_ORIGINS` para el front. |
| `CORS_ORIGINS` vacío | Middleware no instalado | Rellena la variable y reinicia la aplicación. |
| `https` front contra API `http` | Orígenes y esquemas distintos | En producción usa HTTPS en API y front; lista el origen `https://...` correcto. |
| Cambiaste `.env` pero sigue igual | Caché de proceso | Reinicia Uvicorn/Gunicorn; `get_settings()` está cacheado con `lru_cache` — en un mismo proceso hace falta reinicio para leer de nuevo el entorno. |

**Nota sobre caché de configuración:** `get_settings()` usa `@lru_cache`. Tras modificar `.env`, **reinicia el servidor** para que cargue los nuevos valores.

## 7. Proxy inverso (nginx, Caddy, etc.)

Otra estrategia válida es servir el front y la API bajo el **mismo origen** (mismo host y puerto público) y enrutar con el proxy (`/api` → backend). Así el navegador no ve peticiones cross-origin hacia tu API y **puedes no depender de CORS** para ese despliegue.

Aun así, si tienes otro origen (otro subdominio o app móvil en WebView con origen distinto), seguirás necesitando `CORS_ORIGINS` adecuado.

## 8. Seguridad

- **No uses `*` en `allow_origins`** con `allow_credentials=True` (Starlette no lo permite de forma coherente con la especificación).
- En producción, **enumera solo** los orígenes que controlas.
- Revisar `CORS_ORIGINS` forma parte del endurecimiento del despliegue junto con `SECRET_KEY`, TLS y límites de la API.

## 9. Resumen rápido

1. Si un **navegador** en `http://localhost:3000` llama a `http://127.0.0.1:8000`, necesitas CORS.
2. Pon esos orígenes en **`CORS_ORIGINS`** en `.env`.
3. **Reinicia** la API tras cambiar `.env`.
4. Si no hay front en otro origen, puedes dejar **`CORS_ORIGINS` vacío**.

## 10. Referencias en el código

| Archivo | Contenido relevante |
|---------|---------------------|
| [`app/main.py`](../app/main.py) | Registro condicional de `CORSMiddleware`. |
| [`app/core/config.py`](../app/core/config.py) | `CORS_ORIGINS` y propiedad `cors_origins_list`. |
| [`.env.example`](../.env.example) | Ejemplo de variable `CORS_ORIGINS`. |

Documentación oficial del middleware: [Starlette — CORS](https://www.starlette.io/middleware/#corsmiddleware).
