from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from delegaciones.models import Delegacion

from .models import AtencionSolicitud, SolicitudVecinal, TipoSolicitud


class TipoSolicitudAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_superuser(
            username='api-editor',
            password='test-password',
            email='api-editor@example.invalid',
        )
        cls.tipo_solicitud = TipoSolicitud.objects.create(
            nombre='Alumbrado público',
            descripcion='Problemas relacionados con luminarias.',
            activo=False,
        )

    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def test_list_returns_types_as_json(self):
        response = self.client.get(reverse('tipos_solicitud_api:list'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(
            response.data,
            [{
                'id': self.tipo_solicitud.id,
                'nombre': 'Alumbrado público',
                'descripcion': 'Problemas relacionados con luminarias.',
                'activo': False,
            }],
        )

    def test_detail_returns_tipo_solicitud(self):
        response = self.client.get(
            reverse(
                'tipos_solicitud_api:detail',
                kwargs={'pk': self.tipo_solicitud.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nombre'], 'Alumbrado público')

    def test_detail_returns_not_found_for_unknown_id(self):
        response = self.client.get(
            reverse('tipos_solicitud_api:detail', kwargs={'pk': 99999})
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_tipo_solicitud(self):
        response = self.client.post(
            reverse('tipos_solicitud_api:list'),
            {
                'nombre': 'Aseo y ornato',
                'descripcion': 'Solicitud sobre aseo municipal.',
                'activo': True,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['nombre'], 'Aseo y ornato')
        self.assertTrue(
            TipoSolicitud.objects.filter(
                nombre='Aseo y ornato',
                activo=True,
            ).exists()
        )

    def test_create_rejects_duplicate_name(self):
        response = self.client.post(
            reverse('tipos_solicitud_api:list'),
            {'nombre': self.tipo_solicitud.nombre},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nombre', response.data)

    def test_create_rejects_missing_required_name(self):
        response = self.client.post(
            reverse('tipos_solicitud_api:list'),
            {'descripcion': 'Sin nombre'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nombre', response.data)

    def test_create_rejects_unknown_fields(self):
        response = self.client.post(
            reverse('tipos_solicitud_api:list'),
            {
                'nombre': 'Otro tipo',
                'telefono': 'No es un campo del modelo',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('telefono', response.data)

    def test_put_updates_tipo_solicitud(self):
        response = self.client.put(
            reverse(
                'tipos_solicitud_api:detail',
                kwargs={'pk': self.tipo_solicitud.pk},
            ),
            {
                'nombre': 'Alumbrado actualizado',
                'descripcion': 'Descripción actualizada.',
                'activo': True,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nombre'], 'Alumbrado actualizado')
        self.tipo_solicitud.refresh_from_db()
        self.assertEqual(
            self.tipo_solicitud.descripcion,
            'Descripción actualizada.',
        )
        self.assertTrue(self.tipo_solicitud.activo)

    def test_delete_tipo_solicitud_without_relations(self):
        response = self.client.delete(
            reverse(
                'tipos_solicitud_api:detail',
                kwargs={'pk': self.tipo_solicitud.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            TipoSolicitud.objects.filter(pk=self.tipo_solicitud.pk).exists()
        )

    def test_delete_with_related_solicitud_returns_conflict(self):
        delegacion = Delegacion.objects.create(
            nombre='Delegación para relación',
            direccion='Dirección de prueba',
            encargado='Encargado de prueba',
        )
        solicitud = SolicitudVecinal.objects.create(
            folio='API-TIPO-REL-001',
            nombre_ciudadano='Ciudadano de prueba',
            rut='12345678-9',
            direccion='Dirección de prueba',
            descripcion_problema='Problema de prueba',
            delegacion=delegacion,
            tipo_solicitud=self.tipo_solicitud,
        )

        response = self.client.delete(
            reverse(
                'tipos_solicitud_api:detail',
                kwargs={'pk': self.tipo_solicitud.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn('asociadas', response.data['detail'])
        self.assertTrue(
            TipoSolicitud.objects.filter(pk=self.tipo_solicitud.pk).exists()
        )
        solicitud.refresh_from_db()
        self.assertEqual(solicitud.tipo_solicitud_id, self.tipo_solicitud.pk)

    def test_unauthenticated_user_cannot_create_tipo_solicitud(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            reverse('tipos_solicitud_api:list'),
            {'nombre': 'No autorizado'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(
            TipoSolicitud.objects.filter(nombre='No autorizado').exists()
        )

    def test_patch_is_not_exposed(self):
        response = self.client.patch(
            reverse('tipos_solicitud_api:list'),
            {'nombre': 'No permitido'},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )


class SolicitudAtencionAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            username='api-admin',
            password='test-password',
            email='api-admin@example.invalid',
        )
        cls.reader = get_user_model().objects.create_user(
            username='api-reader',
            password='test-password',
        )
        cls.reader_group = Group.objects.create(name='API Reader')
        cls.reader.groups.add(cls.reader_group)
        cls.administrator = get_user_model().objects.create_user(
            username='api-group-admin',
            password='test-password',
        )
        cls.administrator_group = Group.objects.create(name='Administrador')
        solicitud_content_type = ContentType.objects.get_for_model(
            SolicitudVecinal
        )
        view_solicitud = Permission.objects.get(
            codename='view_solicitudvecinal',
            content_type=solicitud_content_type,
        )
        cls.administrator_group.permissions.add(view_solicitud)
        cls.administrator.groups.add(cls.administrator_group)
        cls.delegacion = Delegacion.objects.create(
            nombre='Delegación API',
            direccion='Dirección de prueba',
            encargado='Encargado de prueba',
        )
        cls.tipo_solicitud = TipoSolicitud.objects.create(
            nombre='Aseo API',
            descripcion='Solicitudes de aseo.',
        )
        cls.solicitud = SolicitudVecinal.objects.create(
            folio='API-SOL-001',
            nombre_ciudadano='Vecino Privado',
            rut='12345678-9',
            direccion='Dirección privada',
            descripcion_problema='Detalle privado del problema.',
            delegacion=cls.delegacion,
            tipo_solicitud=cls.tipo_solicitud,
        )

    def setUp(self):
        self.client.force_authenticate(user=self.admin)

    def test_jwt_obtain_and_refresh_tokens(self):
        response = self.client.post(
            reverse('token_obtain_pair'),
            {'username': 'api-admin', 'password': 'test-password'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

        self.client.force_authenticate(user=None)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {response.data['access']}"
        )
        protected_response = self.client.get(
            reverse('solicitudes_api:solicitudes-list')
        )
        self.assertEqual(
            protected_response.status_code,
            status.HTTP_200_OK,
        )

        refresh_response = self.client.post(
            reverse('token_refresh'),
            {'refresh': response.data['refresh']},
            format='json',
        )
        self.assertEqual(
            refresh_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertIn('access', refresh_response.data)

    def test_solicitud_api_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            reverse('solicitudes_api:solicitudes-list')
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_solicitud_create_rejects_responsible_user_input(self):
        response = self.client.post(
            reverse('solicitudes_api:solicitudes-list'),
            {
                'folio': 'API-SOL-002',
                'nombre_ciudadano': 'Vecino de prueba',
                'rut': '98765432-1',
                'direccion': 'Otra dirección',
                'descripcion_problema': 'Problema.',
                'delegacion': self.delegacion.pk,
                'usuario': self.reader.pk,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('usuario', response.data)
        self.assertFalse(
            SolicitudVecinal.objects.filter(folio='API-SOL-002').exists()
        )

    def test_solicitud_create_and_update(self):
        create_response = self.client.post(
            reverse('solicitudes_api:solicitudes-list'),
            {
                'folio': 'API-SOL-002',
                'nombre_ciudadano': 'Vecino de prueba',
                'rut': '98765432-1',
                'direccion': 'Otra dirección',
                'descripcion_problema': 'Problema.',
                'delegacion': self.delegacion.pk,
                'tipo_solicitud': self.tipo_solicitud.pk,
            },
            format='json',
        )

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn('nombre_ciudadano', create_response.data)
        created = SolicitudVecinal.objects.get(folio='API-SOL-002')
        update_response = self.client.put(
            reverse(
                'solicitudes_api:solicitudes-detail',
                kwargs={'pk': created.pk},
            ),
            {
                'folio': 'API-SOL-002',
                'nombre_ciudadano': 'Vecino actualizado',
                'rut': '98765432-1',
                'direccion': 'Dirección actualizada',
                'descripcion_problema': 'Problema actualizado.',
                'estado': SolicitudVecinal.Estado.EN_PROCESO,
                'delegacion': self.delegacion.pk,
                'tipo_solicitud': self.tipo_solicitud.pk,
            },
            format='json',
        )

        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        created.refresh_from_db()
        self.assertEqual(created.nombre_ciudadano, 'Vecino actualizado')
        self.assertEqual(
            created.estado,
            SolicitudVecinal.Estado.EN_PROCESO,
        )

    def test_solicitud_create_rejects_invalid_state(self):
        response = self.client.post(
            reverse('solicitudes_api:solicitudes-list'),
            {
                'folio': 'API-SOL-002',
                'nombre_ciudadano': 'Vecino de prueba',
                'rut': '98765432-1',
                'direccion': 'Otra dirección',
                'descripcion_problema': 'Problema.',
                'estado': 'Inventado',
                'delegacion': self.delegacion.pk,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('estado', response.data)

    def test_attention_create_rejects_invalid_state(self):
        response = self.client.post(
            reverse(
                'solicitudes_api:atenciones-list-create',
                kwargs={'solicitud_pk': self.solicitud.pk},
            ),
            {'descripcion': 'Descripción.', 'estado': 'Inventado'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('estado', response.data)
        self.solicitud.refresh_from_db()
        self.assertEqual(
            self.solicitud.estado,
            SolicitudVecinal.Estado.PENDIENTE,
        )
        self.assertFalse(
            AtencionSolicitud.objects.filter(
                solicitud=self.solicitud
            ).exists()
        )

    def test_solicitud_delete_without_relations(self):
        response = self.client.delete(
            reverse(
                'solicitudes_api:solicitudes-detail',
                kwargs={'pk': self.solicitud.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            SolicitudVecinal.objects.filter(pk=self.solicitud.pk).exists()
        )

    def test_solicitud_delete_with_attention_returns_conflict(self):
        AtencionSolicitud.objects.create(
            solicitud=self.solicitud,
            usuario=self.admin,
            descripcion='Atención registrada.',
            estado=SolicitudVecinal.Estado.EN_PROCESO,
        )

        response = self.client.delete(
            reverse(
                'solicitudes_api:solicitudes-detail',
                kwargs={'pk': self.solicitud.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(
            SolicitudVecinal.objects.filter(pk=self.solicitud.pk).exists()
        )
        self.assertEqual(
            AtencionSolicitud.objects.filter(
                solicitud=self.solicitud
            ).count(),
            1,
        )

    def test_create_attention_assigns_authenticated_user_and_updates_status(self):
        response = self.client.post(
            reverse(
                'solicitudes_api:atenciones-list-create',
                kwargs={'solicitud_pk': self.solicitud.pk},
            ),
            {
                'descripcion': 'Solicitud revisada.',
                'estado': SolicitudVecinal.Estado.EN_PROCESO,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        atencion = AtencionSolicitud.objects.get(solicitud=self.solicitud)
        self.assertEqual(atencion.usuario, self.admin)
        self.assertEqual(
            atencion.estado,
            SolicitudVecinal.Estado.EN_PROCESO,
        )
        self.solicitud.refresh_from_db()
        self.assertEqual(
            self.solicitud.estado,
            SolicitudVecinal.Estado.EN_PROCESO,
        )
        self.assertNotIn('descripcion', response.data)
        self.assertNotIn('usuario', response.data)

    def test_create_attention_rejects_client_supplied_user(self):
        response = self.client.post(
            reverse(
                'solicitudes_api:atenciones-list-create',
                kwargs={'solicitud_pk': self.solicitud.pk},
            ),
            {
                'descripcion': 'Solicitud revisada.',
                'estado': SolicitudVecinal.Estado.EN_PROCESO,
                'usuario': self.reader.pk,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('usuario', response.data)
        self.assertFalse(
            AtencionSolicitud.objects.filter(
                solicitud=self.solicitud
            ).exists()
        )

    def test_attention_history_and_detail_are_readable(self):
        atencion = AtencionSolicitud.objects.create(
            solicitud=self.solicitud,
            usuario=self.admin,
            descripcion='Detalle interno.',
            estado=SolicitudVecinal.Estado.PENDIENTE,
        )
        list_response = self.client.get(
            reverse(
                'solicitudes_api:atenciones-list-create',
                kwargs={'solicitud_pk': self.solicitud.pk},
            )
        )
        detail_response = self.client.get(
            reverse(
                'solicitudes_api:atenciones-detail',
                kwargs={'pk': atencion.pk},
            )
        )
        global_list_response = self.client.get(
            reverse('atenciones_api:list')
        )

        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            global_list_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(len(list_response.data), 1)
        self.assertEqual(len(global_list_response.data), 1)
        self.assertEqual(detail_response.data['id'], atencion.pk)

    def test_attention_update_is_not_exposed(self):
        atencion = AtencionSolicitud.objects.create(
            solicitud=self.solicitud,
            usuario=self.admin,
            descripcion='Detalle interno.',
            estado=SolicitudVecinal.Estado.PENDIENTE,
        )

        response = self.client.put(
            reverse(
                'solicitudes_api:atenciones-detail',
                kwargs={'pk': atencion.pk},
            ),
            {'estado': SolicitudVecinal.Estado.RESUELTO},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    @override_settings(API_USER_GROUP='API Reader')
    def test_configured_reader_sees_no_personal_or_sensitive_fields(self):
        self.client.force_authenticate(user=self.reader)

        response = self.client.get(
            reverse('solicitudes_api:solicitudes-list')
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            set(response.data[0]),
            {
                'id',
                'folio',
                'fecha_ingreso',
                'estado',
                'delegacion',
                'tipo_solicitud',
            },
        )
        self.assertNotIn('nombre_ciudadano', response.data[0])
        self.assertNotIn('rut', response.data[0])
        self.assertNotIn('direccion', response.data[0])
        self.assertNotIn('descripcion_problema', response.data[0])

    def test_administrator_group_can_access_administrative_fields(self):
        self.client.force_authenticate(user=self.administrator)

        response = self.client.get(
            reverse(
                'solicitudes_api:solicitudes-detail',
                kwargs={'pk': self.solicitud.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data['nombre_ciudadano'],
            'Vecino Privado',
        )
        self.assertEqual(response.data['rut'], '12345678-9')
        self.assertEqual(
            response.data['descripcion_problema'],
            'Detalle privado del problema.',
        )

    @override_settings(API_USER_GROUP='API Reader')
    def test_configured_reader_cannot_create_records(self):
        self.client.force_authenticate(user=self.reader)

        response = self.client.post(
            reverse('solicitudes_api:solicitudes-list'),
            {
                'folio': 'API-SOL-003',
                'nombre_ciudadano': 'Vecino de prueba',
                'rut': '12345123-4',
                'direccion': 'Dirección',
                'descripcion_problema': 'Problema.',
                'delegacion': self.delegacion.pk,
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(
            SolicitudVecinal.objects.filter(folio='API-SOL-003').exists()
        )

    @override_settings(API_USER_GROUP='API Reader')
    def test_configured_reader_sees_no_attention_description_or_user(self):
        self.client.force_authenticate(user=self.reader)
        atencion = AtencionSolicitud.objects.create(
            solicitud=self.solicitud,
            usuario=self.admin,
            descripcion='Detalle interno.',
            estado=SolicitudVecinal.Estado.PENDIENTE,
        )

        response = self.client.get(
            reverse(
                'solicitudes_api:atenciones-detail',
                kwargs={'pk': atencion.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(set(response.data), {'id', 'solicitud', 'estado', 'fecha'})
        self.assertNotIn('descripcion', response.data)
        self.assertNotIn('usuario', response.data)

    def test_schema_and_swagger_ui_are_available(self):
        self.client.force_authenticate(user=None)

        schema_response = self.client.get(reverse('api_schema'))
        docs_response = self.client.get(reverse('api_docs'))

        self.assertEqual(schema_response.status_code, status.HTTP_200_OK)
        self.assertEqual(docs_response.status_code, status.HTTP_200_OK)
        paths = schema_response.data['paths']
        self.assertIn('/api/delegaciones/', paths)
        self.assertIn('/api/tipos-solicitud/', paths)
        self.assertIn('/api/atenciones/', paths)
        self.assertIn('/api/solicitudes/', paths)
        self.assertIn('/api/solicitudes/{solicitud_pk}/atenciones/', paths)
        self.assertIn('/api/solicitudes/atenciones/{id}/', paths)
        self.assertIn('post', paths['/api/token/'])
        self.assertIn('post', paths['/api/token/refresh/'])
        self.assertIn(
            '409',
            paths['/api/solicitudes/{id}/']['delete']['responses'],
        )
        schemes = schema_response.data['components']['securitySchemes']
        self.assertTrue(
            any(
                scheme.get('type') == 'http'
                and scheme.get('scheme') == 'bearer'
                for scheme in schemes.values()
            )
        )
        self.assertIn('swagger-ui', docs_response.content.decode())

    @override_settings(DEBUG=False)
    def test_unknown_api_route_returns_json_404(self):
        self.client.force_authenticate(user=None)

        response = self.client.get('/api/not-a-real-endpoint/')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(
            response.json(),
            {'detail': 'El recurso solicitado no existe.'},
        )

    def test_invalid_jwt_is_rejected(self):
        self.client.force_authenticate(user=None)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid-token')

        response = self.client.get(
            reverse('solicitudes_api:solicitudes-list')
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_expired_jwt_is_rejected(self):
        self.client.force_authenticate(user=None)
        access_token = RefreshToken.for_user(self.admin).access_token
        access_token.set_exp(lifetime=timedelta(seconds=-1))
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )

        response = self.client.get(
            reverse('solicitudes_api:solicitudes-list')
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
