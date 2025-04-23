from django.urls import re_path
from . import consumers

# Debug print to confirm routing loading
print("Loading WebSocket URL patterns")

websocket_urlpatterns = [
    # More permissive regex pattern that matches with or without leading slash
    re_path(r'^/?ws/chat/direct/(?P<user_id>\w+)/?$', consumers.DirectMessageConsumer.as_asgi()),
    re_path(r'^/?ws/chat/channel/(?P<channel_id>\w+)/?$', consumers.ChannelMessageConsumer.as_asgi()),
]

print(f"Loaded {len(websocket_urlpatterns)} WebSocket URL patterns") 