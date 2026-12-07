from django.conf import settings
from rest_framework.permissions import SAFE_METHODS, DjangoModelPermissions


def is_api_administrator(user):
    return bool(
        user.is_authenticated
        and (
            user.is_superuser
            or user.groups.filter(name='Administrador').exists()
        )
    )


def is_configured_api_user(user):
    group_name = getattr(settings, 'API_USER_GROUP', '')
    return bool(
        group_name
        and user.is_authenticated
        and user.groups.filter(name=group_name).exists()
    )


class APIModelPermissions(DjangoModelPermissions):
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': [],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }

    def has_permission(self, request, view):
        if (
            request.method in SAFE_METHODS
            and is_configured_api_user(request.user)
            and not is_api_administrator(request.user)
        ):
            return True
        return super().has_permission(request, view)

    def has_object_permission(self, request, view, obj):
        if (
            request.method in SAFE_METHODS
            and is_configured_api_user(request.user)
            and not is_api_administrator(request.user)
        ):
            return True
        return super().has_object_permission(request, view, obj)
