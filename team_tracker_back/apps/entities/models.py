from django.db import models
from apps.users import models as mu
from apps.organizations import models as mo

class Entities(models.Model):
    organization_id = models.ForeignKey(
        mo.Organizations, on_delete=models.PROTECT,
        db_column="organization_id",
        related_name="entities_for_organizations"
    )
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    created_datetime = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'entities'


class Departments(models.Model):
    entity = models.OneToOneField(
        Entities, on_delete=models.CASCADE,
        db_column="entity_id"
    )

    class Meta:
        db_table = 'departments'


class DepartmentsAdmins(models.Model):
    user = models.ForeignKey(
        mu.Users, on_delete=models.CASCADE,
        db_column="user_id",
        related_name='departments_admins_for_users'
    )
    department = models.ForeignKey(
        Departments, on_delete=models.CASCADE,
        db_column="department_id",
        related_name='departments_admins_for_departments'
    )

    class Meta:
        db_table = 'depatments_admins'


class Projects(models.Model):
    entity = models.OneToOneField(
        Entities, on_delete=models.CASCADE,
        db_column="entity_id",
        related_name='projects_for_entities'
    )
    department = models.ForeignKey(
        Departments, on_delete=models.PROTECT,
        null=True,
        db_column="department_id",
        related_name='projects_for_departments'
    )

    class Meta:
        db_table = 'projects'