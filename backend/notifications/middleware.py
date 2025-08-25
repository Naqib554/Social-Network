# notifications/middleware.py
from urllib.parse import parse_qs
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from channels.db import database_sync_to_async

class JWTAuthMiddleware:
    def __init__(self, app):
        self.app = app
        self.jwt_auth = JWTAuthentication()

    @database_sync_to_async
    def _get_user(self, token):
        try:
            validated = self.jwt_auth.get_validated_token(token)
            return self.jwt_auth.get_user(validated)
        except Exception:
            return AnonymousUser()

    async def __call__(self, scope, receive, send):
        query = parse_qs(scope.get("query_string", b"").decode())
        token = query.get("token", [None])[0]

        scope["user"] = AnonymousUser()
        if token:
            scope["user"] = await self._get_user(token)

        return await self.app(scope, receive, send)
