from django.urls import path
from . import views


urlpatterns = [
    path('user/photo/upload/', views.upload_profile_photo),
    path('user/photo/delete/', views.delete_profile_photo),
    path('user/update/', views.update_user_profile),
    path('user/info/', views.get_user_info),
    path('user/settings/notifications/get', views.get_notifications_settings),
    path('user/settings/notifications/update', views.update_notifications_settings),
    path('user/notifications/create', views.create_notification),
    path('user/notifications/get_all', views.get_notifications),
    path('user/notifications/update/<int:pk>', views.update_notification),
    path('user/notifications/delete/<int:pk>', views.delete_notification),
]
