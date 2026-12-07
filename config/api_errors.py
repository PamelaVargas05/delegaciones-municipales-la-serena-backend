from django.http import JsonResponse
from django.views.defaults import page_not_found, server_error


def api_page_not_found(request, exception):
    if request.path.startswith('/api/'):
        return JsonResponse(
            {'detail': 'El recurso solicitado no existe.'},
            status=404,
        )
    return page_not_found(request, exception)


def api_server_error(request):
    if request.path.startswith('/api/'):
        return JsonResponse(
            {'detail': 'Ocurrió un error interno del servidor.'},
            status=500,
        )
    return server_error(request)
