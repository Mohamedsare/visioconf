# meet/routing.py
from django.urls import re_path
from . import consumers


websocket_urlpatterns = [
re_path(r"ws/meet/(?P<meeting_code>[^/]+)/$", consumers.MeetConsumer.as_asgi()),
]