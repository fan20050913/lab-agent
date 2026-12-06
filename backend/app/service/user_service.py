from app.common.exceptions import BussinessException
from app.common.response import PageResponse
from app.model.user import User
from app.schemas.user import (
    UserCreateRequest,
    UserResponse,
    UserUpdateRequest,
    PasswordUpdateRequest,
)
from sqlalchemy.orm import Session
from app.utils.password import verify_password, hash_password
from operator import or_


def get_user(db: Session, user_id: int) -> User:
    return db.query(User).filter(User.id == user_id).first()


def get_user_info(user: User) -> UserResponse:
    return UserResponse.model_validate(user)


def update_user_info(db: Session, user: User, data: UserUpdateRequest):
    user.name = data.name
    user.email = data.email
    user.phone = data.phone
    user.avatar = data.avatar
    user_dict = data.model_dump(exclude_none=True, exclude={"role", "status"})
    for filed, value in user_dict.items():
        setattr(user, filed, value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def update_password(db: Session, user: User, data: PasswordUpdateRequest):
    if not verify_password(data.old_password, user.password):
        raise BussinessException("旧密码错误")
    if data.old_password == data.new_password:
        raise BussinessException("新密码不能与旧密码相同")
    user.password = hash_password(data.new_password)
    db.commit()


def get_user_list(db: Session, page: int, page_size: int, username: str | None):
    query = db.query(User)
    if username:

        query = query.filter(
            or_(User.username.like(f"%{username}%"), User.name.like(f"%{username}%"))
        )
    total = query.count()
    item = (
        query.order_by(User.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PageResponse(
        list=[UserResponse.model_validate(user) for user in item], total=total
    )


def create_user(db: Session, data: UserCreateRequest):
    exist = db.query(User).filter(User.username == data.username).first()
    if exist:
        raise BussinessException("用户名已存在")
    user = User(
        username=data.username,
        password=hash_password(data.password),
        name=data.name,
        role=data.role,
        email=data.email,
        phone=data.phone,
        avatar=data.avatar,
        status=data.status,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def update_user(db: Session, user_id: int, data: UserUpdateRequest):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise BussinessException("用户不存在")
    payload = data.model_dump(exclude_none=True)
    for filed, value in payload.items():
        setattr(user, filed, value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def delete_user(db: Session, user_id: int, current_user: User):
    if current_user.id == user_id:
        raise BussinessException("不能删除自己")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise BussinessException("用户不存在")
    db.delete(user)
    db.commit()
    return True
