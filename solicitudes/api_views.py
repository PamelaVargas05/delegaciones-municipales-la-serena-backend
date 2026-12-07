from django.db import transaction
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import (
    OpenApiExample,
    extend_schema,
    extend_schema_view,
)
from rest_framework import generics, status, viewsets
from rest_framework.response import Response

from config.api_permissions import APIModelPermissions, is_api_administrator
from config.api_schema import API_CONFLICT_RESPONSE, API_ERROR_RESPONSES
from .models import AtencionSolicitud, SolicitudVecinal, TipoSolicitud
from .serializers import (
    AtencionSolicitudAdminSerializer,
    AtencionSolicitudUserSerializer,
    AtencionSolicitudWriteSerializer,
    SolicitudVecinalAdminSerializer,
    SolicitudVecinalUserSerializer,
    SolicitudVecinalWriteSerializer,
    TipoSolicitudSerializer,
)


@extend_schema_view(
    list=extend_schema(
        tags=['Solicitudes vecinales'],
        responses=API_ERROR_RESPONSES,
    ),
    retrieve=extend_schema(
        tags=['Solicitudes vecinales'],
        responses=API_ERROR_RESPONSES,
    ),
    create=extend_schema(
        tags=['Solicitudes vecinales'],
        responses=API_ERROR_RESPONSES,
        examples=[
            OpenApiExample(
                'Nueva solicitud',
                value={
                    'folio': 'SOL-EJEMPLO-001',
                    'nombre_ciudadano': 'Nombre de ejemplo',
                    'rut': '12345678-9',
                    'direccion': 'Dirección de ejemplo',
                    'descripcion_problema': 'Descripción de ejemplo.',
                    'delegacion': 1,
                    'tipo_solicitud': 1,
                },
                request_only=True,
            )
        ],
    ),
    update=extend_schema(
        tags=['Solicitudes vecinales'],
        responses=API_ERROR_RESPONSES,
        examples=[
            OpenApiExample(
                'Actualizar solicitud',
                value={
                    'folio': 'SOL-EJEMPLO-001',
                    'nombre_ciudadano': 'Nombre de ejemplo',
                    'rut': '12345678-9',
                    'direccion': 'Dirección de ejemplo',
                    'descripcion_problema': 'Descripción de ejemplo.',
                    'estado': 'En Proceso',
                    'delegacion': 1,
                    'tipo_solicitud': 1,
                },
                request_only=True,
            )
        ],
    ),
    destroy=extend_schema(
        tags=['Solicitudes vecinales'],
        responses={
            **API_ERROR_RESPONSES,
            409: API_CONFLICT_RESPONSE,
        },
    ),
)
class SolicitudVecinalViewSet(viewsets.ModelViewSet):
    queryset = SolicitudVecinal.objects.select_related(
        'delegacion',
        'tipo_solicitud',
    )
    permission_classes = [APIModelPermissions]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == 'destroy':
            return queryset.select_for_update()
        if (
            self.action in {'list', 'retrieve'}
            and not is_api_administrator(self.request.user)
        ):
            queryset = queryset.defer(
                'nombre_ciudadano',
                'rut',
                'direccion',
                'descripcion_problema',
            )
        return queryset

    def get_serializer_class(self):
        if self.action in {'create', 'update'}:
            return SolicitudVecinalWriteSerializer
        if is_api_administrator(self.request.user):
            return SolicitudVecinalAdminSerializer
        return SolicitudVecinalUserSerializer

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.atenciones.exists():
            return Response(
                {
                    'detail': (
                        'No se puede eliminar la solicitud porque tiene '
                        'atenciones asociadas.'
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )

        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    get=extend_schema(
        tags=['Atenciones'],
        responses=API_ERROR_RESPONSES,
    ),
    post=extend_schema(
        tags=['Atenciones'],
        responses=API_ERROR_RESPONSES,
        examples=[
            OpenApiExample(
                'Registrar atención',
                value={
                    'descripcion': 'Solicitud revisada.',
                    'estado': 'En Proceso',
                },
                request_only=True,
            )
        ],
    ),
)
class SolicitudAtencionListCreateAPIView(generics.ListCreateAPIView):
    queryset = AtencionSolicitud.objects.select_related('solicitud')
    permission_classes = [APIModelPermissions]

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            solicitud_id=self.kwargs['solicitud_pk']
        )
        if (
            self.request.method == 'GET'
            and not is_api_administrator(self.request.user)
        ):
            queryset = queryset.defer('descripcion')
        return queryset

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AtencionSolicitudWriteSerializer
        if is_api_administrator(self.request.user):
            return AtencionSolicitudAdminSerializer
        return AtencionSolicitudUserSerializer

    def get_solicitud(self):
        if not hasattr(self, '_solicitud'):
            self._solicitud = get_object_or_404(
                SolicitudVecinal,
                pk=self.kwargs['solicitud_pk'],
            )
        return self._solicitud

    def list(self, request, *args, **kwargs):
        self.get_solicitud()
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(
            solicitud=self.get_solicitud(),
            usuario=self.request.user,
        )


@extend_schema_view(
    get=extend_schema(
        tags=['Atenciones'],
        responses=API_ERROR_RESPONSES,
    ),
)
class AtencionSolicitudListAPIView(generics.ListAPIView):
    queryset = AtencionSolicitud.objects.select_related('solicitud')
    permission_classes = [APIModelPermissions]

    def get_queryset(self):
        queryset = super().get_queryset()
        if not is_api_administrator(self.request.user):
            queryset = queryset.defer('descripcion')
        return queryset

    def get_serializer_class(self):
        if is_api_administrator(self.request.user):
            return AtencionSolicitudAdminSerializer
        return AtencionSolicitudUserSerializer


@extend_schema_view(
    get=extend_schema(
        tags=['Atenciones'],
        responses=API_ERROR_RESPONSES,
    ),
)
class AtencionSolicitudDetailAPIView(generics.RetrieveAPIView):
    queryset = AtencionSolicitud.objects.select_related('solicitud')
    permission_classes = [APIModelPermissions]

    def get_queryset(self):
        queryset = super().get_queryset()
        if not is_api_administrator(self.request.user):
            queryset = queryset.defer('descripcion')
        return queryset

    def get_serializer_class(self):
        if is_api_administrator(self.request.user):
            return AtencionSolicitudAdminSerializer
        return AtencionSolicitudUserSerializer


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
                'Nuevo tipo de solicitud',
                value={
                    'nombre': 'Aseo y ornato',
                    'descripcion': 'Solicitud de ejemplo.',
                    'activo': True,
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
                'Actualizar tipo de solicitud',
                value={
                    'nombre': 'Aseo y ornato',
                    'descripcion': 'Descripción actualizada.',
                    'activo': True,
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
class TipoSolicitudViewSet(viewsets.ModelViewSet):
    queryset = TipoSolicitud.objects.all()
    serializer_class = TipoSolicitudSerializer
    permission_classes = [APIModelPermissions]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == 'destroy':
            queryset = queryset.select_for_update()
        return queryset

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.solicitudes.exists():
            return Response(
                {
                    'detail': (
                        'No se puede eliminar el tipo de solicitud porque '
                        'tiene solicitudes asociadas.'
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )

        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
