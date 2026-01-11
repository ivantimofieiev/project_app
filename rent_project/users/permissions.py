from rest_framework import permissions

# Предполагаем, что константы ролей в users.models.py: TENANT=1, LANDLORD=2
LANDLORD = 2


class IsLandlord(permissions.BasePermission):
    """Разрешает доступ только Арендодателям."""

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == LANDLORD


class IsLandlordOrReadOnly(permissions.BasePermission):
    """Разрешает чтение всем аутентифицированным, но запись (POST, PUT, DELETE) только Арендодателям."""

    def has_permission(self, request, view):
        # Разрешить GET, HEAD, OPTIONS всем
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated

        # Разрешить запись только Арендодателям
        return request.user.is_authenticated and request.user.role == LANDLORD


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Разрешает редактирование/удаление только владельцу объекта."""

    def has_object_permission(self, request, view, obj):
        # Разрешить GET, HEAD, OPTIONS (чтение)
        if request.method in permissions.SAFE_METHODS:
            return True

        # Разрешить запись/удаление только владельцу
        return obj.owner == request.user