from rest_framework import permissions

class IsAdminOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.role == 'admin':
            return True
        return False
    
class IsAdminOrTeacherOnly(permissions.BasePermission):

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.role=='admin':
            return True
        if request.user.role =='teacher':
            return True
        return False
        
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.role=='admin':
            return True
        if request.user.role =='teacher' and obj.teacher==request.user :
            if request.method == 'DELETE':
               return False
            return True
        return False

class StudentOrAdminOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.role == 'admin':
            return True
        if request.user.role == 'student':
            return True
        return False
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.role == 'admin':
            return True
        if request.user.role == 'student' and obj.student==request.user:
            if request.method=='DELETE':
                return False
            return True
        return False 