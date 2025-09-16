from rest_framework.decorators import api_view
from rest_framework.parsers import JSONParser
from apps.users import models as m
from . import serializers as s
from drf_spectacular.utils import extend_schema
from django.http import HttpResponse
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.users.utils import create_initial_notification_settings


@extend_schema(
    description='Takes username and password, creates user and returns access and refresh tokens',
    request=s.UsersRegistrationSerializer,
    methods=["POST"],
    responses={200: {
        'type': 'object',
        'properties': {
            'access': {'access': 'string'},
            'refresh': {'refresh': 'string'}
        }
    }},
)
@api_view(['POST'])
def sign_up(request):
    data = JSONParser().parse(request)
    username = data['username']
    password = data['password']
    user = m.Users.objects.create_user(username=username, password=password)
    create_initial_notification_settings(user=user, default=True)

    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    refresh_token = str(refresh)

    http_response = HttpResponse()
    http_response.set_cookie('access', access_token, httponly=True)
    http_response.set_cookie('refresh', refresh_token, httponly=True)

    return http_response


class UserSignIn(TokenObtainPairView):

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            http_response = HttpResponse(status=200)
            http_response.set_cookie('access', response.data['access'], httponly=True)
            http_response.set_cookie('refresh', response.data['refresh'], httponly=True)
            return http_response
        return response


class UserRefreshToken(TokenRefreshView):

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            http_response = HttpResponse(status=200)
            http_response.set_cookie('access', response.data['access'], httponly=True)
            return http_response
        return response
