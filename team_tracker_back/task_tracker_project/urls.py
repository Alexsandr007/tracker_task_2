"""
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from . import views
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from .settings import DEBUG
from django.conf import settings
from django.conf.urls.static import static
from apps.authentication.views import UserSignIn, UserRefreshToken
from rest_framework.permissions import AllowAny


urlpatterns = [
    path('', views.health_check, name="health checker"),
    path('admin/', admin.site.urls),
    path('test/', views.test),
    path('auth/sign-in/', UserSignIn.as_view(), name='sign-in'),
    path('auth/sign-up/', include('apps.authentication.urls'), name='sign-up'),
    path('auth/token/refresh/', UserRefreshToken.as_view(), name='token_refresh'),
    path('entities/', include('apps.entities.urls'), name='entities'),
    path('users/', include('apps.users.urls'), name='users endpoint'),
    path('boards/', include('apps.boards.urls'), name='boards endpoint'),
    path('calendar_events/', include('apps.calendar_events.urls'),
         name='calendar_events'),
    path('teams/', include('apps.teams.urls'), name='teams'), 
    path('organizations/', include('apps.organizations.urls'), name='organizations'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

if DEBUG:
    urlpatterns.extend(
        [
            path("schema/",
                  SpectacularAPIView.as_view(),
                  name="schema"  
            ),
            path(
                "docs/",
                SpectacularSwaggerView.as_view(
                    template_name="swagger-ui.html",
                    url_name="schema",
                ),
                name="swagger-ui",
            ),
        ]
    )
