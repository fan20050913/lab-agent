from app.common.exceptions import BussinessException
from app.common.response import PageResponse
from app.model.lab import Lab
from app.schemas.lab import LabCreateRequest, LabResponse, LabUpdateRequest
from sqlalchemy.orm import Session
from operator import or_


def update_user_info(db: Session, lab: Lab, data: LabUpdateRequest):
    Lab.name = data.name
    lab.email = data.email
    lab.phone = data.phone
    lab.avatar = data.avatar
    user_dict = data.model_dump(exclude_none=True, exclude={"role", "status"})
    for filed, value in user_dict.items():
        setattr(lab, filed, value)
    db.commit()
    db.refresh(lab)
    return LabResponse.model_validate(lab)


def get_lab_list(
    db: Session, page: int, page_size: int, labname: str | None, status: int | None
):
    query = db.query(Lab)
    if labname:
        query = query.filter(
            or_(Lab.location.like(f"%{labname}%"), Lab.name.like(f"%{labname}%"))
        )
    if status:
        query = query.filter(Lab.status == status)
    total = query.count()
    item = (
        query.order_by(Lab.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PageResponse(
        list=[LabResponse.model_validate(lab) for lab in item], total=total
    )


def get_lab(db: Session, lab_id: int):
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BussinessException("实验室不存在")
    return LabResponse.model_validate(lab)


def create_lab(db: Session, data: LabCreateRequest):
    exist = db.query(Lab).filter(Lab.name == data.name).first()
    if exist:
        raise BussinessException("实验室名称已存在")
    lab_dict = data.model_dump(exclude_none=True)
    lab = Lab(**lab_dict)
    db.add(lab)
    db.commit()
    db.refresh(lab)
    return LabResponse.model_validate(lab)


def update_lab(db: Session, lab_id: int, data: LabUpdateRequest):
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BussinessException("用户不存在")
    payload = data.model_dump(exclude_none=True)
    for filed, value in payload.items():
        setattr(lab, filed, value)
    db.commit()
    db.refresh(lab)
    return LabResponse.model_validate(lab)


def delete_lab(db: Session, user_id: int):
    lab = db.query(Lab).filter(Lab.id == user_id).first()
    if not lab:
        raise BussinessException("用户不存在")
    db.delete(lab)
    db.commit()
    return True
