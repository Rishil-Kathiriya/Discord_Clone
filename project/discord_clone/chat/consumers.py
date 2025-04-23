import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import DirectMessage, Message
from server_channels.models import Channel


class DirectMessageConsumer(AsyncWebsocketConsumer):
    """Consumer for direct messages between users"""
    
    async def connect(self):
        """Connect to WebSocket"""
        print(f"WebSocket connect attempt: {self.scope}")
        self.user = self.scope['user']
        self.other_user_id = self.scope['url_route']['kwargs']['user_id']
        
        # Check if user is authenticated
        if not self.user.is_authenticated:
            print(f"WebSocket rejected: User not authenticated")
            await self.close()
            return
        
        # Create a unique room name for these two users (sorted by id to ensure consistency)
        user_ids = sorted([str(self.user.id), str(self.other_user_id)])
        self.room_name = f"dm_{user_ids[0]}_{user_ids[1]}"
        self.room_group_name = f"chat_{self.room_name}"
        
        print(f"WebSocket joining group: {self.room_group_name}")
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        print(f"WebSocket connection accepted")
        await self.accept()
        
        # Send a connection confirmation message
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connected to chat successfully'
        }))
        print(f"WebSocket connection confirmation sent")
    
    async def disconnect(self, close_code):
        """Disconnect from WebSocket"""
        print(f"WebSocket disconnect: {close_code}")
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Receive message from WebSocket"""
        print(f"WebSocket received message: {text_data}")
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        
        # Store message in database
        other_user = await self.get_user(self.other_user_id)
        if not other_user:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Recipient user not found'
            }))
            return
        
        # Save the message to the database
        dm = await self.save_direct_message(self.user, other_user, message)
        
        # Prepare the message data
        message_data = {
            'type': 'chat_message',
            'message': message,
            'sender_id': str(self.user.id),  # Convert to string for JSON serialization
            'sender_username': self.user.username,
            'timestamp': dm.created_at.isoformat(),
            'message_id': str(dm.id)  # Convert to string for JSON serialization
        }
        
        print(f"WebSocket sending to group: {self.room_group_name}")
        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            message_data
        )
    
    async def chat_message(self, event):
        """Send message to WebSocket"""
        print(f"WebSocket chat_message handler: {event}")
        
        # Create a copy of the event dict without the 'type' field
        message_data = {k: v for k, v in event.items() if k != 'type'}
        
        # Send message to WebSocket (excluding the 'type' field)
        await self.send(text_data=json.dumps(message_data))
        
        print(f"WebSocket message sent to client: {message_data}")
    
    @database_sync_to_async
    def get_user(self, user_id):
        """Get user by ID"""
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None
    
    @database_sync_to_async
    def save_direct_message(self, sender, recipient, content):
        """Save direct message to database"""
        return DirectMessage.objects.create(
            sender=sender,
            recipient=recipient,
            content=content
        )


class ChannelMessageConsumer(AsyncWebsocketConsumer):
    """Consumer for messages in a channel"""
    
    async def connect(self):
        """Connect to WebSocket"""
        self.user = self.scope['user']
        self.channel_id = self.scope['url_route']['kwargs']['channel_id']
        
        # Check if user is authenticated
        if not self.user.is_authenticated:
            await self.close()
            return
            
        # Check if user is a member of the channel
        if not await self.user_in_channel(self.user.id, self.channel_id):
            await self.close()
            return
        
        self.room_name = f"channel_{self.channel_id}"
        self.room_group_name = f"chat_{self.room_name}"
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        # Send a connection confirmation message
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connected to channel chat successfully'
        }))
    
    async def disconnect(self, close_code):
        """Disconnect from WebSocket"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Receive message from WebSocket"""
        print(f"WebSocket channel received message: {text_data}")
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        
        # Get channel object
        channel = await self.get_channel(self.channel_id)
        if not channel:
            print(f"Channel not found: {self.channel_id}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Channel not found'
            }))
            return
            
        # Save the message to the database
        msg = await self.save_channel_message(self.user, channel, message)
        print(f"Saved channel message: {msg.id}")
        
        # Prepare the message data
        message_data = {
            'type': 'chat_message',
            'message': message,
            'sender_id': str(self.user.id),  # Convert to string for JSON serialization
            'sender_username': self.user.username,
            'timestamp': msg.created_at.isoformat(),
            'message_id': str(msg.id)  # Convert to string for JSON serialization
        }
        
        print(f"WebSocket sending to channel group: {self.room_group_name}, data: {message_data}")
        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            message_data
        )
    
    async def chat_message(self, event):
        """Send message to WebSocket"""
        print(f"WebSocket chat_message handler: {event}")
        
        # Create a copy of the event dict without the 'type' field
        message_data = {k: v for k, v in event.items() if k != 'type'}
        
        # Send message to WebSocket (excluding the 'type' field)
        await self.send(text_data=json.dumps(message_data))
        
        print(f"WebSocket message sent to client: {message_data}")
    
    @database_sync_to_async
    def get_channel(self, channel_id):
        """Get channel by ID"""
        try:
            return Channel.objects.get(id=channel_id)
        except Channel.DoesNotExist:
            return None
    
    @database_sync_to_async
    def user_in_channel(self, user_id, channel_id):
        """Check if user is a member of the channel's server"""
        try:
            channel = Channel.objects.get(id=channel_id)
            return channel.server.members.filter(id=user_id).exists()
        except Channel.DoesNotExist:
            return False
    
    @database_sync_to_async
    def save_channel_message(self, user, channel, content):
        """Save channel message to database"""
        return Message.objects.create(
            user=user,
            channel=channel,
            content=content
        ) 