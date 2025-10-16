from django.urls import path, include
from users.views import ChangeUserRoleView
from rest_framework_nested import routers
# from student.views import AttendanceViewSet,ParentViewSet,StudentViewSet,TeacherViewSet


# router = routers.DefaultRouter()
# router.register('user',ChangeUserRoleView,basename='user')
# router.register('students',StudentViewSet,basename='student')
# router.register('teachers',TeacherViewSet,basename='teacher')
# router.register('attendance',AttendanceViewSet,basename='attendance')

# student_router=routers.NestedDefaultRouter(router,'students',lookup='student')
# student_router.register('parents',ParentViewSet,basename='parent')


urlpatterns = [
    # path('', include(router.urls)),
    # path('', include(student_router.urls)),
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.jwt')),
   
]
