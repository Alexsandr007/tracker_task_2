from rest_framework import serializers
from rest_framework.serializers import ModelSerializer, Serializer
from . import models as m


class UsersInputSerializer(Serializer):
    id = serializers.IntegerField(read_only=True)
    first_name = serializers.CharField(required=False, max_length=20, allow_blank=True)
    last_name = serializers.CharField(required=False, max_length=20, allow_blank=True)

    def create(self, validated_data):
        return m.Users.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.save()
        return instance


class UsersSerializer(ModelSerializer):
    class Meta:
        model = m.Users
        exclude = ('password', 'is_superuser', 'datetime', 'last_login')
        depth = 0


class SkillsSerializer(ModelSerializer):
    class Meta:
        model = m.Skills
        fields = "__all__"


class UsersProfileInfoSerializer(ModelSerializer):
    class Meta:
        model = m.Users
        fields = ['first_name', 'last_name']


class UserImagesSerializer(ModelSerializer):
    class Meta:
        model = m.UserImages
        fields = "__all__"


class UserImagesRequestSerializer(ModelSerializer):
    class Meta:
        model = m.UserImages
        fields = ("source_url",)


class UserImagesSerializer(ModelSerializer):
    class Meta:
        model = m.UserImages
        fields = ("source_url", "user_id")


class UserNotificationSettingTypesSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField(read_only=True)


class UserDaysNotificationSettingsSerializer(serializers.Serializer):
    weekday_id = serializers.IntegerField()
    is_active = serializers.BooleanField()

    def update(self, instance, validated_data):
        instance.is_active = validated_data.get('is_active', instance.is_active)
        instance.save()
        return instance


class UserDaysNotificationsSettingsListSerializer(serializers.ListSerializer):
    child = UserDaysNotificationSettingsSerializer()

    def update(self, instance, validated_data):
        updated_days_settings = []
        for new_days_settings in validated_data:
            day = instance.get(weekday_id=new_days_settings['weekday_id'])
            updated_days_settings.append(self.child.update(day, new_days_settings))
        return updated_days_settings


class UserNotificationSettingsSerializer(serializers.ModelSerializer):
    type = UserNotificationSettingTypesSerializer()
    
    class Meta:
        model = m.UserNotificationSetting
        fields = ['type', 'on_new_task', 'on_task_update', 'on_grant_access', 'on_calendar_event']

    def update(self, instance, validated_data):
        instance.on_new_task = validated_data.get('on_new_task', instance.on_new_task)
        instance.on_task_update = validated_data.get('on_task_update', instance.on_task_update)
        instance.on_grant_access = validated_data.get('on_grant_access', instance.on_grant_access)
        instance.on_calendar_event = validated_data.get('on_calendar_event', instance.on_calendar_event)
        instance.save()
        return instance


class UserNotificationSettingsListSerializer(serializers.ListSerializer):
    child = UserNotificationSettingsSerializer()

    def update(self, instance, validated_data):
        updated_days_settings = []
        for new_settings in validated_data:
            settings = instance.get(type_id=dict(new_settings['type'])['id'])
            updated_days_settings.append(self.child.update(settings, new_settings))
        return updated_days_settings


class UserNotificationsSerializer(serializers.ModelSerializer):

    class Meta:
        model = m.UserNotifications
        fields = '__all__'


class UserNotificationsInputSerializer(serializers.ModelSerializer):

    class Meta:
        model = m.UserNotifications
        fields = ['is_seen']