from django.urls import path
from . import views


urlpatterns = [
    path('add', views.create_event, name="create_event"),
    path('', views.get_events, name='get_events'),
    path('<int:event_id>/remove', views.delete_event, name='delete_event'),
    path('<int:event_id>/update', views.update_event, name='update_event'),
    path('<event_type/add/', views.create_event_type, name='create_event_type'),
    ]