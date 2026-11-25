"""交互：收藏、申请、行为日志"""
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import Favorite, Application, BehaviorLog, Topic, SysUser
from utils import ok, fail, fmt_dt, page_result
from deps import get_current_user, get_user_roles, require_role

router = APIRouter(prefix="/api", tags=["interaction"])


# ---- 收藏 ----
@router.get("/favorite/list")
def fav_list(page: int = 1, pageSize: int = 10, db: Session = Depends(get_db),
             user: SysUser = Depends(get_current_user)):
    q = db.query(Favorite).filter(Favorite.user_id == user.id).order_by(Favorite.id.desc())
    def _t(f):
        t = db.query(Topic).filter(Topic.id == f.topic_id).first()
        return {"id": f.id, "topicId": f.topic_id,
                "topicTitle": t.title if t else "",
                "topicDirection": t.direction if t else "",
                "createTime": fmt_dt(f.create_time)}
    return ok(page_result(q, page, pageSize, transformer=_t))


@router.post("/favorite/{tid}")
def fav_add(tid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    exists = db.query(Favorite).filter(Favorite.user_id == user.id, Favorite.topic_id == tid).first()
    if exists: return ok({"msg": "已收藏"})
    db.add(Favorite(user_id=user.id, topic_id=tid))
    db.add(BehaviorLog(user_id=user.id, topic_id=tid, action="favorite"))
    t = db.query(Topic).filter(Topic.id == tid).first()
    if t: t.favorite_count = (t.favorite_count or 0) + 1
    db.commit(); return ok()


@router.delete("/favorite/{tid}")
def fav_del(tid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    db.query(Favorite).filter(Favorite.user_id == user.id, Favorite.topic_id == tid).delete()
    t = db.query(Topic).filter(Topic.id == tid).first()
    if t and t.favorite_count and t.favorite_count > 0: t.favorite_count -= 1
    db.commit(); return ok()


# ---- 申请 ----
class ApplyIn(BaseModel):
    topic_id: int
    reason: Optional[str] = None


class ReplyIn(BaseModel):
    status: int  # 1 通过 2 拒绝
    reply: Optional[str] = None


def _app_dto(db: Session, a: Application):
    t = db.query(Topic).filter(Topic.id == a.topic_id).first()
    u = db.query(SysUser).filter(SysUser.id == a.user_id).first()
    return {
        "id": a.id, "userId": a.user_id, "studentName": u.real_name if u else "",
        "topicId": a.topic_id,
        "topicTitle": t.title if t else "",
        "topicDirection": t.direction if t else "",
        "teacherId": t.teacher_id if t else None,
        "reason": a.reason, "status": a.status, "reply": a.reply,
        "createTime": fmt_dt(a.create_time),
        "updateTime": fmt_dt(a.update_time),
    }


@router.get("/application/mine")
def app_mine(page: int = 1, pageSize: int = 10, status: Optional[int] = None,
             db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    q = db.query(Application).filter(Application.user_id == user.id)
    if status is not None: q = q.filter(Application.status == status)
    q = q.order_by(Application.id.desc())
    return ok(page_result(q, page, pageSize, transformer=lambda a: _app_dto(db, a)))


@router.post("/application")
def app_create(body: ApplyIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    t = db.query(Topic).filter(Topic.id == body.topic_id).first()
    if not t or t.status != 1:
        return fail("选题不可申请")
    if db.query(Application).filter(Application.user_id == user.id,
                                    Application.topic_id == body.topic_id,
                                    Application.status.in_([0, 1])).first():
        return fail("您已申请过该选题")
    a = Application(user_id=user.id, topic_id=body.topic_id, reason=body.reason, status=0)
    db.add(a)
    db.add(BehaviorLog(user_id=user.id, topic_id=body.topic_id, action="apply"))
    t.apply_count = (t.apply_count or 0) + 1
    db.commit(); db.refresh(a)
    return ok({"id": a.id})


@router.get("/application/audit", dependencies=[Depends(require_role("teacher", "admin"))])
def app_audit_list(page: int = 1, pageSize: int = 10, status: Optional[int] = None,
                   db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    """导师只看自己选题下的申请；管理员看全部"""
    roles = get_user_roles(db, user.id)
    q = db.query(Application).join(Topic, Topic.id == Application.topic_id)
    if "admin" not in roles:
        q = q.filter(Topic.teacher_id == user.id)
    if status is not None: q = q.filter(Application.status == status)
    q = q.order_by(Application.id.desc())
    return ok(page_result(q, page, pageSize, transformer=lambda a: _app_dto(db, a)))


@router.post("/application/{aid}/reply", dependencies=[Depends(require_role("teacher", "admin"))])
def app_reply(aid: int, body: ReplyIn, db: Session = Depends(get_db),
              user: SysUser = Depends(get_current_user)):
    a = db.query(Application).filter(Application.id == aid).first()
    if not a: return fail("申请不存在")
    t = db.query(Topic).filter(Topic.id == a.topic_id).first()
    roles = get_user_roles(db, user.id)
    if "admin" not in roles and (not t or t.teacher_id != user.id):
        return fail("无权限")
    a.status = body.status; a.reply = body.reply
    db.commit(); return ok()


@router.delete("/application/{aid}")
def app_cancel(aid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    a = db.query(Application).filter(Application.id == aid).first()
    if not a or a.user_id != user.id: return fail("无权限")
    if a.status != 0: return fail("已审核的申请不可撤销")
    db.delete(a); db.commit(); return ok()


# ---- 行为日志（管理员可查）----
@router.get("/behavior/list", dependencies=[Depends(require_role("admin", "teacher"))])
def beh_list(page: int = 1, pageSize: int = 10, action: Optional[str] = None,
             db: Session = Depends(get_db)):
    q = db.query(BehaviorLog)
    if action: q = q.filter(BehaviorLog.action == action)
    q = q.order_by(BehaviorLog.id.desc())
    def _t(b):
        u = db.query(SysUser).filter(SysUser.id == b.user_id).first()
        t = db.query(Topic).filter(Topic.id == b.topic_id).first()
        return {"id": b.id, "userId": b.user_id, "userName": u.real_name if u else "",
                "topicId": b.topic_id, "topicTitle": t.title if t else "",
                "action": b.action, "createTime": fmt_dt(b.create_time)}
    return ok(page_result(q, page, pageSize, transformer=_t))
