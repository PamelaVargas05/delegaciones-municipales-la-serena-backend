from django.urls import path

from .api_views import TipoSolicitudViewSet

app_name = 'tipos_solicitud_api'

urlpatterns = [
    path(
        '',
        TipoSolicitudViewSet.as_view({'get': 'list', 'post': 'create'}),
        name='list',
    ),
    path(
        '<int:pk>/',
        TipoSolicitudViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'delete': 'destroy',
        }),
        name='detail',
    ),
]
