from datetime import datetime
import json

from sqlalchemy.orm import Session

from app.common.exceptions import BussinessException
from app.model.reservation import Reservation
from app.model.user import User
from langchain_core.tools import tool

from app.service import equipment_service, kb_service, lab_service, reservation_service


def bulid_tools(db: Session, current_user: User):
    @tool
    def search_lab_docs(query: str) -> str:
        """检索实验室资料"""
        try:
            return (
                kb_service.search(query)
                or "没有找到相关的实验室资料，请尝试其他关键字。"
            )
        except Exception as exc:
            return json.dumps({"ok": False, "err": str(exc)}, ensure_ascii=False)

    @tool
    def list_open_labs(keywords: str = "") -> str:
        """查询开放实验室列表"""

        try:
            keywords = keywords.strip() or None
            page = lab_service.get_lab_list(
                db, page=1, page_size=10, labname=keywords, status=1
            )
            rows = [
                {
                    "id": item.id,
                    "name": item.name,
                    "location": item.location,
                    "capacity": item.capacity,
                    "open_time": item.open_time,
                    "close_time": item.close_time,
                }
                for item in page.list
            ]
            return json.dumps({"total": page.total, "labs": rows}, ensure_ascii=False)

        except Exception as exc:
            return json.dumps({"ok": False, "err": str(exc)}, ensure_ascii=False)

    @tool
    def list_lab_equipments(lab_id: int | None = None, keywords: str = "") -> str:
        """查询设备：传 lab_id 查某实验室设备；传 keywords 按设备名全库模糊搜索；两者可同时给"""

        try:
            keywords = keywords.strip() or None
            page = equipment_service.get_equipment_page_list(
                db, lab_id=lab_id, page=1, page_size=10, keywords=keywords
            )
            rows = [
                {
                    "id": item.id,
                    "name": item.name,
                    "lab_id": item.lab_id,
                    "lab_name": getattr(item, "lab_name", None),
                    "spec": getattr(item, "spec", None),
                    "quantity": getattr(item, "quantity", None),
                    "status": getattr(item, "status", None),
                }
                for item in page.list
            ]
            return json.dumps(
                {"total": page.total, "equipments": rows}, ensure_ascii=False
            )

        except Exception as exc:
            return json.dumps({"ok": False, "err": str(exc)}, ensure_ascii=False)

    @tool
    def create_lab_reservation(
        lab_id: int,
        date: str,
        start_time: str,
        end_time: str,
        equipment_id: int | None = None,
        remark: str | None = None,
    ) -> str:
        """创建预约实验室或设备"""
        try:
            data = Reservation(
                lab_id=lab_id,
                equipment_id=equipment_id,
                date=date,
                start_time=start_time,
                end_time=end_time,
                remark=remark,
            )
            reservation_service.create_reservation(db, current_user, data)
            return json.dumps(
                {
                    "ok": True,
                    "message": "预约成功",
                    "lab_id": lab_id,
                    "equipment_id": equipment_id,
                    "date": date,
                    "start_time": start_time,
                    "end_time": end_time,
                },
                ensure_ascii=False,
            )
        except BussinessException as exc:
            return json.dumps({"ok": False, "err": str(exc)}, ensure_ascii=False)

        except Exception as exc:
            return json.dumps({"ok": False, "err": str(exc)}, ensure_ascii=False)

    @tool
    def get_today() -> str:
        """获取今天的日期"""
        return datetime.now().strftime("%Y-%m-%d")

    return [
        search_lab_docs,
        list_open_labs,
        list_lab_equipments,
        create_lab_reservation,
        get_today,
    ]
