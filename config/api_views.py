from drf_spectacular.utils import (
    OpenApiExample,
    extend_schema,
    extend_schema_view,
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .api_schema import API_ERROR_RESPONSES


@extend_schema_view(
    post=extend_schema(
        tags=['Autenticación'],
        description='Obtiene un par de tokens usando las credenciales de Django.',
        responses=API_ERROR_RESPONSES,
        examples=[
            OpenApiExample(
                'Credenciales',
                value={'username': 'usuario', 'password': 'contraseña'},
                request_only=True,
            )
        ],
    )
)
class APITokenObtainPairView(TokenObtainPairView):
    pass


@extend_schema_view(
    post=extend_schema(
        tags=['Autenticación'],
        description='Emite un nuevo access token a partir del refresh token.',
        responses=API_ERROR_RESPONSES,
        examples=[
            OpenApiExample(
                'Renovar access token',
                value={'refresh': '<refresh-token>'},
                request_only=True,
            )
        ],
    )
)
class APITokenRefreshView(TokenRefreshView):
    pass
