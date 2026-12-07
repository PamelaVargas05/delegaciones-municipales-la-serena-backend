from django.db import transaction

from .models import SolicitudVecinal


@transaction.atomic
def registrar_atencion(*, atencion, solicitud, usuario):
    solicitud_bloqueada = SolicitudVecinal.objects.select_for_update().get(
        pk=solicitud.pk
    )
    atencion.solicitud = solicitud_bloqueada
    atencion.usuario = usuario
    atencion.save()

    solicitud_bloqueada.estado = atencion.estado
    solicitud_bloqueada.save(update_fields=['estado'])
    return atencion
