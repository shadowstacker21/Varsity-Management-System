from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from users.models import User
from users.serializers import RoleChangeSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

class ChangeUserRoleView(ModelViewSet):

    """
   API endpoint for managing Role in the online school
     - Allow authenticated  admin to change role
     - Allows only admin can view every user role
    
   """
    
    queryset =User.objects.all()
    serializer_class =RoleChangeSerializer
    # permission_classes=[]
    http_method_names = ['get','put']

    @action(detail=True,methods=['put'])
    def change_role(self,request,pk=None):
        user = self.get_object()
        new_role = request.data.get('role')
        if new_role not in dict(User.ROLE_CHOICES):
            return Response({'error':'Invalid role'},status=status.HTTP_400_BAD_REQUEST)
        
        old_role = user.role 
        user.role = new_role
        user.save()
        return Response({ 
            "message": f"Role changed: {old_role} → {new_role}",
            "user": RoleChangeSerializer(user).data
            },
            status=status.HTTP_200_OK)