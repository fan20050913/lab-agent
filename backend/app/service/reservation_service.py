import asyncio
from time import strftime

from sqlalchemy.orm import Session
from app.common.exceptions import BussinessException
from app.common.response import PageResponse
from app.database import SessionLocal
from app.model.equipment import Equipment
from app.model.lab import Lab
from app.model.reservation import Reservation
from app.model.user import User
from app.schemas.reservation import ReservationCreateRequest, ReservationResponse
from datetime import datetime


def create_reservation(db: Session, current_user: User, data: ReservationCreateRequest):
    if current_user.role == "admin":
        raise BussinessException(message="管理员无需预约，请在审核页面处理")

    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M")
    if data.date < current_date:
        raise BussinessException(message="预约日期不能小于当前的日期")
    if data.end_time < data.start_time:
        raise BussinessException(message="预约的结束时间不能小于开始时间")
    if data.date == current_date and data.start_time < current_time:
        raise BussinessException(message="预约开始时间不能小于当前的时间")

    lab = db.query(Lab).filter(Lab.id == data.lab_id).first()
    if not lab:
        raise BussinessException("实验室不存在")
    if lab.status != 1:
        raise BussinessException("实验室不可用")
    if lab.open_time and data.start_time < lab.open_time:
        raise BussinessException("实验室不能早于开放时间使用")
    if lab.close_time and data.end_time > lab.close_time:
        raise BussinessException("实验室不能晚于关闭时间使用")

    conflict = None
    if data.equipment_id:
        # 预约设备
        equipment = (
            db.query(Equipment).filter(Equipment.id == data.equipment_id).first()
        )
        if not equipment:
            raise BussinessException("设备不存在")
        if equipment.status != 1:
            raise BussinessException("设备正在维修")

        conflict = (
            db.query(Reservation)
            .filter(
                Reservation.equipment_id == data.equipment_id,
                Reservation.date == data.date,
                Reservation.status.in_([0, 1]),
                Reservation.start_time < data.end_time,
                Reservation.end_time > data.start_time,
            )
            .first()
        )
        if conflict:
            raise BussinessException("设备已被预约")
    else:
        # 预约整个实验室：该实验室任意预约（设备/整实验室）都冲突
        conflict = (
            db.query(Reservation)
            .filter(
                Reservation.lab_id == data.lab_id,
                Reservation.date == data.date,
                Reservation.status.in_([0, 1]),
                Reservation.start_time < data.end_time,
                Reservation.end_time > data.start_time,
            )
            .first()
        )
        if conflict:
            raise BussinessException("该实验室此时间段已被预约")

    add_reservation = Reservation(
        user_id=current_user.id,
        lab_id=data.lab_id,
        equipment_id=data.equipment_id,
        date=data.date,
        start_time=data.start_time,
        end_time=data.end_time,
        remark=data.remark,
        status=0,
    )
    db.add(add_reservation)
    db.commit()


# 查询预约的记录分页
def get_reservation_page_list(
    db: Session,
    current_user: User,
    page: int,
    page_size: int,
    status: int | None = None,
):
    query = db.query(Reservation)
    if current_user.role != "admin":
        query = query.filter(Reservation.user_id == current_user.id)
    if status is not None:
        query = query.filter(Reservation.status == status)
    total = query.count()
    items = (
        query.order_by(Reservation.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    result = []
    for item in items:
        res = ReservationResponse.model_validate(item)
        res.user_name = item.user.name if item.user else None
        res.lab_name = item.lab.name if item.lab else None
        res.equipment_name = item.equipment.name if item.equipment else None
        res.type = "设备" if item.equipment_id else "实验室"
        result.append(res)
    return PageResponse(list=result, total=total)


def cancel_reservation(db: Session, current_user: User, reservation_id: int):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise BussinessException("预约不存在")
    if reservation.user_id != current_user.id:
        raise BussinessException("只有预约者才能取消预约")
    if reservation.status != 0:
        raise BussinessException("预约已取消或已使用")
    reservation.status = 3
    db.commit()


def audit_reservation(db: Session, reservation_id: int, status: int):
    if status not in [1, 2]:
        raise BussinessException("审核状态不合法")

    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise BussinessException("预约不存在")
    if reservation.status != 0:
        raise BussinessException("预约已取消或已使用")
    reservation.status = status
    db.commit()


def expire_penging_reservation():
    db = SessionLocal()
    try:
        now = datetime.now()
        today = strftime("%Y-%m-%d")
        time = strftime("%H:%M")
        items = db.query(Reservation).filter(Reservation.status == 0).all()
        changed = False
        for item in items:
            if item.date <= today and item.end_time <= time:
                item.status = 3
                changed = True
        if changed:
            db.commit()
    finally:
        db.close()


async def run_expire_scan():

    try:
        while True:
            await asyncio.to_thread(expire_penging_reservation())
            await asyncio.sleep(60)
    except asyncio.CancelledError:
        return
