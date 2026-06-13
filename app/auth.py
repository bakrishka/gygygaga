"""
Модуль аутентификации и авторизации.
Реализует базовую защиту административных эндпоинтов.
"""

import os
import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBasic,
    HTTPBasicCredentials,
    HTTPBearer,
)

# Безопасность
security_basic = HTTPBasic()
security_bearer = HTTPBearer()

# В реальном приложении пароли и ключи должны храниться в .env!
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "secure_password_123")
API_KEY = os.getenv("API_KEY", "secret-api-key-for-mobile-app")


def verify_admin(credentials: HTTPBasicCredentials = Depends(security_basic)):
    """
    Проверка администратора через Basic Auth.
    """
    correct_username = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, ADMIN_PASSWORD)

    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверные имя пользователя или пароль",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


def verify_api_key(auth: HTTPAuthorizationCredentials = Depends(security_bearer)):
    """
    Проверка API-ключа (для мобильных приложений).
    """
    if auth.credentials != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный API-ключ",
        )
    return auth.credentials
