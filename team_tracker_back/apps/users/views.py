from PIL import Image
from io import BytesIO
import os, boto3
from django.contrib.auth.decorators import login_required
from django.db import models
from django.dispatch.dispatcher import receiver
from django.core.files.uploadedfile import InMemoryUploadedFile
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.parsers import JSONParser
from rest_framework.pagination import LimitOffsetPagination
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from rest_framework import status
from django.conf import settings
from . import serializers as s
from . import models as m

@extend_schema(
    summary='Update user\'s info',
    description='Takes token and users properties and updates user\'s entity',
    request=s.UsersInputSerializer,
    methods=["PUT"],
    responses={
            200: OpenApiResponse(description='User was successfully updated'),
            400: OpenApiResponse(description='Error: Bad request'),
        },
)
@api_view(['PUT'])
def update_user_profile(request):
    username = request.auth.get('username')
    user = m.Users.objects.get(username=username)
    data = JSONParser().parse(request)
    serializer = s.UsersInputSerializer(user, data=data)
    if serializer.is_valid():
        serializer.save()
        return Response("User\'s profile was successfully updated", status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary='User\'s info',
    description='Takes token and returns user\'s info',
    methods=["GET"],
    request=None,
    responses={200: s.UsersProfileInfoSerializer(many=True)},
)
@api_view(['GET'])
def get_user_info(request):
    username = request.auth.get('username')
    user = m.Users.objects.get(username = username)
    user = s.UsersProfileInfoSerializer(user)
    return Response(user.data)


@extend_schema(
    summary="Create user's notificaton",
    description="Takes user's notification properties and creates user's notification entity",
    request=s.UserNotificationsSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Notification was successfully created'),
        400: OpenApiResponse(description='Error: Bad request'),
    },
)
@api_view(['POST'])
def create_notification(request):
    data = JSONParser().parse(request)
    serializer = s.UserNotificationsSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return Response("Notification was successfully created", status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Get current user's notificaton",
    description="Get all current user's notifications properties",
    request=None,
    methods=["GET"],
    parameters=[
        OpenApiParameter(name='limit', required=True, type=int, default=5),
        OpenApiParameter(name='offset', required=True, type=int, default=0),
    ],
    responses={
        200: s.UserNotificationsSerializer(many=True),
        403: OpenApiResponse(description='Error: You must be authorized')
    },
)
@api_view(['GET'])
def get_notifications(request):
    if not request.auth:
        return Response({'Error': 'You must be authorized'}, status=status.HTTP_403_FORBIDDEN)
    user = m.Users.objects.get(username=request.auth.get('username'))
    notifications = m.UserNotifications.objects.filter(user=user)
    notifications = LimitOffsetPagination().paginate_queryset(notifications, request)
    serialazer = s.UserNotificationsSerializer(notifications, many=True)
    return Response(serialazer.data)


@extend_schema(
    summary="Update current user's notificaton as seen",
    description="Takes current user's notification's id and update notification entity as seen",
    request=None,
    methods=["PUT"],
    responses={
        200: OpenApiResponse(description='Ticket was successfully updated'),
        400: OpenApiResponse(description='Error: Bad request'),
        403: OpenApiResponse('Error: You must be authorized'),
    },
)
@api_view(['PUT'])
def update_notification(request, pk):
    if not request.auth:
        return Response({'Error': 'You must be authorized'}, status=status.HTTP_403_FORBIDDEN)
    try:
        notification = m.UserNotifications.objects.get(pk=pk)
    except m.UserNotifications.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    serializer = s.UserNotificationsInputSerializer(notification, data={'is_seen': True})
    if serializer.is_valid():
        serializer.save()
        return Response("Notification was successfully updated", status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Delete current user's notificaton",
    description="Takes current user's notification's id and delete notification entity",
    request=s.UserNotificationsInputSerializer,
    methods=["DELETE"],
    responses={
        200: OpenApiResponse(description='Ticket was successfully updated'),
        400: OpenApiResponse(description='Error: Bad request'),
        404: OpenApiResponse(description='Error: Not found'),
    },
)
@api_view(['DELETE'])
def delete_notification(request, pk):
    if not request.auth:
        return Response({'Error': 'You must be authorized'}, status=status.HTTP_403_FORBIDDEN)
    try:
        notification = m.UserNotifications.objects.get(pk=pk)
    except m.UserNotifications.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    notification.delete()
    return Response("Notification was successfully deleted", status=status.HTTP_200_OK)


@extend_schema(
    summary='Get authenticated user\'s notifications settings',
    description='Takes token and gets user\'s notification\'s settings',
    methods=["GET"],
    examples=[OpenApiExample(
        status_codes=[200],
        name='MainExample',
        value={
            'weekday': [{'weekday_id': 0, 'is_active': 'bool'}],
            'by_type': [{"type": {'id': 0, 'name': 'str'}, "on_new_task": 'bool',
                "on_task_update": 'bool', "on_grant_access": 'bool',
                "on_calendar_event": 'bool',"receive_email": 'bool'
            }],
        },
    )],
    responses={
        200: OpenApiTypes.OBJECT,
        400: OpenApiResponse(description='Error: Bad request'),
    },
)
@api_view(["GET"])
def get_notifications_settings(request):
    if not request.auth:
        return Response({'Error': 'You must be authorized'}, status=status.HTTP_403_FORBIDDEN)
    
    user = m.Users.objects.get(username=request.auth.get('username'))

    days_notifications_settings = m.UserDaysNotificationSettings.objects.filter(user=user).values('weekday_id', 'is_active')
    notifications_settings = m.UserNotificationSetting.objects.filter(user=user)

    days_notifications_serializer = s.UserDaysNotificationSettingsSerializer(days_notifications_settings, many=True)
    notifications_settings_serializer = s.UserNotificationSettingsSerializer(notifications_settings, many=True)
    
    return Response(
        {'weekday': days_notifications_serializer.data, 'by_type': notifications_settings_serializer.data},
        status=status.HTTP_200_OK
    )


@extend_schema(
    summary='Update authenticated user\'s notifications settings',
    description='Takes token and updates user\'s notification\'s settings',
    methods=["PUT"],
    examples=[OpenApiExample(
        status_codes=[200, 201],
        name='MainExample',
        value={
            'weekday': [{'weekday_id': 0, 'is_active': 'bool'}],
            'by_type': [{'type': {'id': 0, 'name': 'str'}, "on_new_task": 'bool',
                "on_task_update": 'bool', "on_grant_access": 'bool',
                "on_calendar_event": 'bool',"receive_email": 'bool'
            }],
        },
    )],
    request=OpenApiTypes.OBJECT,
    responses={
        200: OpenApiResponse(description='Settings successfully applyed'),
        400: OpenApiResponse(description='Error: Bad request'),
    }
)
@api_view(["PUT"])
def update_notifications_settings(request):
    if not request.auth:
        return Response({'Error': 'You must be authorized'}, status=status.HTTP_403_FORBIDDEN)

    user = m.Users.objects.get(username=request.auth.get('username'))

    data = JSONParser().parse(request)

    days_notifications_settings = m.UserDaysNotificationSettings.objects.filter(user=user)
    notifications_settings = m.UserNotificationSetting.objects.filter(user=user)

    days_notifications_serializer = s.UserDaysNotificationsSettingsListSerializer(
        days_notifications_settings, data=data.pop('weekday')
    )
    if days_notifications_serializer.is_valid():
        days_notifications_serializer.save()

    notifications_serializer = s.UserNotificationSettingsListSerializer(
        notifications_settings, data=data.pop('by_type')
    )
    if notifications_serializer.is_valid():
        notifications_serializer.save()

        return Response('Settings successfully updated', status=status.HTTP_200_OK)

    return Response([days_notifications_serializer.errors, notifications_serializer.errors],
        status=status.HTTP_400_BAD_REQUEST
    )


@extend_schema(
    summary='Upload user\'s photo',
    description='Upload current user\'s photo. Takes image file, makes thumbnail and upload files to s3 bucket.',
    methods=["POST"],
    request=s.UserImagesRequestSerializer,
    responses={
        200: OpenApiResponse(description='Successfully uploaded'),
        400: OpenApiResponse(description='Incorrect file format'),
    },
)
@api_view(['POST'])
@login_required
def upload_profile_photo(request):
    if 'image' not in request.FILES['source_url'].content_type:
        return Response({'Message': 'Incorrect file format'}, status=status.HTTP_400_BAD_REQUEST)

    username = request.auth.get('username')
    user = m.Users.objects.get(username=username)
    user_image = m.UserImages.objects.get(user_id=user.id)

    old_thumbnail_url = user_image.thumbnail_url.name
    old_source_url = user_image.source_url.name

    _, ext = os.path.splitext(request.FILES['source_url'].name)
    request.FILES['source_url'].name = str(hash(request.FILES['source_url'])) + ext
    user_image.source_url = request.FILES['source_url']

    thumbnail_image = Image.open(request.FILES['source_url'].file)
    thumbnail_image.thumbnail((48, 48), Image.ANTIALIAS)
    file_bytes = BytesIO()
    thumbnail_image.save(file_bytes, format='JPEG')
    thumbnail_name = str(hash(file_bytes)) +  '.jpg'
    user_image.thumbnail_url = InMemoryUploadedFile(
        file=file_bytes,
        field_name=None,
        name=thumbnail_name,
        content_type= 'image/jpeg',
        size=1,
        charset=None
    )
    user_image.save()
    if old_thumbnail_url and old_source_url:
        s3_client = boto3.client("s3")
        s3_client.delete_object(Bucket=settings.IMAGE_S3_BUCKET, Key=old_source_url)
        s3_client.delete_object(Bucket=settings.THUMBNAIL_S3_BUCKET, Key=old_thumbnail_url)
    return Response({'Message': 'Successfully uploaded'}, status=status.HTTP_200_OK)


@extend_schema(
    summary='Delete user\'s profile photo',
    description='Delete current user\'s profile photo and thumbnail from db and S3 buckets by token.',
    methods=["DELETE"],
    responses={
        200: OpenApiResponse(description='Successfully deleted'),
        400: OpenApiResponse(description='There is no photo for current profile'),
    },
)
@api_view(['DELETE'])
@login_required
def delete_profile_photo(request):
        username = request.auth.get('username')
        user = m.Users.objects.get(username=username)
        try:
            user_image = m.UserImages.objects.get(user_id=user)
            user_image.source_url.delete(save=True)
            user_image.thumbnail_url.delete(save=True)
            return Response({'Message': 'Successfully deleted'}, status=status.HTTP_200_OK)
        except:
            return Response({'Message': 'There is no photo for current profile'}, status=status.HTTP_404_NOT_FOUND)
