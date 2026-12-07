from django.db import transaction
from drf_spectacular.utils import (
    OpenApiExample,
    extend_schema,
    extend_schema_view,
)
from rest_framework import status, viewsets
from rest_framework.response import Response

from config.api_permissions import APIModelPermissions
from config.api_schema import API_CONFLICT_RESPONSE, API_ERROR_RESPONSES
from .models import Delegacion
from .serializers import DelegacionSerializer, DelegacionWriteSerializer


@extend_schema_view(
    list=extend_schema(
        tags=['Mantenedores'],
        responses=API_ERROR_RESPONSES,
    ),
    retrieve=extend_schema(
        tags=['Mantenedores'],
        responses=API_ERROR_RESPONSES,
    ),
    create=extend_schema(
        tags=['Mantenedores'],
        responses=API_ERROR_RESPONSES,
        examples=[
            OpenApiExample(
                'Nueva delegación',
                value={
                    'nombre': 'Delegación Norte',
                    'direccion': 'Avenida de ejemplo 123',
                    'telefono': '987654321',
                    'encargado': 'Encargado de prueba',
                },
                request_only=True,
            )
        ],
    ),
    update=extend_schema(
        tags=['Mantenedores'],
        responses=API_ERROR_RESPONSES,
        examples=[
            OpenApiExample(
                'Actualizar delegación',
                value={
                    'nombre': 'Delegación Norte',
                    'direccion': 'Avenida de ejemplo 123',
                    'telefono': '987654321',
                    'encargado': 'Encargado de prueba',
                },
                request_only=True,
            )
        ],
    ),
    destroy=extend_schema(
        tags=['Mantenedores'],
        responses={
            **API_ERROR_RESPONSES,
            409: API_CONFLICT_RESPONSE,
        },
    ),
)
class DelegacionViewSet(viewsets.ModelViewSet):
    queryset = Delegacion.objects.all()
    serializer_class = DelegacionSerializer
    permission_classes = [APIModelPermissions]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == 'destroy':
            queryset = queryset.select_for_update()
        return queryset

    def get_serializer_class(self):
        if self.action in {'create', 'update'}:
            return DelegacionWriteSerializer
        return DelegacionSerializer

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.metas.exists() or instance.solicitudes_vecinales.exists():
            return Response(
                {
                    'detail': (
                        'No se puede eliminar la delegación porque tiene '
                        'metas o solicitudes asociadas.'
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )

        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
