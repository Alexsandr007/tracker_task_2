from rest_framework.serializers import ModelSerializer, Serializer, CharField, IntegerField
from . import models as m
from apps.teams import models as mt


class EntitiesSerializer(ModelSerializer):
    class Meta:
        model = m.Entities
        fields = "__all__"


class DepartmensSerializer(ModelSerializer):
    class Meta:
        model = m.Departments
        fields = "__all__"


class DepartmensAdminsSerializer(ModelSerializer):
    class Meta:
        model = m.DepartmentsAdmins
        fields = "__all__"


class ProjectsSerializer(ModelSerializer):
    class Meta:
        model = m.Projects
        fields = "__all__"


class ProjectsInfoSerializer(ModelSerializer):
    class Meta:
        model = mt.Teams
        fields = "__all__"
        depth = 1


class DepartmentProjectsSerializer(Serializer):
    project_name = CharField(max_length=100)
    project_id = IntegerField()
