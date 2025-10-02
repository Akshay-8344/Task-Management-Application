from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and getattr(request.user, 'role', None) == "SuperAdmin"



class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and getattr(request.user, 'role', None) == "Admin"



class IsUser(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and getattr(request.user, 'role', None) == "User"




class IsAdminOrSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return getattr(request.user, 'role', None) in ["Admin", "SuperAdmin"]



class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        # Safe methods allowed for everyone
        if request.method in SAFE_METHODS:
            return True


        if not request.user.is_authenticated:
            return False


        if hasattr(obj, 'assigned_to') and obj.assigned_to == request.user:
            return True


        if getattr(request.user, 'role', None) in ["Admin", "SuperAdmin"]:
            return True

        return False
