from django.urls import re_path
from . import consumers

print("=" * 80)
print("LOADING CHAT WEBSOCKET ROUTING")
print("=" * 80)

websocket_urlpatterns = [
    re_path(r'ws/chat/direct/(?P<user_id>\w+)/$', consumers.DirectMessageConsumer.as_asgi()),
    re_path(r'ws/chat/channel/(?P<channel_id>\w+)/$', consumers.ChannelMessageConsumer.as_asgi()),
]

print(f"Loaded {len(websocket_urlpatterns)} WebSocket URL patterns:")
for pattern in websocket_urlpatterns:
    print(f"  - {pattern.pattern}")
print("=" * 80)