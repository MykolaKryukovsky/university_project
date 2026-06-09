import jwt
import datetime
from django.conf import settings
from django.contrib.auth.models import User
from ninja.security import HttpBearer


SECRET_KEY = settings.SECRET_KEY


class JWTAuth(HttpBearer):
    """
    Клас-декоратор для автентифікації запитів за допомогою JWT-токенів.

    Перехоплює заголовок 'Authorization: Bearer <token>', розшифровує його
    та перевіряє валідність. Якщо токен правильний, додає об'єкт користувача
    до поточного запиту (request.auth).
    """

    def authenticate(self, request, token: str):
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user_id = payload.get("user_id")
            if not user_id:
                return None
            return User.objects.get(id=user_id)
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, User.DoesNotExist):
            return None


def create_access_token(user: User) -> str:
    """
    Генерація нового JWT-токена доступу для користувача.

    Формує корисне навантаження (payload) із зазначенням ID користувача,
    його логіну та часу закінчення дії токена (рівно 24 години з моменту створення).
    """
    payload = {
        "user_id": user.id,
        "username": user.username,
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")
