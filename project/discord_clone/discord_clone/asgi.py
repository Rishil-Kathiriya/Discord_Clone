"""
ASGI config for discord_clone project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/asgi/
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'discord_clone.settings')
django.setup()

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator

# Initialize Django ASGI application early
django_asgi_app = get_asgi_application()

# Import websocket routing after Django is initialized
from chat.routing import websocket_urlpatterns

print("=" * 80)
print("LOADING ASGI APPLICATION WITH WEBSOCKETS")
print(f"WebSocket URL patterns loaded: {len(websocket_urlpatterns)} patterns")
for pattern in websocket_urlpatterns:
    print(f"  - {pattern.pattern}")
print("=" * 80)

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AllowedHostsOriginValidator(
        AuthMiddlewareStack(
            URLRouter(
                websocket_urlpatterns
            )
        )
    ),
})