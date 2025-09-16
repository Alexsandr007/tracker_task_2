from botocore import exceptions
from rest_framework import serializers
from rest_framework_simplejwt.authentication import JWTStatelessUserAuthentication
from rest_framework.serializers import ModelSerializer, Serializer, HyperlinkedModelSerializer, ReadOnlyField
from apps.teams.models import Teams, UserTeams
from apps.users.models import Users, UserImages
from . import models as m
from .models import BoardColumns
import datetime


class BoardsSerializer(ModelSerializer):
    class Meta:
        model = m.Boards
        fields = "__all__"


class BoardColumnsSerializer(ModelSerializer):
    class Meta:
        model = m.BoardColumns
        fields = "__all__"

class BoardColumnCreationSerializer(Serializer):
    name = serializers.CharField()
    ssid = serializers.CharField()
    color = serializers.CharField()
    position = serializers.IntegerField()
    created_datetime = serializers.HiddenField(default=datetime.datetime.now)


    def create(self, validated_data):
        return m.BoardColumns.objects.create(**validated_data,
                                        board=m.Boards.objects.get(id=self.context['request']))

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.ssid = validated_data.get('ssid', instance.ssid)
        instance.color = validated_data.get('color', instance.color)
        instance.position = validated_data.get('position', instance.position)
        instance.save()
        return instance


class TicketsSerializer(ModelSerializer):
    class Meta:
        model = m.Tickets
        fields = "__all__"
        

class CreationTicketsSerializer(ModelSerializer):
    class Meta:
        model = m.Tickets
        fields = ['']

class TicketLabelsSerializer(ModelSerializer):
    class Meta:
        model = m.TicketLabels
        fields = "__all__"


class LabelsSerializer(ModelSerializer):
    class Meta:
        model = m.Labels
        fields = "__all__"


class SubticketsSerializer(ModelSerializer):
    class Meta:
        model = m.Subtickets
        fields = "__all__"


class BoardViewsSerializer(ModelSerializer):
    class Meta:
        model = m.BoardViews
        fields = "__all__"



class GetTicketSerializer(ModelSerializer):
    project_name = serializers.CharField(
        max_length=70, allow_null=False, allow_blank=False
    )
    column_name = serializers.CharField(
        max_length=30, allow_blank=False, allow_null=False
    )
    
    class Meta:
        model = m.Tickets
        fields = [
            'name',
            'project_name',
            'column_name',
            'deadline',
            'priority',
        ]

class UserImageShortInfoSerializer(ModelSerializer):
    
    class Meta:
        model = UserImages
        fields = ['thumbnail_url']


class TeamInfoSerializer(ModelSerializer):
    
    class Meta:
        model = Teams
        fields = ['name', 'color']


class UserShortInfoSerializer(HyperlinkedModelSerializer):
    first_name = ReadOnlyField(source='user.user.first_name')
    last_name = ReadOnlyField(source='user.user.last_name')
    thumbnail_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Users
        fields = [
            'first_name',
            'last_name',
            'thumbnail_url'
        ]
    
    def get_thumbnail_url(self, obj):
        try:
            image = obj.user.user.user_images_for_users.first()
            return image.thumbnail_url.url
        except ValueError:
            return None


class LabelsInfoSerializer(HyperlinkedModelSerializer):
    name = ReadOnlyField(source='label.name')
    color = ReadOnlyField(source='label.color')
    
    class Meta:
        model = m.Labels
        fields = ['name', 'color']


class SubticketsInfoSerializer(ModelSerializer):
    assignee = UserShortInfoSerializer()
    
    class Meta:
        model = m.Subtickets
        fields = [
            'name',
            'deadline',
            'is_complited',
            'assignee'
        ]


class CommentsInfoSerializer(ModelSerializer):
    user = UserShortInfoSerializer()

    class Meta:
        model = m.TicketComments
        fields = ['text', 'user']


class TicketInfoSerializer(ModelSerializer):

    creator = UserShortInfoSerializer()
    assignee = UserShortInfoSerializer()
    team = TeamInfoSerializer()
    labels = LabelsInfoSerializer(source='tickets_labels_for_tickets', read_only=True,many=True)
    subtickets = SubticketsInfoSerializer(source='subtickets_for_tickets', many=True)
    comments = CommentsInfoSerializer(source='ticket_comments_for_ticket', many=True)


    class Meta:
        model = m.Tickets
        fields = [
            'id',
            'is_complited',
            'name',
            'deadline',
            'team',
            'description',
            'assignee',
            'creator',
            'labels',
            'subtickets',
            'comments',
        ]
    
class TicketCommentCreationSerializer(Serializer):
    text = serializers.CharField()

    def create(self, validated_data):
        return m.TicketComments.objects.create(
            **validated_data,
            ticket=m.Tickets.objects.get(id=self.context.get('ticker_id')),
            user=UserTeams.objects.filter(
            user__user__username=self.context['request'].user.username
            ).select_related(
            'user__user'
            ).first(),
            )

    def update(self, instance, validated_data):
        instance.text = validated_data.get('text', instance.text)
        instance.save()
        return instance


class CreateUpdateTicketSerializer(ModelSerializer):

    class Meta:
        model = m.Tickets
        fields = '__all__'
        read_only_fields = ['creator']


class LabelsSerializer(ModelSerializer):
    class Meta:
        model = m.Labels
        fields = "__all__"
        read_only_fields = ['board']
