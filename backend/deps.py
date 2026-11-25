"""鉴权依赖：从 token 中获取当前用户与角色"""
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from database import get_db
from models import SysUser, SysUserRole, SysRole
from utils import decode_token


def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db),
) -> SysUser:
    """解析 Authorization Header，返回当前登录用户"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未登录")
    token = authorization.split(" ", 1)[1]
    payload = decode_token(token)
    uid = payload.get("uid")
    user = db.query(SysUser).filter(SysUser.id == uid).first()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    if user.status != 1:
        raise HTTPException(status_code=403, detail="账号已禁用")
    return user


def get_user_roles(db: Session, user_id: int):
    """获取用户角色编码列表"""
    rows = (
        db.query(SysRole.role_code)
        .join(SysUserRole, SysUserRole.role_id == SysRole.id)
        .filter(SysUserRole.user_id == user_id)
        .all()
    )
    return [r[0] for r in rows]


def require_role(*roles):
    """角色限制依赖工厂"""
    def _dep(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
        codes = get_user_roles(db, user.id)
        if not any(r in codes for r in roles):
            raise HTTPException(status_code=403, detail="无权限")
        return user
    return _dep
