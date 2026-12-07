from django.urls import path

from .api_views import DelegacionViewSet

app_name = 'delegaciones_api'

urlpatterns = [
    path(
        '',
        DelegacionViewSet.as_view({'get': 'list', 'post': 'create'}),
        name='list',
    ),
    path(
        '<int:pk>/',
        DelegacionViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'delete': 'destroy',
        }),
        name='detail',
    ),
]
