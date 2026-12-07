from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from solicitudes.models import SolicitudVecinal

from .models import Delegacion, Meta


class DelegacionAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_superuser(
            username='api-editor',
            password='test-password',
            email='api-editor@example.invalid',
        )
        cls.delegacion = Delegacion.objects.create(
            nombre='Delegación Central',
            direccion='Calle Principal 123',
            telefono='999111222',
            encargado='Encargado de prueba',
        )

    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def test_list_returns_only_public_fields_as_json(self):
        response = self.client.get(reverse('delegaciones_api:list'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(
            response.data,
            [{
                'id': self.delegacion.id,
                'nombre': 'Delegación Central',
                'direccion': 'Calle Principal 123',
            }],
        )

    def test_detail_returns_delegacion(self):
        response = self.client.get(
            reverse(
                'delegaciones_api:detail',
                kwargs={'pk': self.delegacion.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn('telefono', response.data)
        self.assertNotIn('encargado', response.data)

    def test_detail_returns_not_found_for_unknown_id(self):
        response = self.client.get(
            reverse('delegaciones_api:detail', kwargs={'pk': 99999})
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_delegacion(self):
        response = self.client.post(
            reverse('delegaciones_api:list'),
            {
                'nombre': 'Delegación Norte',
                'direccion': 'Avenida Norte 456',
                'telefono': '999333444',
                'encargado': 'Encargado Norte',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            set(response.data),
            {'id', 'nombre', 'direccion'},
        )
        created = Delegacion.objects.get(nombre='Delegación Norte')
        self.assertEqual(created.telefono, '999333444')
        self.assertEqual(created.encargado, 'Encargado Norte')

    def test_create_rejects_duplicate_name(self):
        response = self.client.post(
            reverse('delegaciones_api:list'),
            {
                'nombre': self.delegacion.nombre,
                'direccion': 'Otra dirección',
                'encargado': 'Otro encargado',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('nombre', response.data)

    def test_create_rejects_unknown_fields(self):
        response = self.client.post(
            reverse('delegaciones_api:list'),
            {
                'nombre': 'Delegación Sur',
                'direccion': 'Avenida Sur 789',
                'encargado': 'Encargado Sur',
                'email': 'no-es-un-campo',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_create_rejects_telephone_longer_than_model_limit(self):
        response = self.client.post(
            reverse('delegaciones_api:list'),
            {
                'nombre': 'Delegación Sur',
                'direccion': 'Avenida Sur 789',
                'telefono': '1' * 31,
                'encargado': 'Encargado Sur',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('telefono', response.data)

    def test_put_updates_delegacion_without_returning_contact_data(self):
        response = self.client.put(
            reverse(
                'delegaciones_api:detail',
                kwargs={'pk': self.delegacion.pk},
            ),
            {
                'nombre': 'Delegación Central Actualizada',
                'direccion': 'Calle Nueva 321',
                'telefono': '999555666',
                'encargado': 'Encargado Actualizado',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            set(response.data),
            {'id', 'nombre', 'direccion'},
        )
        self.delegacion.refresh_from_db()
        self.assertEqual(self.delegacion.nombre, 'Delegación Central Actualizada')
        self.assertEqual(self.delegacion.telefono, '999555666')
        self.assertEqual(self.delegacion.encargado, 'Encargado Actualizado')

    def test_delete_delegacion_without_relations(self):
        response = self.client.delete(
            reverse(
                'delegaciones_api:detail',
                kwargs={'pk': self.delegacion.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Delegacion.objects.filter(pk=self.delegacion.pk).exists()
        )

    def test_delete_with_related_records_returns_conflict_without_cascade(self):
        Meta.objects.create(
            titulo='Meta de prueba',
            porcentaje=25,
            delegacion=self.delegacion,
        )
        solicitud = SolicitudVecinal.objects.create(
            folio='API-REL-001',
            nombre_ciudadano='Ciudadano de prueba',
            rut='12345678-9',
            direccion='Dirección de prueba',
            descripcion_problema='Problema de prueba',
            delegacion=self.delegacion,
        )

        response = self.client.delete(
            reverse(
                'delegaciones_api:detail',
                kwargs={'pk': self.delegacion.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertIn('asociadas', response.data['detail'])
        self.assertTrue(
            Delegacion.objects.filter(pk=self.delegacion.pk).exists()
        )
        self.assertTrue(Meta.objects.filter(delegacion=self.delegacion).exists())
        self.assertTrue(
            SolicitudVecinal.objects.filter(pk=solicitud.pk).exists()
        )

    def test_unauthenticated_user_cannot_create_delegacion(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            reverse('delegaciones_api:list'),
            {
                'nombre': 'Delegación No Autorizada',
                'direccion': 'Dirección',
                'encargado': 'Encargado',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(
            Delegacion.objects.filter(
                nombre='Delegación No Autorizada'
            ).exists()
        )

    def test_patch_is_not_exposed(self):
        response = self.client.patch(
            reverse('delegaciones_api:list'),
            {'nombre': 'No permitido'},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
