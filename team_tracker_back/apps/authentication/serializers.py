from rest_framework.serializers import ModelSerializer
from apps.users import models as m


class UsersRegistrationSerializer(ModelSerializer):
    class Meta:
        model = m.Users
        fields = ('username', 'password')
