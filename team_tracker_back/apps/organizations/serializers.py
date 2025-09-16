from rest_framework.serializers import ModelSerializer, Serializer, IntegerField, CharField, EmailField, URLField

from apps.organizations.models import Organizations, OrganizationUsers


class OrganizationSerializer(ModelSerializer):
    class Meta:
        model = Organizations
        fields = '__all__'


class OrganizationUsersSerializer(ModelSerializer):
    class Meta:
        model = OrganizationUsers
        fields = '__all__'

class MentionOrganizationUsersSerializer(Serializer):
    user_id=IntegerField()
    username=CharField(max_length=20)
    first_name = CharField(max_length=20)
    last_name = CharField(max_length=20)
    email = EmailField(max_length=50)
    thumbnail_url=URLField()