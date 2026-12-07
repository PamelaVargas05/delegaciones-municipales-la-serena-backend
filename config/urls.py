from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from config.api_views import APITokenObtainPairView, APITokenRefreshView
from usuarios import views as usuario_views


urlpatterns = [
    path('', usuario_views.dashboard, name='inicio'),
    path('dashboard/', usuario_views.dashboard, name='dashboard'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('usuarios/', include('usuarios.urls')),
    path('delegaciones/', include('delegaciones.urls')),
    path('solicitudes/', include('solicitudes.urls')),
    path('api/delegaciones/', include('delegaciones.api_urls')),
    path('api/atenciones/', include('solicitudes.atenciones_api_urls')),
    path('api/solicitudes/', include('solicitudes.api_urls')),
    path('api/tipos-solicitud/', include('solicitudes.tipo_api_urls')),
    path('api/token/', APITokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', APITokenRefreshView.as_view(), name='token_refresh'),
    path('api/schema/', SpectacularAPIView.as_view(), name='api_schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='api_schema'), name='api_docs'),
]

handler404 = 'config.api_errors.api_page_not_found'
handler500 = 'config.api_errors.api_server_error'
