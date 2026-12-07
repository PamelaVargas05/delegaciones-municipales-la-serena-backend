# PENDIENTES — Evaluación 4 Backend

Documento de continuidad para Pamela y Valentina. Resume lo implementado, las verificaciones realizadas y las tareas que faltan para cerrar la evaluación.

> **Importante:** Valentina no necesita reconstruir la API. La implementación está en la rama indicada abajo. Su parte principal es revisar, probar la integración, registrar resultados y coordinar con Pamela las decisiones pendientes.

## 1. Estado del trabajo

La implementación de la API REST está realizada y publicada en:

- Repositorio: `PamelaVargas05/delegaciones-municipales-la-serena-backend`
- Rama: `feature/evaluacion4-api-pamela`
- Commit inicial de la implementación: `f60b5f3`

### Trabajo implementado por Pamela

- API REST para delegaciones y tipos de solicitud.
- API REST para solicitudes vecinales y atenciones.
- Autenticación JWT con access y refresh tokens.
- Permisos y serializers diferenciados por perfil.
- Manejo centralizado de errores.
- Documentación OpenAPI y Swagger.
- Pruebas automatizadas de la API.
- Configuración de seguridad y plantillas de referencia para una futura preparación de producción.
- Actualización de README y documentación técnica.

### Verificaciones ya realizadas

- [x] `python manage.py check`: aprobado.
- [x] `python manage.py test`: 44 pruebas aprobadas en entorno local con base temporal.
- [x] `pip check`: sin dependencias rotas.
- [x] `python manage.py makemigrations --check --dry-run`: sin cambios de modelos detectados.
- [x] `python manage.py spectacular --validate`: aprobado.
- [x] `git diff --check`: sin errores.
- [x] Swagger abrió correctamente en `/api/docs/`.
- [x] `POST /api/token/` respondió HTTP 200 y entregó access y refresh.
- [x] Swagger aceptó la autorización JWT.
- [x] Se comprobó la conexión local con la base AWS mediante túnel SSH.
- [x] El inicio de sesión web del administrador funcionó.
- [x] En AWS, `showmigrations solicitudes` mostró aplicadas las migraciones 0001, 0002 y 0003.

**Distinción importante:** se comprobó la conexión local con la base de datos AWS, pero la nueva API de Evaluación 4 todavía no está desplegada en el servidor AWS. No asumir que Swagger abierto en `127.0.0.1` significa que la API ya está publicada en producción.

## 2. Cómo obtener la rama

Valentina debe abrir una terminal en su copia del repositorio y ejecutar:

```bash
git fetch origin
git switch -c feature/evaluacion4-api-pamela origin/feature/evaluacion4-api-pamela
```

Si ya tiene creada esa rama:

```bash
git switch feature/evaluacion4-api-pamela
git pull
```

Después debe leer también `HANDOFF_PARA_VALENTINA.md`, que contiene el detalle técnico de endpoints, permisos, decisiones y archivos implementados.

## 3. Pendientes de Valentina: validación e integración

### A. Preparar y comprobar el entorno

- [ ] Instalar las dependencias declaradas en `requirements.txt` dentro de su entorno virtual.
- [ ] Configurar sus propias variables de entorno; no copiar secretos de otra persona.
- [ ] Ejecutar las pruebas en entorno local/de pruebas, nunca contra la base de producción.
- [ ] Confirmar que el proyecto y Swagger inician correctamente.

Comandos de revisión:

```bash
python manage.py check
python manage.py test
pip check
python manage.py makemigrations --check --dry-run
python manage.py spectacular --validate
```

**Cuidado:** antes de ejecutar `python manage.py test`, confirmar que la configuración use SQLite/base temporal y no la base AWS. No ejecutar la suite de pruebas contra producción.

### B. Probar autenticación y Swagger

- [ ] Abrir `/api/docs/` y comprobar que se muestra Swagger.
- [ ] Probar `POST /api/token/` con una cuenta de prueba autorizada.
- [ ] Probar `POST /api/token/refresh/`.
- [ ] Autorizar Swagger usando el access token.
- [ ] Confirmar que una petición protegida sin token sea rechazada.
- [ ] Confirmar que tokens inválidos o expirados sean rechazados.

No guardar ni compartir contraseñas, access tokens, refresh tokens ni claves en capturas, archivos o mensajes.

### C. Probar endpoints con datos aislados

Realizar las pruebas en un entorno local/de pruebas con registros ficticios. No eliminar ni modificar datos reales de vecinos.

- [ ] Delegaciones: GET, POST, GET por ID, PUT y DELETE.
- [ ] Tipos de solicitud: GET, POST, GET por ID, PUT y DELETE.
- [ ] Solicitudes: GET, POST, GET por ID, PUT y DELETE.
- [ ] Atenciones: listar, crear para una solicitud y consultar detalle/historial.
- [ ] Confirmar que las eliminaciones bloqueadas por relaciones respondan `409 Conflict`.
- [ ] Confirmar que una solicitud con atenciones no pueda eliminarse.
- [ ] Confirmar que el responsable de una atención se asigne desde el usuario autenticado.

### D. Validar permisos y privacidad

- [ ] Probar con una cuenta Administrador.
- [ ] Probar con una cuenta Supervisor.
- [ ] Probar con una cuenta Administrativo.
- [ ] Verificar las operaciones permitidas según los permisos Django de cada perfil.
- [ ] Confirmar que los perfiles no administrativos no reciban campos personales/administrativos restringidos.
- [ ] Confirmar que los endpoints protegidos rechacen usuarios no autenticados.

No cambiar grupos, permisos ni membresías de usuarios reales durante estas pruebas.

### E. Comprobar que la web anterior siga funcionando

- [ ] Probar inicio y cierre de sesión web.
- [ ] Revisar las vistas principales existentes.
- [ ] Confirmar que la autenticación por sesión sigue funcionando.
- [ ] Registrar cualquier error encontrado y coordinar los cambios con Pamela.

## 4. Decisiones que Pamela y Valentina deben acordar

- [ ] **Perfil Usuario:** actualmente el proyecto contempla Administrador, Supervisor y Administrativo; no hay un grupo Usuario formal. Decidir si se necesita, quién lo administrará y qué permisos tendrá. Hasta acordarlo, mantener `API_USER_GROUP` vacío y no crear grupos ni asignar usuarios.
- [ ] **Modificar o eliminar atenciones:** actualmente no se habilitó editar ni eliminar atenciones para proteger el historial. Definir reglas de negocio antes de agregar PUT, PATCH o DELETE.
- [ ] **Compatibilidad de dependencias:** revisar la compatibilidad documentada de Django, Django REST Framework y SimpleJWT antes de actualizar versiones o desplegar. Si se modifica alguna dependencia, repetir las pruebas.

## 5. Despliegue en AWS — pendiente de autorización

La API nueva de Evaluación 4 todavía no está desplegada en AWS. Antes de hacerlo:

- [ ] Acordar quién autoriza y ejecuta el despliegue.
- [ ] Confirmar dominio, HTTPS/TLS, hosts permitidos y configuración real de Nginx/Gunicorn.
- [ ] Configurar secretos y variables de entorno fuera del repositorio, con permisos restringidos.
- [ ] Confirmar las dependencias del sistema necesarias para `mysqlclient`.
- [ ] Respaldar la base de datos de destino.
- [ ] Volver a consultar el estado real de las migraciones y revisar el plan antes de aplicar cambios.
- [ ] Aplicar únicamente cambios aprobados y en una ventana coordinada.
- [ ] Ejecutar `collectstatic` cuando corresponda y verificar los servicios.
- [ ] Probar la API y la web después del despliegue.

La comprobación realizada el 7 de diciembre de 2026 mostró que en AWS las migraciones de `solicitudes` 0001, 0002 y 0003 estaban aplicadas. Verificar nuevamente antes de cualquier despliegue; el estado de SQLite local puede ser distinto.

No desplegar plantillas con valores de ejemplo, no inventar dominios ni certificados y no ejecutar migraciones en producción sin respaldo y autorización.

## 6. Evidencias que debe dejar Valentina

- [ ] Lista de pruebas realizadas y resultado de cada una.
- [ ] Capturas de Swagger y respuestas representativas, ocultando tokens y datos personales.
- [ ] Resultado de pruebas de permisos por perfil.
- [ ] Confirmación de que la web anterior sigue funcionando.
- [ ] Lista de errores encontrados y cambios requeridos, si los hay.
- [ ] Acuerdos tomados con Pamela sobre el perfil Usuario y las reglas de atenciones.
- [ ] Estado del despliegue: pendiente o realizado con autorización y evidencia.

## 7. Coordinación de equipo

- Pamela implementó la API y dejó los cambios en la rama publicada.
- Valentina debe encargarse de la revisión de integración, validación y evidencias indicadas en este documento.
- Las decisiones funcionales, los cambios de permisos y cualquier acción sobre AWS deben acordarse entre ambas.
- No rehacer la API, no descartar cambios existentes y no trabajar directamente sobre `main` sin coordinación.

## 8. Seguridad de credenciales

- [ ] Confirmar que `.env`, bases de datos locales y entornos virtuales estén excluidos de Git.
- [ ] No publicar contraseñas, tokens, claves privadas ni `SECRET_KEY`.
- [ ] Mantener las credenciales únicamente en variables de entorno/archivos locales protegidos.
- [ ] Si una credencial real fue incluida anteriormente en un archivo o commit de Git, cambiarla. Borrar el texto del archivo actual no elimina el secreto del historial de Git.
