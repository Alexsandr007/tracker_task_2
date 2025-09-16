from rest_framework.serializers import ModelSerializer
from . import models as m


class ProjectPoliciesSerializer(ModelSerializer):
    class Meta:
        model = m.ProjectPolicies
        fields = "__all__"


class UserProjectPoliciesSerializer(ModelSerializer):
    class Meta:
        model = m.UserProjectPolicies
        fields = "__all__"


class DepartmentPoliciesSerializer(ModelSerializer):
    class Meta:
        model = m.DepartmentPolicies
        fields = "__all__"


class UserDepartmentPoliciesSerializer(ModelSerializer):
    class Meta:
        model = m.UserDepartmentPolicies
        fields = "__all__"


class PoliciesSerializer(ModelSerializer):
    class Meta:
        model = m.Policies
        fields = "__all__"


class UserPoliciesSerializer(ModelSerializer):
    class Meta:
        model = m.UserPolicies
        fields = "__all__"


class TeamEntityPoliciesSerializer(ModelSerializer):
    class Meta:
        model = m.TeamEntityPolicies
        fields = "__all__"