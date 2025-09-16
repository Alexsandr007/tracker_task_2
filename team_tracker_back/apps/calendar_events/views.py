from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.decorators import api_view
from apps.users.models import Users
from apps.organizations.models import OrganizationUsers
from apps.calendar_events.serializers import EventSerializer, ModelEventSerializer, EventTypesSerializer, EventCreationSerializer
from django.db.models import Prefetch, F
from apps.teams.models import UserTeams, Teams
from apps.calendar_events.models import Events


@extend_schema(
    summary='Event creation',
    description='Takes event properties and creates a new event',
    methods=["POST"],
    request=EventCreationSerializer,
    responses={
        201: OpenApiResponse(description='Organisation was successfully created'),
        403: OpenApiResponse(description='Error: Permission denied'), 
        404: OpenApiResponse(description='Error: Not found'),
        422: OpenApiResponse(description='Error: Unprocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['POST'])  # checked & tested
def create_event(request):
    events_data = JSONParser().parse(request)
    events_serializer = EventCreationSerializer(
    data=events_data, 
    context={'request': request},
    )
    if events_serializer.is_valid():
        events_serializer.save()
        return Response("Event was successfully created", status=status.HTTP_201_CREATED)
    else:
        return Response(events_serializer.errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)


@extend_schema(
    summary='Get events',
    description='Returns list of calendar events. For admin returns all organization events, for all the rest users returns user events.',
    methods=["GET"],
    request=EventSerializer,
    responses={
        200: OpenApiResponse(response=EventSerializer(many=True)), 
        403: OpenApiResponse(description='Error: Permission denied'), 
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['GET'])  # checked & tested
def get_events(request):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)

    user_info = OrganizationUsers.objects.filter(
        user__username=username
    ).select_related(
        'organization'
    ).prefetch_related(
        Prefetch(
            lookup='user_teams_for_organization_users',
            queryset=UserTeams.objects.all()
        )
    ).values(
        creator_id=F('organization__creator__id'),
        org_id=F('organization__id'),
    ).first()

    if user.id == user_info.get('creator_id'):
        events = Events.objects.filter(
            type__organization__id=user_info.get('org_id')
        ).select_related(
            'type__organization__organization_user_for_organizations__user__user_images_for_users'
        ).values(
            event_id=F('id'),
            event_name=F('name'),
            event_description=F('description'),
            event_start_date=F('start_date'),
            event_end_date=F('end_date'),
            event_type_id=F('type__id'),
            event_type_name=F('type__name'),
            event_owner_id=F('owner__user__id'),
            event_owner_first_name=F('owner__user__first_name'),
            event_owner_last_name=F('owner__user__last_name'),
            event_owner_thumbnail_url=F('owner__user__user_images_for_users__thumbnail_url')
        )
    else:
        events = OrganizationUsers.objects.filter(
            user__id=user.id
        ).select_related(
            'event_users_for_organization_users__event'
        ).values(
            event_id=F('event_users_for_organization_users__event__id'),
            event_name=F('event_users_for_organization_users__event__name'),
            event_description=F('event_users_for_organization_users__event__description'),
            event_start_date=F('event_users_for_organization_users__event__start_date'),
            event_end_date=F('event_users_for_organization_users__event__end_date'),
            event_type_id=F('event_users_for_organization_users__event__type__id'),
            event_type_name=F('event_users_for_organization_users__event__type__name'),
            event_owner_id=F('event_users_for_organization_users__event__owner__user__id'),
            event_owner_first_name=F('event_users_for_organization_users__event__owner__user__first_name'),
            event_owner_last_name=F('event_users_for_organization_users__event__owner__user__last_name'),
            event_owner_thumbnail_url=F(
                'event_users_for_organization_users__event__owner__user__user_images_for_users__thumbnail_url')
        )

    events_serializer = EventSerializer(
        events,
        many=True
    )
    return Response(events_serializer.data)


@extend_schema(
    summary='Delete event',
    description='Takes event_id and deletes an event with that id',
    methods=["DELETE"],
    responses={
        200: OpenApiResponse(description='Event was successfully deleted'),
        403: OpenApiResponse(description='Error: Permission denied'), 
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['DELETE'])  # checked & tested
def delete_event(request, event_id):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)

    user_info = OrganizationUsers.objects.filter(
        user__username=username
    ).select_related(
        'organization'
    ).select_related(
        'user_teams_for_organization_users__team'
    ).values(
        creator_id=F('organization__creator__id'),
        is_team_lead=F('user_teams_for_organization_users__is_team_lead'),
    ).first()

    event = Events.objects.get(id=event_id)

    if (user.id == user_info.get('creator_id')) or (
            user_info.get('is_team_lead')) or (
            event.owner.user.id == user.id):
        event.delete()
        return Response("Event was successfully deleted", status=status.HTTP_200_OK)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)


@extend_schema(
    summary='Event update',
    description='Takes event_id and event properties and updates the event',
    request=ModelEventSerializer,
    methods=["PUT"],
    responses={
        200: OpenApiResponse(description='Event was successfully updated'),
        403: OpenApiResponse(description='Error: Permission denied'), 
        404: OpenApiResponse(description='Error: Not found'),
        422: OpenApiResponse(description='Error: Unprocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['PUT'])  # checked & tested
def update_event(request, event_id):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)

    user_info = OrganizationUsers.objects.filter(
        user__username=username
    ).select_related(
        'organization'
    ).select_related(
        'user_teams_for_organization_users__team'
    ).values(
        'id',
        organisation_id=F('organization__creator__id'),
        is_team_lead=F('user_teams_for_organization_users__is_team_lead'),
    ).first()

    event = Events.objects.get(id=event_id)

    if (user.id == user_info.get('organisation_id')) or (
            user_info.get('is_team_lead')) or (
            event.owner.user.id == user.id):
        events_data = JSONParser().parse(request)
        events_data['owner'] = user_info.get('id')
        events_serializer = ModelEventSerializer(event, data=events_data)
        if events_serializer.is_valid():
            events_serializer.save()
            return Response("Event was successfully updated", status=status.HTTP_200_OK)
        else:
            return Response(events_serializer.errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)
    

@extend_schema(
    summary='TEST: Create event type',
    description='Creates a new event type',
    request=EventTypesSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Event type was successfully created'),
        403: OpenApiResponse(description='Error: Permission denied'),
        422: OpenApiResponse(description='Error: Unprocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['POST'])
def create_event_type(request):
    event_type_data = JSONParser().parse(request)
    event_type_data = EventTypesSerializer(data=event_type_data)
    if event_type_data.is_valid():
        event_type_data.save()
        return Response("Event type was successfully created", status=status.HTTP_201_CREATED)