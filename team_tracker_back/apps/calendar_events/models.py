from django.db import models
from apps.organizations import models as mo


class EventTypes(models.Model):
    organization = models.ForeignKey(
        mo.Organizations, on_delete=models.CASCADE,
        db_column='organization_id',
        related_name='events'
    )
    name = models.CharField(max_length=30)

    class Meta:
        db_table = 'event_types'


class Events(models.Model):
    type = models.ForeignKey(
        EventTypes,
        on_delete=models.PROTECT,
        db_column='type_id',
        related_name='events_for_types'
    )
    owner = models.ForeignKey(
        mo.OrganizationUsers, on_delete=models.CASCADE,
        db_column='owner_id',
        related_name='events_for_organization_users'
    )
    name = models.CharField(max_length=50)
    description = models.TextField(null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    class Meta:
        db_table = 'events'


class EventUsers(models.Model):
    user = models.ForeignKey(
        mo.OrganizationUsers,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='event_users_for_organization_users'
    )
    event = models.ForeignKey(
        Events,
        on_delete=models.CASCADE,
        db_column='event_id',
        related_name='event_users_for_events'
    )

    class Meta:
        db_table = 'event_users'
