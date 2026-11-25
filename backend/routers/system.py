"""系统管理：用户、角色、菜单"""
from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import SysUser, SysRole, SysMenu, SysUserRole, SysRoleMenu, StudentProfile
from utils import ok, fail, fmt_dt, hash_password, page_result
from deps import require_role, get_user_roles

router = APIRouter(prefix="/api/system", tags=["system"])


# ---------- 用户管理 ----------
class UserCreate(BaseModel):
    username: str
    password: str = "123456"
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[int] = 0
    status: Optional[int] = 1
    role_ids: List[int] = []


class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[int] = None
    status: Optional[int] = None
    role_ids: Optional[List[int]] = None


def _user_dto(db: Session, u: SysUser):
    roles = (
        db.query(SysRole)
        .join(SysUserRole, SysUserRole.role_id == SysRole.id)
        .filter(SysUserRole.user_id == u.id).all()
    )
    return {
        "id": u.id, "username": u.username, "realName": u.real_name,
        "email": u.email, "phone": u.phone, "gender": u.gender,
        "avatar": u.avatar, "status": u.status,
        "createTime": fmt_dt(u.create_time),
        "roleIds": [r.id for r in roles],
        "roleNames": [r.role_name for r in roles],
    }


@router.get("/user/list", dependencies=[Depends(require_role("admin"))])
def user_list(
    page: int = 1, pageSize: int = 10,
    keyword: Optional[str] = None, status: Optional[int] = None,
    roleId: Optional[int] = None,
    db: Session = Depends(get_db),
):
    q = db.query(SysUser)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter((SysUser.username.like(like)) | (SysUser.real_name.like(like)))
    if status is not None:
        q = q.filter(SysUser.status == status)
    if roleId:
        q = q.join(SysUserRole, SysUserRole.user_id == SysUser.id).filter(SysUserRole.role_id == roleId)
    q = q.order_by(SysUser.id.desc())
    return ok(page_result(q, page, pageSize, transformer=lambda u: _user_dto(db, u)))


@router.post("/user", dependencies=[Depends(require_role("admin"))])
def user_create(body: UserCreate, db: Session = Depends(get_db)):
    if db.query(SysUser).filter(SysUser.username == body.username).first():
        return fail("用户名已存在")
    u = SysUser(
        username=body.username, password=hash_password(body.password),
        real_name=body.real_name, email=body.email, phone=body.phone,
        gender=body.gender or 0, status=body.status if body.status is not None else 1,
    )
    db.add(u); db.commit(); db.refresh(u)
    for rid in body.role_ids:
        db.add(SysUserRole(user_id=u.id, role_id=rid))
    # 学生角色：建画像
    role_codes = [r.role_code for r in db.query(SysRole).filter(SysRole.id.in_(body.role_ids)).all()]
    if "student" in role_codes:
        db.add(StudentProfile(user_id=u.id))
    db.commit()
    return ok({"id": u.id})


@router.put("/user/{uid}", dependencies=[Depends(require_role("admin"))])
def user_update(uid: int, body: UserUpdate, db: Session = Depends(get_db)):
    u = db.query(SysUser).filter(SysUser.id == uid).first()
    if not u:
        return fail("用户不存在")
    data = body.dict(exclude_none=True)
    role_ids = data.pop("role_ids", None)
    for k, v in data.items():
        setattr(u, k, v)
    if role_ids is not None:
        db.query(SysUserRole).filter(SysUserRole.user_id == uid).delete()
        for rid in role_ids:
            db.add(SysUserRole(user_id=uid, role_id=rid))
    db.commit()
    return ok()


@router.delete("/user/{uid}", dependencies=[Depends(require_role("admin"))])
def user_delete(uid: int, db: Session = Depends(get_db)):
    if uid == 1:
        return fail("不能删除超级管理员")
    db.query(SysUser).filter(SysUser.id == uid).delete()
    db.query(SysUserRole).filter(SysUserRole.user_id == uid).delete()
    db.commit()
    return ok()


@router.post("/user/{uid}/reset", dependencies=[Depends(require_role("admin"))])
def user_reset(uid: int, db: Session = Depends(get_db)):
    u = db.query(SysUser).filter(SysUser.id == uid).first()
    if not u:
        return fail("用户不存在")
    u.password = hash_password("123456")
    db.commit()
    return ok({"msg": "密码已重置为 123456"})


# ---------- 角色管理 ----------
class RoleCreate(BaseModel):
    role_code: str
    role_name: str
    remark: Optional[str] = None
    menu_ids: List[int] = []


@router.get("/role/list", dependencies=[Depends(require_role("admin"))])
def role_list(page: int = 1, pageSize: int = 10, keyword: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(SysRole)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter((SysRole.role_name.like(like)) | (SysRole.role_code.like(like)))
    q = q.order_by(SysRole.id.asc())
    def _t(r):
        return {"id": r.id, "roleCode": r.role_code, "roleName": r.role_name,
                "remark": r.remark, "createTime": fmt_dt(r.create_time)}
    return ok(page_result(q, page, pageSize, transformer=_t))


@router.get("/role/all", dependencies=[Depends(require_role("admin"))])
def role_all(db: Session = Depends(get_db)):
    rs = db.query(SysRole).order_by(SysRole.id.asc()).all()
    return ok([{"id": r.id, "roleCode": r.role_code, "roleName": r.role_name} for r in rs])


@router.post("/role", dependencies=[Depends(require_role("admin"))])
def role_create(body: RoleCreate, db: Session = Depends(get_db)):
    if db.query(SysRole).filter(SysRole.role_code == body.role_code).first():
        return fail("角色编码已存在")
    r = SysRole(role_code=body.role_code, role_name=body.role_name, remark=body.remark)
    db.add(r); db.commit(); db.refresh(r)
    for mid in body.menu_ids:
        db.add(SysRoleMenu(role_id=r.id, menu_id=mid))
    db.commit()
    return ok({"id": r.id})


@router.put("/role/{rid}", dependencies=[Depends(require_role("admin"))])
def role_update(rid: int, body: RoleCreate, db: Session = Depends(get_db)):
    r = db.query(SysRole).filter(SysRole.id == rid).first()
    if not r:
        return fail("角色不存在")
    r.role_code = body.role_code
    r.role_name = body.role_name
    r.remark = body.remark
    db.query(SysRoleMenu).filter(SysRoleMenu.role_id == rid).delete()
    for mid in body.menu_ids:
        db.add(SysRoleMenu(role_id=rid, menu_id=mid))
    db.commit()
    return ok()


@router.delete("/role/{rid}", dependencies=[Depends(require_role("admin"))])
def role_delete(rid: int, db: Session = Depends(get_db)):
    if rid in (1, 2, 3):
        return fail("内置角色不可删除")
    db.query(SysRole).filter(SysRole.id == rid).delete()
    db.query(SysRoleMenu).filter(SysRoleMenu.role_id == rid).delete()
    db.query(SysUserRole).filter(SysUserRole.role_id == rid).delete()
    db.commit()
    return ok()


@router.get("/role/{rid}/menus", dependencies=[Depends(require_role("admin"))])
def role_menus(rid: int, db: Session = Depends(get_db)):
    ids = [m[0] for m in db.query(SysRoleMenu.menu_id).filter(SysRoleMenu.role_id == rid).all()]
    return ok(ids)


# ---------- 菜单管理 ----------
class MenuIn(BaseModel):
    parent_id: int = 0
    menu_name: str
    menu_type: int = 2
    path: Optional[str] = None
    component: Optional[str] = None
    icon: Optional[str] = None
    perms: Optional[str] = None
    sort_no: int = 0
    hidden: int = 0


def _menu_dto(m: SysMenu):
    return {
        "id": m.id, "parentId": m.parent_id, "menuName": m.menu_name,
        "menuType": m.menu_type, "path": m.path, "component": m.component,
        "icon": m.icon, "perms": m.perms, "sortNo": m.sort_no, "hidden": m.hidden,
        "createTime": fmt_dt(m.create_time),
    }


@router.get("/menu/tree", dependencies=[Depends(require_role("admin"))])
def menu_tree(db: Session = Depends(get_db)):
    """完整菜单树（含隐藏，用于角色配置和菜单管理）"""
    menus = db.query(SysMenu).order_by(SysMenu.sort_no).all()
    items = [{"id": m.id, "parentId": m.parent_id, "menuName": m.menu_name,
              "menuType": m.menu_type, "path": m.path, "component": m.component,
              "icon": m.icon, "perms": m.perms, "sortNo": m.sort_no, "hidden": m.hidden,
              "createTime": fmt_dt(m.create_time), "children": []} for m in menus]
    idx = {i["id"]: i for i in items}
    roots = []
    for it in items:
        p = idx.get(it["parentId"])
        if p:
            p["children"].append(it)
        else:
            roots.append(it)
    return ok(roots)


@router.get("/menu/list", dependencies=[Depends(require_role("admin"))])
def menu_list(db: Session = Depends(get_db)):
    menus = db.query(SysMenu).order_by(SysMenu.sort_no).all()
    return ok([_menu_dto(m) for m in menus])


@router.post("/menu", dependencies=[Depends(require_role("admin"))])
def menu_create(body: MenuIn, db: Session = Depends(get_db)):
    m = SysMenu(**body.dict())
    db.add(m); db.commit(); db.refresh(m)
    return ok({"id": m.id})


@router.put("/menu/{mid}", dependencies=[Depends(require_role("admin"))])
def menu_update(mid: int, body: MenuIn, db: Session = Depends(get_db)):
    m = db.query(SysMenu).filter(SysMenu.id == mid).first()
    if not m:
        return fail("菜单不存在")
    for k, v in body.dict().items():
        setattr(m, k, v)
    db.commit()
    return ok()


@router.delete("/menu/{mid}", dependencies=[Depends(require_role("admin"))])
def menu_delete(mid: int, db: Session = Depends(get_db)):
    # 同时删除子菜单
    children = db.query(SysMenu.id).filter(SysMenu.parent_id == mid).all()
    ids = [mid] + [c[0] for c in children]
    db.query(SysMenu).filter(SysMenu.id.in_(ids)).delete(synchronize_session=False)
    db.query(SysRoleMenu).filter(SysRoleMenu.menu_id.in_(ids)).delete(synchronize_session=False)
    db.commit()
    return ok()
