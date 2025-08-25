"""
ASGI config for webrtc_site project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.0/howto/deployment/asgi/
"""

# webrtc_site/asgi.py
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import meet.routing


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webrtc_site.settings')


django_asgi_app = get_asgi_application()


application = ProtocolTypeRouter({
'http': django_asgi_app,
'websocket': AuthMiddlewareStack(
URLRouter(meet.routing.websocket_urlpatterns)
),
})