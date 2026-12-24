import jwt
from django.conf import settings
from django.utils import timezone
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from api.models import User


def make_token(user: User) -> str:
    now = timezone.now()
    claims = {"sub": str(user.pk), "role": user.role, "iat": now, "exp": now + settings.JWT_LIFETIME}
    return jwt.encode(claims, settings.JWT_SECRET, algorithm="HS256")


class TokenAuthentication(BaseAuthentication):
    def authenticate(self, request):
        parts = get_authorization_header(request).split()
        if len(parts) != 2 or parts[0].lower() != b"bearer":
            return None
        try:
            claims = jwt.decode(parts[1], settings.JWT_SECRET, algorithms=["HS256"], options={"require": ["exp", "sub"]})
            return User.objects.get(pk=int(claims["sub"])), None
        except (jwt.PyJWTError, User.DoesNotExist, ValueError):
            raise AuthenticationFailed("Please log in again.") from None

    def authenticate_header(self, request):
        return "Bearer"
