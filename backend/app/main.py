from ast import Await
import asyncio
from contextlib import asynccontextmanager
from traceback import print_exc
import traceback
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from app.config import UPLOAD_DIR
from app.model.user import User
from app.model.lab import Lab
from app.database import Base, engine
from app.api import api
from app.common.exceptions import (
    BussinessException,
    bussniess_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler,
)
from starlette.middleware.cors import CORSMiddleware
from app.model.equipment import Equipment
from app.model.reservation import Reservation
from app.service import reservation_service, kb_service

Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await asyncio.to_thread(kb_service.warmup)

    except Exception:
        traceback.print_exc()

    # 启动：创建后台异步任务
    task = asyncio.create_task(reservation_service.run_expire_scan())

    try:
        yield
    finally:
        # 关闭：取消任务
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(lifespan=lifespan)


origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # 允许的前端源，不要直接写 ["*"]
    allow_credentials=True,  # ✅ 关键：允许前端携带 Authorization token
    allow_methods=["*"],  # 允许所有请求方法 GET POST PUT DELETE OPTIONS
    allow_headers=["*"],  # 允许所有请求头（包含Authorization）
)


app.include_router(api)

# 注册全局异常处理
app.add_exception_handler(BussinessException, bussniess_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)


# 挂在静态文件  /uploads/xx.jpg  http://localhost:8000/uploads/xx.jpg
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.get("/")
def root():
    return {"message": "Fastapi 工程正在运行中"}
