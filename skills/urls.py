from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='skills_home'),
    path('add/', views.add_skill, name='add_skill'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('request/<int:skill_id>/', views.send_request, name='send_request'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('update-request/<int:request_id>/<str:action>/', views.update_request, name='update_request'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('edit-skill/<int:skill_id>/', views.edit_skill, name='edit_skill'),
    path('delete-skill/<int:skill_id>/', views.delete_skill, name='delete_skill'),
]
