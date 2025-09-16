from .models import Users, UserDaysNotificationSettings, UserNotificationSetting, UserNotificationSettingTypes
from django.db import transaction


@transaction.atomic()
def create_initial_notification_settings(user: Users, default: bool):
    '''
    Create user's initial notification settings for days 1 to 7 (a representation of a normal week).
    For "off-time" notifications are initialy disabled (get some rest, comrade!).
    '''
    notification_settings_type = UserNotificationSettingTypes.objects.all()
    for type in notification_settings_type:
        notification_settings = UserNotificationSetting(
            user=user, type=type, 
            on_new_task=default, on_task_update=default, 
            on_grant_access=default, on_calendar_event=default
        )
        notification_settings.save()
    for weekday_id in range(1, 8):
        if weekday_id >= 6:
            default = False
        day_notification_settings = UserDaysNotificationSettings(
            user=user, weekday_id=weekday_id, is_active=default
        )
        day_notification_settings.save()