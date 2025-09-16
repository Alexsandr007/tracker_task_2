from rest_framework.response import Response
from rest_framework.decorators import api_view
from . import models as m
from . import serializers as s
from apps.teams import models as mt
from drf_spectacular.utils import extend_schema, OpenApiResponse
from apps.users.models import Users
from rest_framework.parsers import JSONParser
from apps.organizations.models import OrganizationUsers
from rest_framework import status
from django.db import transaction
from django.db.models import F, Prefetch
from apps.boards.serializers import BoardsSerializer, BoardColumnsSerializer


@extend_schema(
    summary='All departments info',
    description='Return all department info',
    methods=["GET"],
    request=None,
    responses={200: s.DepartmensSerializer(many=True)},
)
@api_view(['GET'])
def get_departments(request):
    departments = m.Departments.objects.all()
    departments = s.DepartmensSerializer(departments, many=True)
    return Response(departments.data)


@extend_schema(
    summary='Department info',
    description='Take department_id and return department\'s info',
    methods=["GET"],
    request=None,
    responses={200: s.DepartmensSerializer},
)
@api_view(['GET'])
def get_department(request, department_id):
    department = m.Departments.objects.filter(id=department_id)
    department = s.DepartmensSerializer(department, many=True)
    return Response(department.data)


@extend_schema(
    summary='All projects info',
    description='Return all projects',
    methods=["GET"],
    request=None,
    responses={200: s.ProjectsSerializer(many=True)},
)
@api_view(['GET'])
def get_projects(request):
    projects = m.Projects.objects.all()
    projects = s.ProjectsSerializer(projects, many=True)
    return Response(projects.data)


@extend_schema(
    summary='Project info with related team info',
    description='Take project_id and return project and related team info',
    methods=["GET"],
    request=None,
    responses={200: s.ProjectsInfoSerializer(many=True)},
)
@api_view(['GET'])
def get_project_info(request, project_id):
    project = mt.Teams.objects.select_related('project_id').filter(project_id=project_id)
    project = s.ProjectsInfoSerializer(project, many=True)
    return Response(project.data)

@extend_schema(
    summary='Project\'s info',
    description='Take project_id and return project\'s info',
    methods=["GET"],
    request=None,
    responses={200: s.ProjectsSerializer(many=True)},
)
@api_view(['GET'])
def get_department_project(request, project_id):
    project = m.Projects.objects.filter(id=project_id)
    project = s.ProjectsSerializer(project, many=True)
    return Response(project.data)
    

@extend_schema(
    summary='Project creation',
    description='Take project properties and create new project entity & project',
    methods=["POST"],
    request=s.EntitiesSerializer,
    responses={
        201: OpenApiResponse(description='Organisation was successfully created'),
        400: OpenApiResponse(description='Error: Unprocessable entity'),
        403: OpenApiResponse(description='Error: Permission denied'), 
        404: OpenApiResponse(description='Error: Not found'), 
        422: OpenApiResponse(description='Error: Unpocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['POST'])  # checked & testes
def create_project(request):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)
    org_info = OrganizationUsers.objects.filter(
        user__id=user.id
    ).select_related(
        'organization'
    ).values(
        id=F('organization__id'),
        creator_id=F('organization__creator__id')
    ).first()

    if user.id == org_info.get('creator_id'):
        project_entity_data = JSONParser().parse(request)
        project_entity_data['organization_id'] = org_info.get('id')
        project_entity_serializer = s.EntitiesSerializer(data=project_entity_data)
        if project_entity_serializer.is_valid():
            with transaction.atomic():
                project_entity_serializer.save()
                project_data = {
                    'entity': project_entity_serializer.data.get('id'),
                    'department': project_entity_data.get('department')
                }
                project_serializer = s.ProjectsSerializer(data=project_data)
                if project_serializer.is_valid():
                    project_serializer.save()
                    board_data = {
                        'entity': project_entity_serializer.data.get('id')
                    }
                    board_serializer = BoardsSerializer(data=board_data)
                    if board_serializer.is_valid():
                        board_serializer.save()
                        return Response("Project was successfully created", status=status.HTTP_201_CREATED)
        else:
            return Response(project_entity_serializer.errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)


@extend_schema(
    summary='Delete project',
    description='Takes project_id and deletes a project',
    methods=["DELETE"],
    responses={
        200: OpenApiResponse(description='Project was successfully deleted'),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['DELETE'])  # checked & tested
def delete_project(request, project_id):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)

    user_info = OrganizationUsers.objects.filter(
        user__username=username
    ).select_related(
        'organization'
    ).values(
        creator_id=F('organization__creator__id'),
    ).first()

    project = m.Projects.objects.get(id=project_id)
    project_entity = m.Entities.objects.filter(projects_for_entities__id=project_id).select_related('projects_for_entities').first()
    if (user.id == user_info.get('creator_id')):
        with transaction.atomic():
            project.delete()
            project_entity.delete()
        return Response("Project was successfully deleted", status=status.HTTP_200_OK)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)
    

@extend_schema(
    summary='Department creation',
    description='Take department properties and create new department entity, department, board and 3 board columns',
    methods=["POST"],
    request=s.EntitiesSerializer,
    responses={
        201: OpenApiResponse(description='Organisation was successfully created'),
        422: OpenApiResponse(description='Error: Unprocessable entity'),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'), 
        422: OpenApiResponse(description='Error: Unpocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['POST'])  # checked & testes
def create_department(request):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)
    org_info = OrganizationUsers.objects.filter(
        user__id=user.id
    ).select_related(
        'organization'
    ).values(
        id=F('organization__id'),
        creator_id=F('organization__creator__id')
    ).first()

    if user.id == org_info.get('creator_id'):
        department_entity_data = JSONParser().parse(request)
        department_entity_data['organization_id'] = org_info.get('id')
        department_entity_serializer = s.EntitiesSerializer(data=department_entity_data)
        if department_entity_serializer.is_valid():
            with transaction.atomic():
                department_entity_serializer.save()
                department_data = {
                    'entity': department_entity_serializer.data.get('id')
                }
                department_serializer = s.DepartmensSerializer(data=department_data)
                if department_serializer.is_valid():
                    department_serializer.save()
                    board_data = {
                        'entity': department_entity_serializer.data.get('id')
                    }
                    board_serializer = BoardsSerializer(data=board_data)
                    if board_serializer.is_valid():
                        board_serializer.save()
                        board_column_name_list = ['Новое', 'В работе', 'Завершено']
                        for position, column_name in enumerate(board_column_name_list, start=1):
                            board_column_data = {
                                "board": board_serializer.data.get('id'),
                                'name': column_name,
                                'ssid': '0',
                                'color': '#FFFFFF',
                                'position': position
                            }
                            board_column_serializer = BoardColumnsSerializer(data=board_column_data)
                            if board_column_serializer.is_valid():
                                board_column_serializer.save()
                        return Response("Department was successfully created", status=status.HTTP_201_CREATED)
        else:
            return Response(department_entity_serializer.errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
    else:
        return Response('Error: Permission denied', status=status.HTTP_403_FORBIDDEN)


@extend_schema(
    summary='Department\'s projects',
    description='Takes department_id and returns a list of department projects',
    methods=["GET"],
    request=s.DepartmentProjectsSerializer,
    responses={
        200: OpenApiResponse(response=s.DepartmentProjectsSerializer(many=True)),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'), 
        500: OpenApiResponse(description='Error: Internal sever error'),
    },
)
@api_view(['GET']) #checked & tested
def get_department_projects(request, department_id):
    username = request.auth.get('username')
    projects = m.Departments.objects.filter(
        id=department_id,
        projects_for_departments__entity__organization_id__organization_user_for_organizations__user__username=username
    ).prefetch_related(
        Prefetch(
            lookup='projects_for_departments',
            queryset=m.Projects.objects.select_related(
                'entity__organization_id'
            ))).values(
        project_name=F('projects_for_departments__entity__name'),
        project_id=F('projects_for_departments__id')
    )
    projects_serializer = s.DepartmentProjectsSerializer(
        projects,
        many=True
    )
    return Response(projects_serializer.data)
