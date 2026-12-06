from app.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String


class Lab(Base):
    __tablename__ = "lab"
    __table_args__ = {"comment": "实验室信息"}

    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="名称")
    description: Mapped[str] = mapped_column(String(500), comment="简介", nullable=True)
    img: Mapped[str] = mapped_column(String(100), comment="图片", nullable=True)
    location: Mapped[str] = mapped_column(String(100), comment="位置", nullable=True)
    capacity: Mapped[int] = mapped_column(Integer, comment="容量", default=0)
    open_time: Mapped[str] = mapped_column(
        String(20), comment="开放时间", nullable=True
    )
    close_time: Mapped[str] = mapped_column(
        String(20), comment="关闭时间", nullable=True
    )
    status: Mapped[int] = mapped_column(
        Integer, comment="状态, 0:关闭, 1:开放", default=1
    )
