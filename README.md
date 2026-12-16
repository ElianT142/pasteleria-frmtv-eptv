# Pastelería FRMTV

Aplicación Django de una pastelería: catálogo público con fotografías, encargos con cuenta de usuario, panel de administración y API REST con autenticación JWT.

URL pública: https://pasteleria-frmtv-eptv-production.up.railway.app

Panel de administración: https://pasteleria-frmtv-eptv-production.up.railway.app/admin/

Integrantes: Elian Tapia (ElianT142)

## Ejecutar en local

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python manage.py runserver

Sitio: http://127.0.0.1:8000/ y panel: http://127.0.0.1:8000/admin/

Pruebas automáticas: `python manage.py test`

En tu computador no hace falta configurar variables de entorno: la depuración queda activa y se usa una clave de desarrollo.

## Servidor publicado (Render, plan gratuito)

El servicio corre con `gunicorn config.wsgi:application`. El comando de construcción es `pip install -r requirements.txt && python manage.py collectstatic --noinput`.

Variables de entorno configuradas en Render (los valores no están en el repositorio):

| Variable | Para qué sirve |
|---|---|
| DJANGO_DEBUG | Con valor 0 apaga el modo depuración |
| DJANGO_SECRET_KEY | Clave secreta del servidor |
| DJANGO_ALLOWED_HOSTS | Dominios a los que responde la aplicación |
| DJANGO_CSRF_TRUSTED_ORIGINS | Origen con https para que funcionen los formularios |
| PYTHON_VERSION | Versión de Python del servidor |

Limitación del plan gratuito: el sistema de archivos de Render es efímero. Cada vez que el servicio se reinicia, se redespliega o se suspende por inactividad, se pierde lo creado en el sitio publicado (cuentas, encargos, stock descontado y fotos subidas desde el panel) y vuelven los datos del repositorio. Además, el servicio se suspende tras un rato sin visitas, y la primera visita después tarda en cargar.

## Usuarios de prueba

| Usuario | Contraseña | Grupo | Staff | Superusuario |
|---|---|---|---|---|
| admin | Inacap.2026 | Ninguno | Sí | Sí |
| cocina | Inacap.2026 | Cocina | Sí | No |
| cliente1 | Inacap.2026 | Ninguno | No | No |
| cliente2 | Inacap.2026 | Ninguno | No | No |

## API

Base: https://pasteleria-frmtv-eptv-production.up.railway.app/api/

Las rutas privadas piden la cabecera `Authorization: Bearer ACCESS`, donde ACCESS es el valor `access` que entrega `/api/token/`. El token de acceso dura 30 minutos y el de renovación, 1 día.

| Método y ruta | Token | Qué hace | Ejemplo |
|---|---|---|---|
| GET /api/lineas/ | No | Lista las líneas | curl https://pasteleria-frmtv-eptv-production.up.railway.app/api/lineas/ |
| GET /api/productos/ | No | Lista los productos disponibles. Filtros opcionales: ?linea=ID y ?buscar=texto, combinables | curl "https://pasteleria-frmtv-eptv-production.up.railway.app/api/productos/?linea=2&buscar=torta" |
| GET /api/productos/ID/ | No | Detalle de un producto disponible (404 si no existe o no está disponible) | curl https://pasteleria-frmtv-eptv-production.up.railway.app/api/productos/2/ |
| POST /api/token/ | No | Entrega access y refresh | curl -X POST https://pasteleria-frmtv-eptv.onrender.com/api/token/ -H "Content-Type: application/json" -d '{"username":"cliente1","password":"Inacap.2026"}' |
| POST /api/token/refresh/ | No | Entrega un access nuevo | curl -X POST https://pasteleria-frmtv-eptv-production.up.railway.app/api/token/refresh/ -H "Content-Type: application/json" -d '{"refresh":"REFRESH"}' |
| GET /api/encargos/ | Sí | Lista solo mis encargos | curl https://pasteleria-frmtv-eptv-production.up.railway.app/api/encargos/ -H "Authorization: Bearer ACCESS" |
| GET /api/encargos/ID/ | Sí | Detalle de un encargo propio (404 si es de otra cuenta) | curl https://pasteleria-frmtv-eptv-production.up.railway.app/api/encargos/1/ -H "Authorization: Bearer ACCESS" |
| POST /api/encargos/ | Sí | Crea un encargo a mi nombre, valida cantidad, fecha y stock, y descuenta el stock | curl -X POST https://pasteleria-frmtv-eptv-production.up.railway.app/api/encargos/ -H "Authorization: Bearer ACCESS" -H "Content-Type: application/json" -d '{"producto":2,"cantidad":1,"fecha_retiro":"2026-12-20"}' |
| PATCH /api/productos/ID/ | Sí, solo staff | Modifica precio, stock o disponibilidad (403 si no es staff) | curl -X PATCH https://pasteleria-frmtv-eptv-production.up.railway.app/api/productos/2/ -H "Authorization: Bearer ACCESS" -H "Content-Type: application/json" -d '{"stock":12}' |

Códigos de estado: 400 datos inválidos, 401 sin token o token vencido, 403 sin permiso (no es staff), 404 no existe o no es tuyo, 405 método no permitido (en toda la API eliminar responde 405).

Los ejemplos usan `curl`. En PowerShell las comillas fallan: usa Thunder Client o `Invoke-RestMethod`.
