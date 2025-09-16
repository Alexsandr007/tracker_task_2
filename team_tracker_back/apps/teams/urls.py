from django.urls import path
from . import views

urlpatterns = [
    path('get', views.get_project_teams_and_users, name='project_teams_and_users'),
    path('create', views.create_team, name='create_team'),
    path('<int:team_id>/remove', views.delete_team, name='delete_team')
    ]