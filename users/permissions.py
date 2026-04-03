from rest_framework.permissions import BasePermission


# i made these permission classes to reuse in dashboard views
# instead of writing if/else in every single view

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'


class IsAnalystOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['analyst', 'admin']
