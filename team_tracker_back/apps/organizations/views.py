from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.decorators import api_view
from apps.organizations.models import Organizations
from apps.entities.models import Entities, Departments
from apps.organizations.serializers import OrganizationSerializer, MentionOrganizationUsersSerializer, OrganizationUsersSerializer
from apps.users.models import Users
from apps.entities.serializers import EntitiesSerializer, DepartmensSerializer
from django.db import transaction
from django.db.models import F

@extend_schema(
    summary='Create organization and default department',
    description='Take organization properties and create a new organization, department and department entity',
    request=OrganizationSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Organization was successfully created'),
        403: OpenApiResponse(description='Error: Permission denied'),
        422: OpenApiResponse(description='Error: Unprocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['POST']) #checked & tested
def create_organization(request):
    username = request.auth.get('username')
    user = Users.objects.get(username=username)
    organization_data = JSONParser().parse(request)
    organization_data['creator'] = user.id
    organization_serializer = OrganizationSerializer(data=organization_data)
    if organization_serializer.is_valid():
        with transaction.atomic():
            organization_serializer.save()
            department_entity_data = {
                'organization_id': organization_serializer.data.get('id'),
                'name': 'Department',
            }
            department_entity_serializer = EntitiesSerializer(data=department_entity_data)
            if department_entity_serializer.is_valid():
                department_entity_serializer.save()
                department_data = {
                    'entity': department_entity_serializer.data.get('id')
                }
                department_serializer = DepartmensSerializer(data=department_data)
                if department_serializer.is_valid():
                    department_serializer.save()
                    return Response("Organization was successfully created", status=status.HTTP_201_CREATED)
    else:
        return Response(organization_serializer.errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)


@extend_schema(
    summary='Organization users',
    description='Takes organization_id and returns a list of organization users',
    methods=["GET"],
    responses={
        200: OpenApiResponse(response=MentionOrganizationUsersSerializer(many=True)),
        403: OpenApiResponse(description='Error: Permission denied'),
        404: OpenApiResponse(description='Error: Not found'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['GET']) #checked & tested
def get_organization_users(request, organization_id):
    username=request.auth.get('username')
    organization_users = Organizations.objects.filter(
        id=organization_id
    ).select_related(
        'organization_user_for_organizations__user__user_images_for_users'
    ).values(
        user_id=F('organization_user_for_organizations__user__id'),
        username=F('organization_user_for_organizations__user__username'),
        first_name=F('organization_user_for_organizations__user__first_name'),
        last_name=F('organization_user_for_organizations__user__last_name'),
        email=F('organization_user_for_organizations__user__email'),
        thumbnail_url=F('organization_user_for_organizations__user__user_images_for_users__thumbnail_url')

    )
    organization_users_serializer = MentionOrganizationUsersSerializer(organization_users, many=True)
    return Response(organization_users_serializer.data)


@extend_schema(
    summary='TEST: Create organization user',
    description='Create organization user',
    request=OrganizationUsersSerializer,
    methods=["POST"],
    responses={
        201: OpenApiResponse(description='Organization users was successfully created'),
        403: OpenApiResponse(description='Error: Permission denied'),
        422: OpenApiResponse(description='Error: Unprocessable entity'),
        500: OpenApiResponse(description='Error: Internal server error'),
    },
)
@api_view(['POST'])
def create_organization_user(request):
    org_user_data = JSONParser().parse(request)
    org_user_serializer = OrganizationUsersSerializer(data=org_user_data)
    if org_user_serializer.is_valid():
        with transaction.atomic():
            org_user_serializer.save()
            return Response("Organization users was successfully created", status=status.HTTP_201_CREATED)
        

    