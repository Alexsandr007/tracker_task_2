from rest_framework import serializers
from . import models as m
from apps.organizations.models import OrganizationUsers


class EventSerializer(serializers.Serializer):
    event_id = serializers.IntegerField()
    event_name = serializers.CharField(max_length=50)
    event_description = serializers.CharField()
    event_start_date = serializers.DateTimeField()
    event_end_date = serializers.DateTimeField()
    event_type_id = serializers.IntegerField()
    event_type_name = serializers.CharField(max_length=30)
    event_owner_id = serializers.IntegerField()
    event_owner_first_name = serializers.CharField(max_length=50)
    event_owner_last_name = serializers.CharField(max_length=50)
    event_owner_thumbnail_url = serializers.URLField()


class ModelEventSerializer(serializers.ModelSerializer):
    class Meta: 
        model = m.Events
        fields = "__all__"

class EventCreationSerializer(serializers.Serializer):
    type = serializers.IntegerField()
    name = serializers.CharField(max_length=50)
    description = serializers.CharField()
    start_date = serializers.DateTimeField()
    end_date = serializers.DateTimeField()

    def create(self, validated_data):
        return m.Events.objects.create(
            **validated_data,
            owner=OrganizationUsers.objects.filter(
            user__username=self.context['request'].user.username
            ).select_related(
            'user'
            ).first(),
            type=m.EventTypes.objects.get(id=validated_data.pop('type'))
            )

    def update(self, instance, validated_data):
        instance.type = m.EventTypes.objects.get(id=validated_data.pop('type'))
        instance.name = validated_data.get('name', instance.name)
        instance.description = validated_data.get('description', instance.description)
        instance.start_date = validated_data.get('start_date', instance.start_date)
        instance.end_date = validated_data.get('end_date', instance.end_date)
        instance.save()                           
        return instance

class EventUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = m.EventUsers
        fields = "__all__"

class EventTypesSerializer(serializers.ModelSerializer):
    class Meta:
        model = m.EventTypes
        fields = "__all__"