from django.db import models

from apps.users.models import Users


class Organizations(models.Model):
    creator = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='creator_id',
        related_name='organizations_for_users'
    )
    name = models.CharField(max_length=50)
    description = models.TextField(null=True)
    created_datetime = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'organizations'


class OrganizationUsers(models.Model):
    organization = models.ForeignKey(
        Organizations,
        on_delete=models.CASCADE,
        db_column='organization_id',
        related_name='organization_user_for_organizations'
    )
    user = models.ForeignKey(
        Users,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='organization_user_for_users'
    )
    invited_datetime = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'organization_users'
