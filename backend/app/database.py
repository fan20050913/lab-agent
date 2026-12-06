from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped
from sqlalchemy import create_engine, DATETIME
from sqlalchemy.testing.schema import mapped_column
from app.config import settings
from datetime import datetime

engine = create_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(bind=engine, autoflush=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="主键id"
    )
    create_time: Mapped[datetime] = mapped_column(
        DATETIME, comment="创建时间", default=datetime.now
    )
    update_time: Mapped[datetime] = mapped_column(
        DATETIME, comment="更新时间", default=datetime.now, onupdate=datetime.now
    )
