from rest_framework.serializers import ModelSerializer, CharField, IntegerField, Serializer, HyperlinkedModelSerializer, ReadOnlyField, SlugRelatedField
from . import models as m
from ..entities.models import Entities
from ..users.models import Users, UserImages
from ..users.models import Skills, Users, UserSkills
from ..teams.models import Teams


class TeamsSerializer(ModelSerializer):
    class Meta:
        model = m.Teams
        fields = "__all__"


class UserTeamsSerializer(ModelSerializer):
    class Meta:
        model = m.UserTeams
        fields = "__all__"


class UserImageInfoSerializer(ModelSerializer):
    class Meta:
        model = UserImages
        fields = ['thumbnail_url', 'source_url']


class SkillsNamesSerializer(HyperlinkedModelSerializer):
    name = ReadOnlyField(source='skill.name')

    class Meta:
        model = UserSkills
        fields = ['name']


class UserInfoSerializer(HyperlinkedModelSerializer):
    username = ReadOnlyField(source='user.user.username')
    first_name = ReadOnlyField(source='user.user.first_name')
    last_name = ReadOnlyField(source='user.user.last_name')
    image_info = UserImageInfoSerializer(
        source='user.user.user_images_for_users',
        many=False,
        read_only=True
    )
    user_skills = SkillsNamesSerializer(
        source='user.user.user_skills_for_users',
        many=True,
        read_only=True
    )

    class Meta:
        model = m.UserTeams
        fields = ['is_team_lead', 'username', 'first_name', 'last_name', 'image_info', 'user_skills']


class ProjectsUsersTeamsSerializer(ModelSerializer):
    user_info = UserInfoSerializer(
        source='user_teams_for_teams',
        many=True,
        read_only=True
    )

    class Meta:
        model = m.Teams
        fields = [
            'id',
            'name',
            'color',
            'ssid',
            'user_info'
        ]

