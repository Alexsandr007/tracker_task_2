from django.db import models
import apps.entities.models as e
import apps.teams.models as t
import apps.users.models as u


class Boards(models.Model):
    entity = models.ForeignKey(
        e.Entities, on_delete=models.CASCADE,
        db_column='entity_id',
        related_name = 'boards_for_entities'
    )
    created_datetime = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'boards'


class BoardColumns(models.Model):
    board = models.ForeignKey(
        Boards, on_delete=models.CASCADE,
        db_column='board_id',
        related_name='board_columns_for_boards')

    name = models.CharField(max_length=50)
    ssid = models.CharField(max_length=20)
    color = models.CharField(max_length=9)
    position = models.PositiveSmallIntegerField()
    created_datetime = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'board_columns'


class Tickets(models.Model):
    creator = models.ForeignKey(
        t.UserTeams, 
        on_delete=models.CASCADE,
        db_column='creator_id',
        related_name='tickets_for_creators'
    )
    assignee = models.ForeignKey(
        t.UserTeams, 
        on_delete=models.CASCADE,
        db_column='assignee_id',
        related_name='tickets_for_user_teams',
        null=True,
    )
    team = models.ForeignKey(
        t.Teams, 
        on_delete=models.CASCADE,
        db_column='team_id',
        related_name='tickets_for_teams',
        null=True,
    )
    board_column = models.ForeignKey(
        BoardColumns, 
        on_delete=models.CASCADE,
        db_column='board_column_id',
        related_name='tickets_for_board_columns'
    )
    position = models.IntegerField()
    name = models.TextField(null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True)
    deadline = models.DateTimeField(null=True)
    priority = models.PositiveSmallIntegerField(null=True)
    description = models.TextField(null=True)
    is_complited = models.BooleanField(default=False)

    class Meta:
        db_table = 'tickets'


class TicketComments(models.Model):
    ticket = models.ForeignKey(
        Tickets, on_delete=models.CASCADE,
        db_column='ticket_id',
        related_name='ticket_comments_for_ticket'
    )
    user = models.ForeignKey(
        t.UserTeams, on_delete=models.CASCADE,
        db_column='user_id',
        related_name='ticket_comments_for_user_teams'
    )
    text = models.TextField()
    created_datetime = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ticket_comments'


class Labels(models.Model):
    board = models.ForeignKey(
        Boards, on_delete=models.CASCADE,
        db_column='board_id',
        related_name='labels_for_boards'
    )
    name = models.CharField(max_length=30)
    ssid = models.CharField(max_length=20)
    color = models.CharField(max_length=9, null=True)

    class Meta:
        db_table = 'labels'


class TicketLabels(models.Model):
    ticket = models.ForeignKey(
        Tickets, on_delete=models.CASCADE,
        db_column='ticket_id',
        related_name='tickets_labels_for_tickets'
    )
    label = models.ForeignKey(
        Labels, on_delete=models.CASCADE,
        db_column='label_id',
        related_name='tickets_labels_for_labels'
    )

    class Meta:
        db_table = 'ticket_labels'


class Subtickets(models.Model):
    creator = models.ForeignKey(
        t.UserTeams, on_delete=models.CASCADE,
        db_column='creator_id',
        related_name='subtickets_for_creators'
    )
    assignee = models.ForeignKey(
        t.UserTeams, on_delete=models.CASCADE,
        db_column='assingee_id',
        related_name='subtickets_for_user_teams'
    )
    ticket = models.ForeignKey(
        Tickets, on_delete=models.CASCADE,
        db_column='ticket_id',
        related_name='subtickets_for_tickets'
    )
    name = models.TextField()
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True)
    deadline = models.DateTimeField(null=True)
    description = models.TextField(null=True)
    is_complited = models.BooleanField(default=False)
    position = models.IntegerField()

    class Meta:
        db_table = 'subtickets'


class BoardViews(models.Model):
    user = models.ForeignKey(
        t.UserTeams,
        on_delete=models.CASCADE,
        db_column='user_id',
        null=True,
        related_name='board_views_for_user_teams'
    )
    team = models.ForeignKey(
        t.Teams,
        on_delete=models.CASCADE,
        db_column='team_id',
        null=True,
        related_name='board_views_for_teams'
    )
    board = models.ForeignKey(
        Boards,
        on_delete=models.CASCADE,
        db_column='board_id',
        related_name='board_views_for_boards'
    )
    name = models.CharField(max_length=20)
    value = models.TextField()

    class Meta:
        db_table = 'board_views'


