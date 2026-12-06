import os
import time
import uuid
import shutil
from pathlib import Path
from fastapi import APIRouter
from fastapi import UploadFile, File
from app.common.exceptions import BussinessException
from app.common.response import Response
from app.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE, UPLOAD_DIR
from app.schemas.file import FileResponse

router = APIRouter(prefix="/files", tags=["文件管理"])


@router.post("/upload")
def upload(file: UploadFile = File(...)):  # ...表示必填
    if not file.filename:
        raise BussinessException(message="文件名不能为空")

    original_name = os.path.basename(file.filename)

    ext = Path(original_name).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise BussinessException(message=f"文件类型不支持:{ext}")

    if file.size and file.size > MAX_FILE_SIZE:
        raise BussinessException(
            message=f"文件大小不能超过{MAX_FILE_SIZE//1024//1024}MB"
        )

    # 设置文件名
    disk_name = f"{int(time.time()*1000)}_{uuid.uuid4().hex[:8]}{ext}"
    save_path = UPLOAD_DIR / disk_name

    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return Response.success(
        data=FileResponse(
            original_name=original_name,
            disk_name=disk_name,
            size=file.size,
            url=f"/uploads/{disk_name}",
        )
    )
