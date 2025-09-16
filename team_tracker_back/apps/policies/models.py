from django.db import models
from apps.users import models as mu
from apps.teams import models as mt
from apps.wikis import models as mw
from apps.entities import models as me
from apps.organizations import models as mo

class ProjectPolicies(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        db_table = 'project_policies'


class UserProjectPolicies(models.Model):
    user = models.ForeignKey(
        mo.OrganizationUsers,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_project_policies_for_users'
    )
    policy = models.ForeignKey(
        ProjectPolicies,
        on_delete=models.CASCADE,
        db_column='policy_id',
        related_name='user_project_policies_for_policies'
    )
    project = models.ForeignKey(
        me.Projects,
        on_delete=models.CASCADE,
        db_column='project_id',
        related_name='user_project_policies_for_projects'
    )
    value = models.BooleanField()

    class Meta:
        db_table = 'user_project_policies'


class DepartmentPolicies(models.Model):
    name = models.CharField(max_length=50)

    class Meta:
        db_table = 'department_policies'


class UserDepartmentPolicies(models.Model):
    user = models.ForeignKey(
        mo.OrganizationUsers,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_department_policies_for_users'
    )
    policy = models.ForeignKey(
        ProjectPolicies,
        on_delete=models.CASCADE,
        db_column='policy_id',
        related_name='user_department_policies_for_policies'
    )
    department = models.ForeignKey(
        me.Departments,
        on_delete=models.CASCADE,
        db_column='department_id',
        related_name='user_department_policies_for_projects'
    )

    class Meta:
        db_table = 'user_department_policies'


class WikiPolicies(models.Model):
    user = models.ForeignKey(
        mt.UserTeams,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='wiki_policies_for_users'
    )
    wiki_page = models.ForeignKey(
        mw.WikiPages,
        on_delete=models.CASCADE,
        db_column='wiki_page_id',
        related_name='wiki_policies_for_wiki_page'
    )
    on_view = models.BooleanField()
    on_edit = models.BooleanField()

    class Meta:
        db_table = 'wiki_policies'


