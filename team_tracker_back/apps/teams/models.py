from django.db import models
from apps.entities.models import Projects
from apps.organizations import models as mr


class Teams(models.Model):
    project = models.ForeignKey(
        Projects,
        on_delete=models.CASCADE,
        db_column='project_id',
        related_name='teams_for_projects'
    )
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=9, null=True)
    ssid = models.CharField(max_length=20)

    class Meta:
        db_table = 'teams'


class UserTeams(models.Model):
    user = models.ForeignKey(
        mr.OrganizationUsers,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='user_teams_for_organization_users'
    )
    team = models.ForeignKey(
        Teams,
        on_delete=models.CASCADE,
        db_column='team_id',
        related_name='user_teams_for_teams'
    )
    is_team_lead = models.BooleanField()

    class Meta:
        db_table = 'user_teams'