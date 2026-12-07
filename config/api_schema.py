from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiResponse


API_ERROR_RESPONSES = {
    400: OpenApiResponse(
        response=OpenApiTypes.OBJECT,
        description='La solicitud contiene datos inválidos.',
    ),
    401: OpenApiResponse(
        response=OpenApiTypes.OBJECT,
        description='La autenticación falta, expiró o no es válida.',
    ),
    403: OpenApiResponse(
        response=OpenApiTypes.OBJECT,
        description='El usuario autenticado no tiene permiso.',
    ),
    404: OpenApiResponse(
        response=OpenApiTypes.OBJECT,
        description='El recurso solicitado no existe.',
    ),
    500: OpenApiResponse(
        response=OpenApiTypes.OBJECT,
        description='Error interno sin detalles de implementación.',
    ),
}

API_CONFLICT_RESPONSE = OpenApiResponse(
    response=OpenApiTypes.OBJECT,
    description='La operación afectaría registros relacionados.',
)
