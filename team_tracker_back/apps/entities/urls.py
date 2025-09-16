from django.urls import path
from . import views


urlpatterns = [
    path('departments/all/', views.get_departments, name="departments"),
    path('departments/<int:department_id>/', views.get_department, name="department"),
    path('departments/<int:department_id>/projects/', views.get_department_projects, name="department projects"),
    path('departments/projects/<int:project_id>/', views.get_department_project, name="department project"),
    path('projects/', views.get_projects, name="projects"),
    path('projects/<int:project_id>', views.get_project_info, name="project"),
    path('projects/', views.create_project, name='create project'),
    path('projects/<int:project_id>', views.delete_project, name='delete project'),
    path('departments/', views.create_department, name='create department')
]
