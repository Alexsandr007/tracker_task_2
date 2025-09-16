from django.db import models
from django.conf import settings
from django.contrib.auth.models import (AbstractBaseUser, PermissionsMixin, UserManager)
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import make_password
from django.apps import apps
from storages.backends.s3boto3 import S3Boto3Storage


class MyUserManager(UserManager):
    def _create_user(self, username, password, **extra_fields):
        if not username:
            raise ValueError("The given username must be set")
        GlobalUserModel = apps.get_model('users', 'Users')
        username = GlobalUserModel.normalize_username(username)
        user = self.model(username=username, **extra_fields)
        validate_password(password)
        user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, username, password=None, **extra_fields):
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(username, password, **extra_fields)

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(username, password, **extra_fields)


class Users(AbstractBaseUser, PermissionsMixin):
    username_validator = UnicodeUsernameValidator()
    username = models.CharField(
        "username",
        max_length=20,
        unique=True,
        help_text="Required. 20 characters or fewer. Letters, digits and @/./+/-/_ only.",
        validators=[username_validator],
        error_messages={
            "unique": "A user with that username already exists.",
        },
    )
    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)
    email = models.EmailField(max_length=50)
    datetime = models.DateTimeField(auto_now_add=True)

    objects = MyUserManager()

    EMAIL_FIELD = False
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'users'


class Skills(models.Model):
    name = models.CharField(max_length=20)

    class Meta:
        db_table = 'skills'


class UserSkills(models.Model):
    user = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_skills_for_users'
    )
    skill = models.ForeignKey(
        Skills,
        on_delete=models.CASCADE,
        db_column='skill_id',
        related_name='user_skills_for_skills'
    )

    class Meta:
        db_table = 'user_skills'


class EmailTokens(models.Model):
    user = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='email_tokens_for_users'
    )
    token = models.TextField()

    class Meta:
        db_table = 'email_tokens'


class UserImages(models.Model):
    user = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_images_for_users'
    )
    thumbnail_url = models.ImageField(blank=True, null=True, storage=S3Boto3Storage(bucket_name=settings.THUMBNAIL_S3_BUCKET))
    source_url = models.ImageField(blank=True, null=True, storage=S3Boto3Storage(bucket_name=settings.IMAGE_S3_BUCKET))

    class Meta:
        db_table = 'user_images'


class UserNotifications(models.Model):
    user = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_notifications_for_users'
    )
    title = models.CharField(max_length=100)
    description = models.TextField()
    created_datetime = models.DateTimeField(auto_now_add=True)
    is_seen = models.BooleanField(default=False)

    class Meta:
        db_table = 'user_notifications'


class UserNotificationSettingTypes(models.Model):
    name = models.CharField(max_length=10)

    class Meta:
        db_table = 'user_notification_setting_types'


class UserNotificationSetting(models.Model):
    user = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_notifications_settings_for_users'
    )
    type = models.ForeignKey(
        UserNotificationSettingTypes,
        on_delete=models.CASCADE,
        db_column='type_id',
        related_name='user_notifications_settings_for_user_notifications_settings_types'
    )
    on_new_task = models.BooleanField()
    on_task_update = models.BooleanField()
    on_grant_access = models.BooleanField()
    on_calendar_event = models.BooleanField()

    class Meta:
        db_table = 'user_notifications_settings'


class UserDaysNotificationSettings(models.Model):
    user = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_days_notification_settings_for_users'
    )
    weekday_id = models.IntegerField()
    is_active = models.BooleanField()
