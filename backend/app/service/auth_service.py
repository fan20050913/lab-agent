from logging import fatal

from fastapi import APIRouter, Depends
from app.common.exceptions import BussinessException
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest
from sqlalchemy.orm import Session
from app.database import get_db
from app.model.user import User
from app.schemas.user import UserResponse
from app.utils.password import verify_password, hash_password
from app.utils.jwt import create_access_token
from app.common.response import Response


def login(db: Session, data: LoginRequest):

    user = db.query(User).filter(User.username == data.username).first()
    # 判断user pwd TF
    if not user or not verify_password(data.password, user.password):
        raise BussinessException(message="用户名或密码错误")

    if user.status != 1:
        raise BussinessException(message="用户已被禁用")

    token = create_access_token(user.id)
    return LoginResponse(token=token, user=UserResponse.model_validate(user))


def register(db: Session, data: RegisterRequest):
    user = db.query(User).filter(User.username == data.username).first()
    if user:
        raise BussinessException(message="账号已存在")
    user_model = User(
        username=data.username,
        password=hash_password(data.password),
        name=data.name or data.username,
        role="student",
        status=1,
    )
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
