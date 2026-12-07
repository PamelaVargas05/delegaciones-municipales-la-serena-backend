# Sistema de Gestión de Delegaciones Municipales de La Serena

Aplicación web para registrar y consultar solicitudes vecinales asociadas a las
delegaciones municipales de La Serena. El proyecto incluye el frontend público
de solicitudes y el panel de administración de Django.

## Tecnologías utilizadas

- Python
- Django
- Django REST Framework
- djangorestframework-simplejwt
- drf-spectacular
- Bootstrap
- SQLite para desarrollo local
- MySQL para producción (configurable mediante variables de entorno)
- Gunicorn y Nginx como referencia para producción
- AWS EC2 como plataforma de despliegue considerada

## Aplicaciones Django

- `delegaciones/`: modelos y administración de delegaciones y metas.
- `solicitudes/`: modelos, formularios, vistas, URLs y administración de solicitudes vecinales.
- `usuarios/`: autenticación, vistas de usuarios y configuración de roles.
- `config/`: configuración, URLs, WSGI y ASGI del proyecto.

## Estructura general

```text
config/                 Configuración principal de Django
delegaciones/           Aplicación de delegaciones municipales
solicitudes/             Aplicación de solicitudes vecinales
static/                  CSS y archivos estáticos públicos
templates/               Plantilla base compartida
deploy/                  Archivos de referencia para Gunicorn y Nginx
comandos_aws.sh          Comandos de referencia para AWS EC2
manage.py                Utilidad de administración de Django
requirements.txt         Dependencias Python
.env.example             Ejemplo de variables de entorno
```

## Instalación local

Se recomienda utilizar un entorno virtual:

```bash
python -m venv .venv
```

Activación en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activación en Linux/macOS:

```bash
source .venv/bin/activate
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Migraciones

Aplicar las migraciones existentes:

```bash
python manage.py migrate
```

Si se modifican modelos en el futuro, generar y aplicar nuevas migraciones:

```bash
python manage.py makemigrations
python manage.py migrate
```

## Creación de superusuario

```bash
python manage.py createsuperuser
```

## Ejecución del servidor

```bash
python manage.py runserver
```

La aplicación pública queda disponible en `/solicitudes/` y el panel de
administración en `/admin/`.

## API REST

La API devuelve JSON y conserva la autenticación por sesión de Django. También
acepta JWT mediante `Authorization: Bearer <access-token>`.

### Autenticación y documentación

| Método | Endpoint | Descripción |
| --- | --- | --- |
| POST | `/api/token/` | Obtener access y refresh tokens con usuario y contraseña |
| POST | `/api/token/refresh/` | Obtener un nuevo access token |
| GET | `/api/schema/` | Esquema OpenAPI |
| GET | `/api/docs/` | Swagger UI con botón Authorize |

Swagger y el esquema son públicos; los endpoints de negocio requieren
autenticación y permisos. En Swagger, usa `Authorize` e ingresa el access token.

### Mantenedores

| Métodos | Endpoint | Operación |
| --- | --- | --- |
| GET, POST | `/api/delegaciones/` | Listar y crear delegaciones |
| GET, PUT, DELETE | `/api/delegaciones/<id>/` | Consultar, actualizar y eliminar una delegación |
| GET, POST | `/api/tipos-solicitud/` | Listar y crear tipos |
| GET, PUT, DELETE | `/api/tipos-solicitud/<id>/` | Consultar, actualizar y eliminar un tipo |

La respuesta de delegaciones omite teléfono y encargado; se aceptan al escribir,
pero no se devuelven. Las eliminaciones con relaciones protegidas responden
`409 Conflict`. `PATCH` no está habilitado.

### Solicitudes vecinales y atenciones

| Métodos | Endpoint | Operación |
| --- | --- | --- |
| GET, POST | `/api/solicitudes/` | Listar y registrar solicitudes |
| GET, PUT, DELETE | `/api/solicitudes/<id>/` | Consultar, actualizar y eliminar una solicitud |
| GET, POST | `/api/solicitudes/<id>/atenciones/` | Consultar historial y registrar una atención |
| GET | `/api/solicitudes/atenciones/<id>/` | Consultar una atención |
| GET | `/api/atenciones/` | Listar atenciones |

La creación de una atención asigna como responsable al usuario autenticado y,
en una transacción, actualiza el estado de la solicitud. Una solicitud con
atenciones no se puede borrar (`409 Conflict`) para proteger el historial. No
se habilitó editar ni borrar atenciones: el proyecto existente no define una
regla para modificar ese historial.

### Perfiles y privacidad

El grupo Django `Administrador` recibe los campos administrativos de las
solicitudes y atenciones. Los demás usuarios autenticados reciben una
representación operacional redactada, sin nombre, RUT, dirección particular,
descripción del problema, descripción de atención ni responsable de atención.
Los campos personales de entrada se marcan como solo escritura.

Los grupos existentes `Supervisor` y `Administrativo` conservan sus permisos
Django y no se modifican. El repositorio no define un perfil `Usuario`; no se
crea ni asigna ese grupo automáticamente. Si se establece `API_USER_GROUP` en el
entorno, sus integrantes reciben solo acceso GET a los datos redactados; la
definición y asignación del grupo deben ser aprobadas por el equipo.

Los permisos de escritura requieren los permisos Django correspondientes para
cada modelo. Los errores de validación son JSON; los endpoints usan códigos
HTTP apropiados, incluidos `201`, `204`, `400`, `401`, `403`, `404` y `409`.

## Pruebas y comprobaciones

Ejecuta la suite con el entorno virtual activo:

```powershell
python manage.py check
python manage.py test
python -m pip check
python manage.py makemigrations --check --dry-run
python manage.py spectacular --validate
git diff --check
```

Para evitar que las pruebas seleccionen MySQL por una variable local, se puede
forzar SQLite solo en el proceso de prueba:

```powershell
$env:DB_NAME = ''
python manage.py test
```

El runner de Django utiliza una base de pruebas aislada. No es necesario aplicar
migraciones a la base de desarrollo para ejecutar estas pruebas.

## Variables de entorno

Si `.env` no existe, revisa primero que `.env.example` no contenga valores
reales y copia solo los marcadores de posición necesarios:

```bash
if [ ! -e .env ]; then cp .env.example .env; fi
```

En Windows PowerShell (no sobrescribe un `.env` existente):

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

El proyecto usa SQLite cuando `DB_NAME` está vacía. Si se define
`DB_NAME`, configura la conexión MySQL con `DB_USER`, `DB_PASSWORD`, `DB_HOST`
y `DB_PORT`.

El archivo `.env` es local y no debe subirse a GitHub. Antes de compartir
`.env.example`, verifica que contenga únicamente valores ficticios y ningún
secreto real.

## Preparación de producción / AWS EC2

No se ha realizado ninguna conexión ni despliegue en AWS. `deploy/` contiene
plantillas de Gunicorn y Nginx; hay que reemplazar rutas, `DOMINIO_REAL` y las
rutas del certificado TLS con los valores reales del entorno antes de usarlas.
La plantilla de Nginx redirige HTTP a HTTPS. Configura un certificado válido
antes de instalarla.

En producción, establece por variables de entorno:

- `DEBUG=False`.
- `SECRET_KEY` con un valor secreto aleatorio, distinto de cualquier clave local.
- `ALLOWED_HOSTS` con los nombres DNS reales, separados por comas.
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` y `DB_PORT` para la base elegida.
- Configura TLS en el proxy antes de iniciar la aplicación con la
  `SECURE_SSL_REDIRECT=True` predeterminada.
- Opcionalmente `SECURE_HSTS_SECONDS` después de verificar HTTPS.

Con `DEBUG=False`, Django rechaza el inicio si no recibe `SECRET_KEY`, una
lista de `ALLOWED_HOSTS` o `DB_NAME`. Las cookies de sesión y CSRF se marcan
como seguras y se confía en `X-Forwarded-Proto` del proxy. No guardes secretos
en Git ni sobrescribas `.env`. La plantilla systemd lee variables desde
`/etc/delegaciones/delegaciones.env`; créalo manualmente fuera del repositorio
y limita sus permisos de lectura al usuario de servicio.

Después de configurar dependencias de sistema para `mysqlclient`, prepara los
estáticos con `python manage.py collectstatic --noinput` y ejecuta Gunicorn
usando `config.wsgi:application`. Antes de desplegar, revisa el plan de
migraciones y respalda la base correspondiente. La migración
`solicitudes.0003_tiposolicitud_atencionsolicitud_and_more` sigue pendiente en
la base de desarrollo local; no se aplicó como parte de esta implementación.
