from django.urls import path
from . import views


urlpatterns = [
    path('departments/<int:department_id>/tickets',
        views.get_tickets, name='department_tickets'),
    path('departments/projects/<int:project_id>/board/columns',
        views.get_columns, name='project_columns'),
    path('departments/projects/<int:project_id>/board/columns/tickets',
        views.get_project_tickets, name='projects_tickets'),
    path('departments/projects/<int:project_id>/board/columns/done_tickets/',
        views.get_project_tickets_done, name='projects_done_tickets'),
    path('departments/projects/<int:project_id>/<int:board_id>/views',
        views.get_user_views, name='user_views'),
    path('departments/search',views.search, name='search'),
    path('tickets/add', views.create_ticket, name='create_ticket'),
    path('tickets/<int:ticket_id>/update/',
         views.update_ticket, name='update_ticket'),
    path('tickets/dashboard/',
         views.get_department_tickets,
         name='department_tickets'),
    path('<int:board_id>/tickets',
         views.get_boards_tickets,
         name='board_tickets'),
    path('<int:board_id>/tickets/<int:ticket_id>',
         views.get_ticket_info, name='get_ticket_info'),
    path('<int:ticket_id>', views.delete_ticket, name='delete_ticket'),
    path('<int:board_id>/columns/add', views.create_board_column, name='create_board_column'),
    path('tickets/<int:ticket_id>/comments/add/', views.create_ticket_comment, name='create_ticket_comment'),
    path('<int:board_id>/labels/', views.create_label, name='create_board_label'),
]
