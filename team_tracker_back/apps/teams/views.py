from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from apps.entities.models import Projects
from apps.teams.models import Teams
from apps.teams.serializers import ProjectsUsersTeamsSerializer,  TeamsSerializer
from apps.users.models import Users
from apps.organizations.models import OrganizationUsers
from django.db.models import F


@extend_schema(
    summary='Project\'s team and users',
    description='Takes projects_id and returns list of teams and list of team users',
    methods=["GET"],
    request=ProjectsUsersTeamsSerializer,
    responses={
        200: OpenApiResponse(response=ProjectsUsersTeamsSerializer(many=True)),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Internal server error'),
    },
)
@api_view(['GET']) #checked & tested
def get_project_teams_and_users(request):
    request.auth.get("username")
    project_id = request.GET.get('project_id')
    user_teams_information = Teams.objects.filter(
        project__id=project_id
    ).select_related(
        'project'
    )
    teams_serializer = ProjectsUsersTeamsSerializer(
        user_teams_information, many=True)
    return Response(teams_serializer.data)


@extend_schema(
    summary='Create team',
    description='Takes team properties and creates a new team',
    request=TeamsSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Team was successfully created'),
        403: OpenApiResponse(description='Error: Permission denied'), 
        404: OpenApiResponse(description='Error: Not found'), 
        422: OpenApiResponse(description='Error: Unprocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['POST']) #checked & tested
def create_team(request):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)
    project_id = request.GET.get('project_id')
    if Projects.objects.select_related('entity__organization_id').values(
            'entity__organization_id__creator__id').get(id=project_id).get('entity__organization_id__creator__id') == user.id:
        data = JSONParser().parse(request)
        data['project'] = project_id
        serializer = TeamsSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response("Team was successfully created", status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)

@extend_schema(
    summary='Delete team',
    description='Take team_id and delete a team',
    methods=["DELETE"],
    responses={
        200: OpenApiResponse(description='Team was successfully deleted'),
        403: OpenApiResponse(description='Error: Permission denied'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['DELETE'])  # checked & tested
def delete_team(request, team_id):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)

    user_info = OrganizationUsers.objects.filter(
        user__username=username
    ).select_related(
        'organization'
    ).values(
        creator_id=F('organization__creator__id'),
    ).first()

    team = Teams.objects.get(id=team_id)

    if (user.id == user_info.get('creator_id')):
        team.delete()
        return Response("Team was successfully deleted", status=status.HTTP_200_OK)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)