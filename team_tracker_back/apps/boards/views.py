from django.db.models import Q, Prefetch
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from task_tracker_project.authentication_logic import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from django.db.models import Max
from . import models as m, serializers as s
from apps.users import models as mu, serializers as su
from apps.calendar_events import models as mc, serializers as sc
from apps.entities import models as me, serializers as se
from rest_framework.pagination import LimitOffsetPagination
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from apps.users.models import Users
from apps.organizations.models import OrganizationUsers
from django.db.models import F
from apps.teams.models import UserTeams


@extend_schema(
    summary='Department\'s tickets',
    description='Takes department_id and returns list of department\'s tickets',
    methods=["GET"],
    request=None,
    responses={200: s.TicketsSerializer(many=True)},
)
@api_view(['GET'])
def get_tickets(request, department_id):
    tickets = m.Tickets.objects.filter(
        team_id__project_id__department_id=department_id)
    tickets = s.TicketsSerializer(tickets, many=True)
    return Response(tickets.data)


@extend_schema(
    summary='Board\'s tickets for project',
    description='Takes project_id and returns list of project\'s board columns',
    methods=["GET"],
    request=None,
    responses={200: s.BoardColumnsSerializer(many=True)},
)
@api_view(['GET'])
def get_columns(request, project_id):
    columns = m.BoardColumns.objects.filter(
        board_id__entity_id=project_id).order_by('position')
    columns = s.BoardColumnsSerializer(columns, many=True)
    return Response(columns.data)


@extend_schema(
    summary='Project\'s tickets',
    description='Takes project_id and returns list of project\'s tickets',
    methods=["GET"],
    request=None,
    responses={200: s.TicketsSerializer(many=True)},
)
@api_view(['GET'])
def get_project_tickets(request, project_id):
    max_column_position = m.BoardColumns.objects.filter(
        board_id__entity_id=project_id).aggregate(Max('position'))['position__max']
    tickets = m.Tickets.objects.filter(team_id__project_id=project_id).exclude(
        board_column_id__position=max_column_position).order_by(
        'board_column_id', 'position'
    )
    tickets = s.TicketsSerializer(tickets, many=True)
    return Response(tickets.data)


@extend_schema(
    summary='Project\'s done tickets',
    description='Takes project_id, limit and offset and returns list of project\'s done tickets with pagination',
    methods=["GET"],
    parameters=[
        OpenApiParameter(
            name='limit',
            description='Limit',
            required=True,
            type=int),
        OpenApiParameter(
            name='offset',
            description='offset',
            required=True,
            type=int),
    ],
    request=None,
    responses={200: s.TicketsSerializer(many=True)},
)
@api_view(['GET'])
def get_project_tickets_done(request, project_id):
    max_column_position = m.BoardColumns.objects.filter(
        board_id__entity_id=project_id).aggregate(Max('position'))['position__max']
    tickets = m.Tickets.objects.filter(
        team_id__project_id=project_id,
        board_column_id__position=max_column_position
    )
    pagination = LimitOffsetPagination()
    tickets = pagination.paginate_queryset(tickets, request)
    tickets = s.TicketsSerializer(tickets, many=True)
    return Response(tickets.data)


@extend_schema(
    summary='User\'s views',
    description='Takes project_id, board_id and returns list of views for board',
    methods=["GET"],
    request=None,
    responses={200: s.BoardViewsSerializer(many=True)},
)
@api_view(['GET'])
def get_user_views(request, project_id, board_id):
    views = m.BoardViews.objects.filter(
        team_id__project_id=project_id, board_id=board_id)
    views = s.BoardViewsSerializer(views, many=True)
    return Response(views.data)


@extend_schema(
    summary='Search',
    description='Takes search srting and returns list of users with tickets and events, tickets, project, events',
    methods=["GET"],
    parameters=[
        OpenApiParameter(
            name='str',
            description='search parametr',
            required=True,
            type=str),
    ],
    request=None,
    responses=None,
)
@api_view(['GET'])
def search(request):
    username = request.auth.get('username')
    search_data = {}
    str = request.GET.get('str')

    users = mu.Users.objects.filter(Q(first_name__icontains=str) | Q(last_name__icontains=str)
                                    ).exclude(username=username)
    for user in users:
        tickets = m.Tickets.objects.filter(ticketassignees__user_id=user.id)
        tickets = s.TicketsSerializer(tickets, many=True)
        events_by_src = mc.Events.objects.filter(eventusers__user_id=user.id)
        events_by_user = mc.Events.objects.filter(eventusers__user_id__username=username)
        events = events_by_src & events_by_user
        events = sc.EventSerializer(events, many=True)
        user = su.UsersSerializer(user).data
        if tickets.data:
            user["tickets"] = tickets.data
        if events.data:
            user["events"] = events.data
        search_data["user"] = user

    tickets = m.Tickets.objects.filter(Q(name__icontains=str) | Q(description__icontains=str))
    if tickets:
        tickets = s.TicketsSerializer(tickets, many=True)
        search_data["tickets"] = tickets.data

    projects = me.Projects.objects.filter(name__icontains=str)
    if projects:
        projects = se.ProjectsSerializer(projects, many=True)
        search_data["projects"] = projects.data

    events = mc.Events.objects.filter(name__icontains=str)
    if events:
        events = sc.EventSerializer(events, many=True)
        search_data["events"] = events.data

    return Response(search_data)


@extend_schema(
    summary='Update ticket',
    description='Takes ticket_id and tickets properties and update ticket entity',
    request=s.CreateUpdateTicketSerializer,
    methods=["PUT"],
    responses={
        200: OpenApiResponse(description='Ticket was successfully updated'),
        400: OpenApiResponse(description='Error: Bad request'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error')
    },
)
@api_view(['PUT'])
def update_ticket(request, ticket_id):
    ticket = m.Tickets.objects.get(id=ticket_id)
    data = JSONParser().parse(request)
    serializer = s.CreateUpdateTicketSerializer(ticket, data=data)
    if serializer.is_valid():
        serializer.save()
        return Response("Ticket was successfully updated", status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary='Get tickets for dashboard',
    description='Take department_id and get tickets',
    request=s.TicketsSerializer,
    methods=['GET'],
    responses={
        200: OpenApiResponse(response=s.TicketsSerializer(many=True)),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['GET'])
def get_department_tickets(request):
    department_id = request.query_params.get('department_id')

    department_projects = me.Departments.objects.get(
        id=department_id
    ).projects_for_departments.select_related(
        'entity',
    ).values(
        'entity_id',
    ).all()

    entities_id = [
        departments_project.get('entity_id') for departments_project
        in department_projects
    ]

    tickets = m.Tickets.objects.select_related(
        'assignee__user__user',
        'board_column__board__entity',
    ).filter(
        assignee__user__user__username=request.auth.get('username'),
        board_column__board__entity_id__in=entities_id,
        is_complited=False,
    ).values(
        'name',
        'deadline',
        'priority',
        column_name=F('board_column__name'),
        project_name=F('board_column__board__entity__name'),
    )

    tickets = s.GetTicketSerializer(tickets, many=True)

    return Response(tickets.data, status=status.HTTP_200_OK)


@extend_schema(
    summary='Get tickets',
    description='Take project_id and get tickets for projects board',
    request=s.TicketsSerializer,
    methods=['GET'],
    responses={
        200: OpenApiResponse(response=s.TicketsSerializer(many=True)),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['GET'])
def get_boards_tickets(request, board_id: int):
    tickets = m.Tickets.objects.select_related(
        'board_column__board'
    ).filter(
        board_column__board__id=board_id,
    )
    tickets = s.TicketsSerializer(tickets, many=True)

    return Response(tickets.data, status=status.HTTP_200_OK)


@extend_schema(
    summary='Board\'s tickets',
    description='Takes board_id and returns list of board\'s tickets for related team users',
    methods=["GET"],
    request=None,
    responses={
        200: OpenApiResponse(response=s.TicketInfoSerializer, description='Successful response'),
        400: OpenApiResponse(description='Error: Bad request'),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error')
    },
)
@api_view(['GET'])
def get_ticket_info(request, ticket_id, board_id):
    username = request.auth.get('username')
    ticket = m.Tickets.objects.select_related(
        'team__project__entity'
    ).prefetch_related(
        'team__user_teams_for_teams__user'
    ).filter(
        id=ticket_id,
        team__project__entity__boards_for_entities=board_id,
        team__user_teams_for_teams__user__user__username=username
    ).first()
    serialized_ticket = s.TicketInfoSerializer(ticket)
    return Response(serialized_ticket.data)


@extend_schema(
summary='Delete ticket',
    description='Take ticket_id and delete ticket',
    methods=["DELETE"],
    responses={
        200: OpenApiResponse(description='Event was successfully deleted'),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error')
    },
)
@api_view(['DELETE'])  # checked & tested
def delete_ticket(request, ticket_id):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)

    user_info = OrganizationUsers.objects.filter(
        user__username=username
    ).select_related(
        'organization'
    ).select_related(
        'user_teams_for_organization_users__tickets_for_creators'
    ).values(
        creator_id=F('organization__creator__id'),
        is_team_lead=F('user_teams_for_organization_users__is_team_lead'),
        team_user_id=F('user_teams_for_organization_users__id'),
    ).first()

    ticket = m.Tickets.objects.get(id=ticket_id)

    if (user.id == user_info.get('creator_id'))\
        or (user_info.get('is_team_lead'))\
        or (ticket.creator.id == user_info.get('team_user_id')):
        ticket.delete()
        return Response("Event was successfully deleted", status=status.HTTP_200_OK)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)
    

@extend_schema(
    summary='Create board column',
    description='Take board_id, board column proporties and creates board column entity',
    request=s.BoardColumnCreationSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Ticket was successfully created'),
        400: OpenApiResponse(description='Error: Bad request'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error')
    },
)
@api_view(['POST'])
def create_board_column(request, board_id):
    board_column_data = JSONParser().parse(request)
    serializer = s.BoardColumnCreationSerializer(data=board_column_data, context={'request': board_id})
    print(serializer.context)
    if serializer.is_valid():
        serializer.save()
        return Response("Board column was successfully created", status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




@extend_schema(
    summary='Create ticket comment',
    description='Take tickets_id and comment properties and create ticket comment entity',
    request=s.TicketCommentCreationSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Comment was successfully created'),
        400: OpenApiResponse(description='Error: Bad request'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error')
    },
)
@api_view(['POST'])
def create_ticket_comment(request, ticket_id):
    data = JSONParser().parse(request)
    serializer = s.TicketCommentCreationSerializer(data=data, context={'request': request, 'ticker_id': ticket_id})
    if serializer.is_valid(): 
        serializer.save()
        return Response("Comment was successfully created", status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@extend_schema(
    summary='Create ticket',
    description='Takes tickets properties and creates ticket entity',
    request=s.CreateUpdateTicketSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Ticket was successfully created'),
        400: OpenApiResponse(description='Error: Bad request'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error')
    },
)
@api_view(['POST'])
def create_ticket(request):
    data = JSONParser().parse(request)
    user = UserTeams.objects.select_related(
        'user__user'
    ).filter(
        user__user__username=request.user.username
    ).first()
    serializer = s.CreateUpdateTicketSerializer(data=data)

    if serializer.is_valid():
        serializer.validated_data['creator'] = user
        serializer.save()
        return Response(
            'Ticket was successfully created',
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors, status=status.HTTP_400_BAD_REQUEST
    )


@extend_schema(
    summary='Create label',
    description='Take board id and label data and create label ',
    methods=["POST"],
    request=s.LabelsSerializer,
    responses={
        201: OpenApiResponse(description='Labels was successfully created'),
        400: OpenApiResponse(description='Error: Bad request'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error')
    },
)
@api_view(['POST'])
def create_label(request, board_id):
    label_data = JSONParser().parse(request)
    serializer = s.LabelsSerializer(data=label_data)
    board = m.Boards.objects.get(id=board_id)
    if serializer.is_valid():
        serializer.validated_data["board"] = board
        serializer.save()
        return Response("Label was successfully created", status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

