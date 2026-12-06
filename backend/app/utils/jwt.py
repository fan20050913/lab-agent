from datetime import datetime, timedelta
import jwt
from app.config import settings


def create_access_token(user_id: int) -> str:
    # 生成JWT令牌的逻辑
    expire = datetime.now() + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    Payload = {"user_id": user_id, "exp": expire}  # 用户ID  # 过期时间

    return jwt.encode(
        Payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )


def decode_access_token(token: str) -> dict:
    # 解码JWT令牌的逻辑
    return jwt.decode(
        token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
    )
