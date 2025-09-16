from django.urls import path
from apps.organizations import views

urlpatterns = [
    path('add', views.create_organization, name='organization_creation'),
    path('<int:organization_id>/users', views.get_organization_users, name='organization_users'),
    path('users/add/', views.create_organization_user, name='organization_user_creation'),
]