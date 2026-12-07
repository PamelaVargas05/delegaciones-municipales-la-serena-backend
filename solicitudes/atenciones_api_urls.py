from django.urls import path

from .api_views import AtencionSolicitudListAPIView

app_name = 'atenciones_api'

urlpatterns = [
    path('', AtencionSolicitudListAPIView.as_view(), name='list'),
]
