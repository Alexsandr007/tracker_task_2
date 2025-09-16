import json
from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer


class BoardConsumer(WebsocketConsumer):
    def connect(self):
        self.board_hash = self.scope['url_route']['kwargs']['board_hash']
        self.room_group_name = 'board_' + self.board_hash

        async_to_sync(self.channel_layer.group_add)(
            self.room_group_name,
            self.channel_name
        )

        self.accept()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(
            self.room_group_name,
            self.channel_name
        )

    def receive(self, text_data=None):
        json_text = json.loads(text_data)
        message = json_text["message"]

        async_to_sync(self.channel_layer.group_send)(
            self.room_group_name,
            {
                'type': 'task_edited',
                'message': message
            }
        )

    def task_edited(self, event):
        message = event['message']

        self.send(text_data=json.dumps({
            "message": message
        }))
