# Description: Chat Consumer, connected to on Chat Page
# Source: Adapted from Django Channels documentation tutorial
#   (channels.readthedocs.io/en/stable/tutorial/part_1.html)
# Notes: Used the Websockets communication from this tutorial and added queries to create chats.

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message, CustomUser, Chat
from asgiref.sync import sync_to_async

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["chat_id"]
        self.room_group_name = f"chat_{self.room_name}"

        # Join room group
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)

        # Store message
        message = text_data_json["message"]
        user_id = text_data_json["user_id"]
        user = await sync_to_async(CustomUser.objects.get)(id=user_id)
        chat = await sync_to_async(Chat.objects.get)(id=self.scope["url_route"]["kwargs"]["chat_id"])
        await sync_to_async(Message.objects.create)(author=user, content=message, chat=chat)
        user_first_name = user.first_name
        
        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name, {"type": "chat.message", "message": message, "user_first_name":user_first_name}
        )
        print("point1")

    # Receive message from room group
    async def chat_message(self, event):
        print("point2")
        message = event["message"]
        user_first_name = event["user_first_name"]

        # Send message to WebSocket
        await self.send(text_data=json.dumps({"message": message, "user_first_name":user_first_name}))