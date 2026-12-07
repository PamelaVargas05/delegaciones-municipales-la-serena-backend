from django.urls import path

from .api_views import (
    AtencionSolicitudDetailAPIView,
    SolicitudAtencionListCreateAPIView,
    SolicitudVecinalViewSet,
)

app_name = 'solicitudes_api'

urlpatterns = [
    path(
        '',
        SolicitudVecinalViewSet.as_view({'get': 'list', 'post': 'create'}),
        name='solicitudes-list',
    ),
    path(
        '<int:pk>/',
        SolicitudVecinalViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'delete': 'destroy',
        }),
        name='solicitudes-detail',
    ),
    path(
        '<int:solicitud_pk>/atenciones/',
        SolicitudAtencionListCreateAPIView.as_view(),
        name='atenciones-list-create',
    ),
    path(
        'atenciones/<int:pk>/',
        AtencionSolicitudDetailAPIView.as_view(),
        name='atenciones-detail',
    ),
]
