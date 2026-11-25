"""通用工具：密码、JWT、统一响应、时间格式化、分页"""
from datetime import datetime, timedelta
from typing import Any
from passlib.context import CryptContext
from jose import jwt, JWTError
from fastapi import HTTPException, status
from config import settings

# 密码加解密上下文
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

# SQL 脚本中插入的占位密码（启动时会被替换为真实 bcrypt('123456')）
PLACEHOLDER_PWD = "$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG"


def hash_password(raw: str) -> str:
    """bcrypt 加密"""
    return pwd_ctx.hash(raw)


def verify_password(raw: str, hashed: str) -> bool:
    """bcrypt 验证；对占位密码视为 '123456'"""
    if hashed == PLACEHOLDER_PWD:
        return raw == "123456"
    try:
        return pwd_ctx.verify(raw, hashed)
    except Exception:
        return False


def create_token(payload: dict) -> str:
    """生成 JWT"""
    data = payload.copy()
    data["exp"] = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    """解码 JWT"""
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效或过期的 token")


def ok(data: Any = None, msg: str = "ok") -> dict:
    """统一成功响应"""
    return {"code": 200, "msg": msg, "data": data}


def fail(msg: str = "fail", code: int = 400) -> dict:
    """统一失败响应"""
    return {"code": code, "msg": msg, "data": None}


def fmt_dt(dt) -> str:
    """全局时间格式化函数：YYYY-MM-DD HH:mm:ss"""
    if dt is None:
        return ""
    if isinstance(dt, str):
        return dt
    if hasattr(dt, "strftime"):
        try:
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return str(dt)
    return str(dt)


def page_result(query, page: int, page_size: int, transformer=None):
    """通用分页：传入 SQLAlchemy Query，返回字典"""
    page = max(1, int(page or 1))
    page_size = max(1, min(100, int(page_size or 10)))
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    if transformer:
        items = [transformer(i) for i in items]
    return {"list": items, "total": total, "page": page, "pageSize": page_size}
