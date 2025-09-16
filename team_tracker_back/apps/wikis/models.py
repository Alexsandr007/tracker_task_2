from django.db import models
from apps.teams import models as mt
from apps.entities import models as me


class Wikies(models.Model):
    entity = models.ForeignKey(
        me.Entities, on_delete=models.CASCADE,
        db_column='entity_id',
    )

    class Meta:
        db_table = 'wikies'


class WikiPageTemplates(models.Model):
    command = models.CharField(max_length=10, null=True)

    class Meta:
        db_table = 'wiki_page_templates'


class WikiPages(models.Model):
    wiki = models.ForeignKey(
        Wikies, on_delete=models.CASCADE,
        db_column='wiki_id',
        related_name='wiki_pages_for_wikis'
    )
    parent = models.IntegerField()
    position = models.IntegerField()
    icon = models.TextField(null=True)
    name = models.CharField(max_length=100)

    class Meta:
        db_table = 'wiki_pages'


class WikiPageElements(models.Model):
    page = models.ForeignKey(
        WikiPages, on_delete=models.CASCADE,
        db_column='page_id',
        related_name='wiki_page_elements_for_pages'
    )
    template = models.ForeignKey(
        WikiPageTemplates, on_delete=models.CASCADE,
        db_column='template_id',
        related_name='wiki_page_elements_for_templates'
    )
    position = models.IntegerField()
    value = models.TextField(null=True)

    class Meta:
        db_table = 'wiki_page_elements'
