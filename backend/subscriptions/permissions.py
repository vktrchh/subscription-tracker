from rest_framework import permissions

class IsOwner(permissions.BasePermission):
    message = "У вас нет прав на доступ к этому объекту."

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user