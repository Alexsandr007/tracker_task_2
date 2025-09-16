from rest_framework.permissions import IsAuthenticated as _IsAuthenticated
from drf_spectacular.authentication import OpenApiAuthenticationExtension
from rest_framework_simplejwt.authentication import JWTAuthentication
from task_tracker_project.settings import REST_FRAMEWORK


class IsAuthenticated(_IsAuthenticated):

    """
    Class for check basic user auth, inherited from basic IsAuthenticated DRF
    class.
    Method should return bool type.
    """

    def has_permission(self, request, view) -> bool:
        return request.auth is not None


class CookiesAuthentication(JWTAuthentication):

    """
    Authorization class to handle user authorization by cookies
    """
    
    def authenticate(self, request):
        token = request.COOKIES.get(REST_FRAMEWORK['JWT_AUTH_COOKIE'])
        if token is None:
            return None, None

        validated_token = self.get_validated_token(token)

        return self.get_user(validated_token), validated_token
    

class CookiesAuthenticationExtension(OpenApiAuthenticationExtension):
    target_class = CookiesAuthentication
    name = "Authorization"

    def get_authenticator(self):
        return self.target_class()
    
    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "cookies",
            "name": "Authorization",
            "description": "Cookie-based authentication by 'access' token",
        }
