# Handoff de Evaluación 4 — Backend

## Estado

La API de mantenedores, solicitudes y atenciones está implementada sobre el
proyecto existente. Se conservaron las vistas web, la autenticación por sesión
y los grupos existentes. No se modificaron modelos ni migraciones, no se
aplicaron migraciones a la base de desarrollo y no se accedió a AWS.

## Dependencias

Instaladas en `.venv` y declaradas en `requirements.txt`:

- Django 6.1.1
- Django REST Framework 3.18.3
- djangorestframework-simplejwt 5.5.1
- drf-spectacular 0.30.0

La combinación ejecutó correctamente la suite local. La documentación oficial
consultada de SimpleJWT no declara aún compatibilidad expresa con Django 6.1;
conviene volver a validar compatibilidad antes de actualizar versiones o
desplegar.

## Endpoints disponibles

### Autenticación y documentación

- `POST /api/token/`: obtiene access y refresh con credenciales Django.
- `POST /api/token/refresh/`: renueva el access token.
- `GET /api/schema/`: esquema OpenAPI.
- `GET /api/docs/`: Swagger UI; incluye esquema Bearer JWT y botón Authorize.

### Delegaciones y tipos de solicitud

- `GET`, `POST /api/delegaciones/`
- `GET`, `PUT`, `DELETE /api/delegaciones/<id>/`
- `GET`, `POST /api/tipos-solicitud/`
- `GET`, `PUT`, `DELETE /api/tipos-solicitud/<id>/`

Los DELETE con relaciones protegidas responden `409 Conflict`. No se ofrece
PATCH.

### Solicitudes y atenciones

- `GET`, `POST /api/solicitudes/`
- `GET`, `PUT`, `DELETE /api/solicitudes/<id>/`
- `GET`, `POST /api/solicitudes/<id>/atenciones/`
- `GET /api/solicitudes/atenciones/<id>/`
- `GET /api/atenciones/`

El responsable de una atención se asigna desde el usuario autenticado; crearla
y actualizar el estado de la solicitud se realiza en una transacción. No se
habilitó modificar o eliminar atenciones: la aplicación anterior no define
reglas para alterar el historial. Las solicitudes con atenciones no se pueden
eliminar.

## Seguridad y decisiones pendientes

- El grupo `Administrador` recibe los campos administrativos de solicitudes y
  atenciones. Los otros perfiles reciben serializers redactados. Los campos
  personales enviados al crear o actualizar solicitudes son de solo escritura.
- La configuración existente define `Administrador`, `Supervisor` y
  `Administrativo`, pero no define un perfil `Usuario`. No se creó ningún grupo
  ni se asignaron usuarios. `API_USER_GROUP` está vacío por defecto; si el
  equipo aprueba un grupo, configurarlo en el entorno concede solo GET a los
  serializers redactados.
- Los permisos de escritura restantes se basan en permisos Django ya
  asignados. No ejecutar el comando de roles ni cambiar membresías sin acuerdo
  del equipo.
- Confirmar con Pamela y Valentina si debe existir un perfil `Usuario` formal y
  quién debe integrarlo.
- Confirmar si las atenciones deben poder editarse; si se aprueba, definir
  restricciones de historial antes de agregar PUT/PATCH/DELETE.

## Configuración de producción

`config/settings.py` exige `SECRET_KEY`, `ALLOWED_HOSTS` y `DB_NAME` cuando
`DEBUG=False`, activa cookies seguras y configura `X-Forwarded-Proto`.
`SECURE_SSL_REDIRECT`
queda activado por defecto en producción. La plantilla systemd lee variables
de `/etc/delegaciones/delegaciones.env`; la plantilla Nginx requiere sustituir
`DOMINIO_REAL` y las rutas de certificados reales. No completar esos valores
con datos inventados ni instalar/desplegar las plantillas sin TLS preparado.

Antes de producción: configurar los secretos fuera del repositorio con
permisos restringidos, validar hosts y conexión de base de datos, instalar
dependencias del sistema para `mysqlclient`, ejecutar `collectstatic`, revisar
el plan de migraciones y respaldar la base de destino. La migración
`solicitudes.0003_tiposolicitud_atencionsolicitud_and_more` continúa pendiente
en la base local de desarrollo; no se aplicó.

## Archivos trabajados

- Configuración API, permisos, errores, JWT y OpenAPI: `config/settings.py`,
  `config/urls.py`, `config/api_errors.py`, `config/api_permissions.py`,
  `config/api_schema.py`, `config/api_serializers.py`, `config/api_views.py`.
- API de mantenedores: `delegaciones/api_urls.py`,
  `delegaciones/api_views.py`, `delegaciones/serializers.py`,
  `delegaciones/tests.py`.
- API de solicitudes y atenciones: `solicitudes/api_urls.py`,
  `solicitudes/api_views.py`, `solicitudes/serializers.py`,
  `solicitudes/services.py`, `solicitudes/tipo_api_urls.py`,
  `solicitudes/views.py`, `solicitudes/tests.py`.
- Dependencias y documentación: `requirements.txt`, `README.md`,
  `HANDOFF_PARA_VALENTINA.md`.
- Preparación EC2: `deploy/gunicorn.service.example`,
  `deploy/delegaciones.conf`.

No se modificaron modelos, migraciones, usuarios, grupos existentes ni archivos
`.env`.

## Verificación realizada

En `.venv`, con `DB_NAME` vacío para seleccionar SQLite y ejecutar las pruebas
en la base temporal del runner:

- `manage.py check`: aprobado.
- `manage.py test`: 44 pruebas aprobadas.
- `pip check`: sin dependencias rotas.
- `makemigrations --check --dry-run`: sin cambios de modelos detectados.
- `manage.py spectacular --validate`: aprobado.
- `git diff --check`: aprobado.

También se verificaron JWT access/refresh, rechazo de token inválido y
expirado, autenticación requerida, autorización por grupo, redacción de datos,
CRUD, protección de cascadas, actualización transaccional del estado, rutas y
esquema Swagger.
