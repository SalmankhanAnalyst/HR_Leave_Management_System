from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.role_redirect, name='role_redirect'), # <-- New redirect path
    path('apply/', views.apply_leave, name='apply-leave'),
    path('my-leaves/', views.my_leaves, name='my-leaves'),

    # Admin
    path('manage-leaves/', views.manage_leaves, name='manage-leaves'),
    path('update/<uuid:leave_id>/<str:action>/', views.update_leave_status, name='update-leave-status'),
path('report/', views.leave_report, name='leave-report'), # <-- New Reports path

]
