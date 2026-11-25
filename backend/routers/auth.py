"""认证与个人信息：登录、注册、个人信息、改密码、上传头像"""
import os, uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from database import get_db
from models import SysUser, SysRole, SysUserRole, SysMenu, SysRoleMenu, StudentProfile
from utils import hash_password, verify_password, create_token, ok, fail, fmt_dt
from deps import get_current_user, get_user_roles
from config import settings

router = APIRouter(prefix="/api", tags=["auth"])


class LoginIn(BaseModel):
    username: str
    password: str


class RegisterIn(BaseModel):
    username: str
    password: str
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role_code: str  # teacher / student


class ChangePwdIn(BaseModel):
    old_password: str
    new_password: str


class UpdateProfileIn(BaseModel):
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[int] = None


def _build_menu_tree(menus):
    """根据扁平菜单列表构建树（按 sort_no 排序），隐藏 hidden=1"""
    items = [
        {
            "id": m.id,
            "parentId": m.parent_id,
            "menuName": m.menu_name,
            "menuType": m.menu_type,
            "path": m.path,
            "component": m.component,
            "icon": m.icon,
            "perms": m.perms,
            "sortNo": m.sort_no,
            "hidden": m.hidden,
            "children": [],
        }
        for m in menus if m.hidden != 1
    ]
    idx = {i["id"]: i for i in items}
    roots = []
    for it in items:
        p = idx.get(it["parentId"])
        if p:
            p["children"].append(it)
        else:
            roots.append(it)
    # 排序
    def _sort(arr):
        arr.sort(key=lambda x: x["sortNo"])
        for x in arr:
            _sort(x["children"])
    _sort(roots)
    return roots


@router.post("/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.username == body.username).first()
    if not user or not verify_password(body.password, user.password):
        return fail("用户名或密码错误")
    if user.status != 1:
        return fail("账号已禁用")
    roles = get_user_roles(db, user.id)
    token = create_token({"uid": user.id, "username": user.username, "roles": roles})
    return ok({
        "token": token,
        "user": {
            "id": user.id, "username": user.username, "realName": user.real_name,
            "avatar": user.avatar, "email": user.email, "phone": user.phone,
            "gender": user.gender, "roles": roles,
        }
    })


@router.post("/auth/register")
def register(body: RegisterIn, db: Session = Depends(get_db)):
    if db.query(SysUser).filter(SysUser.username == body.username).first():
        return fail("用户名已存在")
    if body.role_code not in ("student", "teacher"):
        return fail("角色非法")
    user = SysUser(
        username=body.username, password=hash_password(body.password),
        real_name=body.real_name, email=body.email, phone=body.phone, status=1,
    )
    db.add(user); db.commit(); db.refresh(user)
    role = db.query(SysRole).filter(SysRole.role_code == body.role_code).first()
    if role:
        db.add(SysUserRole(user_id=user.id, role_id=role.id))
    if body.role_code == "student":
        db.add(StudentProfile(user_id=user.id))
    db.commit()
    return ok({"id": user.id})


@router.get("/auth/menus")
def my_menus(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    """根据当前用户角色返回菜单树"""
    role_ids = [r[0] for r in db.query(SysUserRole.role_id).filter(SysUserRole.user_id == user.id).all()]
    if not role_ids:
        return ok([])
    menu_ids = [m[0] for m in db.query(SysRoleMenu.menu_id).filter(SysRoleMenu.role_id.in_(role_ids)).all()]
    menus = db.query(SysMenu).filter(SysMenu.id.in_(menu_ids)).order_by(SysMenu.sort_no).all()
    return ok(_build_menu_tree(menus))


@router.get("/auth/info")
def my_info(user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    roles = get_user_roles(db, user.id)
    return ok({
        "id": user.id, "username": user.username, "realName": user.real_name,
        "avatar": user.avatar, "email": user.email, "phone": user.phone,
        "gender": user.gender, "roles": roles,
        "createTime": fmt_dt(user.create_time),
    })


@router.put("/auth/info")
def update_my_info(body: UpdateProfileIn, user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    for k, v in body.dict(exclude_none=True).items():
        setattr(user, k, v)
    db.commit()
    return ok()


@router.put("/auth/password")
def change_password(body: ChangePwdIn, user: SysUser = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(body.old_password, user.password):
        return fail("原密码错误")
    user.password = hash_password(body.new_password)
    db.commit()
    return ok()


@router.post("/upload")
def upload(file: UploadFile = File(...), user: SysUser = Depends(get_current_user)):
    """通用文件/图片上传，返回可访问 URL"""
    ext = os.path.splitext(file.filename or "")[1].lower() or ".bin"
    name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"
    path = os.path.join(settings.UPLOAD_DIR, name)
    with open(path, "wb") as f:
        f.write(file.file.read())
    url = f"{settings.UPLOAD_URL_PREFIX}/{name}"
    return ok({"url": url, "name": file.filename})


@router.post("/auth/avatar")
def upload_avatar(file: UploadFile = File(None),
                   url: Optional[str] = None,
                   user: SysUser = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    """支持两种方式：直接上传文件，或仅传 url 绑定已上传的图片到当前用户"""
    if url:
        user.avatar = url
        db.commit()
        return ok({"avatar": url})
    if not file:
        return fail("缺少文件或 url 参数")
    ext = os.path.splitext(file.filename or "")[1].lower() or ".png"
    name = f"avatar_{user.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
    path = os.path.join(settings.UPLOAD_DIR, name)
    with open(path, "wb") as f:
        f.write(file.file.read())
    new_url = f"{settings.UPLOAD_URL_PREFIX}/{name}"
    user.avatar = new_url
    db.commit()
    return ok({"avatar": new_url})
