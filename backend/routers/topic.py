"""选题、类别、关键词、审核"""
from typing import Optional, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel

from database import get_db
from models import (
    Topic, TopicCategory, TopicKeyword, TopicKeywordRel,
    SysUser, BehaviorLog,
)
from utils import ok, fail, fmt_dt, page_result
from deps import get_current_user, require_role, get_user_roles

router = APIRouter(prefix="/api", tags=["topic"])


# ---------- 类别 ----------
class CategoryIn(BaseModel):
    name: str
    description: Optional[str] = None


@router.get("/category/list")
def cat_list(page: int = 1, pageSize: int = 10, keyword: Optional[str] = None,
             db: Session = Depends(get_db), _: SysUser = Depends(get_current_user)):
    q = db.query(TopicCategory)
    if keyword:
        q = q.filter(TopicCategory.name.like(f"%{keyword}%"))
    q = q.order_by(TopicCategory.id.asc())
    def _t(c): return {"id": c.id, "name": c.name, "description": c.description,
                        "createTime": fmt_dt(c.create_time)}
    return ok(page_result(q, page, pageSize, transformer=_t))


@router.get("/category/all")
def cat_all(db: Session = Depends(get_db), _: SysUser = Depends(get_current_user)):
    cs = db.query(TopicCategory).order_by(TopicCategory.id.asc()).all()
    return ok([{"id": c.id, "name": c.name} for c in cs])


@router.post("/category", dependencies=[Depends(require_role("admin"))])
def cat_create(body: CategoryIn, db: Session = Depends(get_db)):
    if db.query(TopicCategory).filter(TopicCategory.name == body.name).first():
        return fail("类别名称已存在")
    c = TopicCategory(**body.dict()); db.add(c); db.commit(); db.refresh(c)
    return ok({"id": c.id})


@router.put("/category/{cid}", dependencies=[Depends(require_role("admin"))])
def cat_update(cid: int, body: CategoryIn, db: Session = Depends(get_db)):
    c = db.query(TopicCategory).filter(TopicCategory.id == cid).first()
    if not c: return fail("类别不存在")
    c.name, c.description = body.name, body.description
    db.commit(); return ok()


@router.delete("/category/{cid}", dependencies=[Depends(require_role("admin"))])
def cat_delete(cid: int, db: Session = Depends(get_db)):
    db.query(TopicCategory).filter(TopicCategory.id == cid).delete()
    db.commit(); return ok()


# ---------- 关键词 ----------
class KeywordIn(BaseModel):
    word: str


@router.get("/keyword/list")
def kw_list(page: int = 1, pageSize: int = 10, keyword: Optional[str] = None,
            db: Session = Depends(get_db), _: SysUser = Depends(get_current_user)):
    q = db.query(TopicKeyword)
    if keyword:
        q = q.filter(TopicKeyword.word.like(f"%{keyword}%"))
    q = q.order_by(TopicKeyword.id.asc())
    def _t(k): return {"id": k.id, "word": k.word, "createTime": fmt_dt(k.create_time)}
    return ok(page_result(q, page, pageSize, transformer=_t))


@router.get("/keyword/all")
def kw_all(db: Session = Depends(get_db), _: SysUser = Depends(get_current_user)):
    ks = db.query(TopicKeyword).order_by(TopicKeyword.id.asc()).all()
    return ok([{"id": k.id, "word": k.word} for k in ks])


@router.post("/keyword", dependencies=[Depends(require_role("admin"))])
def kw_create(body: KeywordIn, db: Session = Depends(get_db)):
    if db.query(TopicKeyword).filter(TopicKeyword.word == body.word).first():
        return fail("关键词已存在")
    k = TopicKeyword(word=body.word); db.add(k); db.commit(); db.refresh(k)
    return ok({"id": k.id})


@router.put("/keyword/{kid}", dependencies=[Depends(require_role("admin"))])
def kw_update(kid: int, body: KeywordIn, db: Session = Depends(get_db)):
    k = db.query(TopicKeyword).filter(TopicKeyword.id == kid).first()
    if not k: return fail("关键词不存在")
    k.word = body.word; db.commit(); return ok()


@router.delete("/keyword/{kid}", dependencies=[Depends(require_role("admin"))])
def kw_delete(kid: int, db: Session = Depends(get_db)):
    db.query(TopicKeyword).filter(TopicKeyword.id == kid).delete()
    db.query(TopicKeywordRel).filter(TopicKeywordRel.keyword_id == kid).delete()
    db.commit(); return ok()


# ---------- 选题 ----------
class TopicIn(BaseModel):
    title: str
    category_id: Optional[int] = None
    direction: Optional[str] = None
    difficulty: Optional[int] = 1
    description: Optional[str] = None
    required_skill: Optional[str] = None
    cover: Optional[str] = None
    quota: Optional[int] = 1
    keyword_ids: List[int] = []


def _topic_dto(db: Session, t: Topic):
    cat = db.query(TopicCategory).filter(TopicCategory.id == t.category_id).first()
    teacher = db.query(SysUser).filter(SysUser.id == t.teacher_id).first()
    kw_ids = [r[0] for r in db.query(TopicKeywordRel.keyword_id).filter(TopicKeywordRel.topic_id == t.id).all()]
    kws = db.query(TopicKeyword).filter(TopicKeyword.id.in_(kw_ids)).all() if kw_ids else []
    return {
        "id": t.id, "title": t.title, "categoryId": t.category_id,
        "categoryName": cat.name if cat else "",
        "teacherId": t.teacher_id, "teacherName": teacher.real_name if teacher else "",
        "direction": t.direction, "difficulty": t.difficulty,
        "description": t.description, "requiredSkill": t.required_skill,
        "cover": t.cover, "quota": t.quota, "status": t.status,
        "rejectReason": t.reject_reason,
        "viewCount": t.view_count, "favoriteCount": t.favorite_count, "applyCount": t.apply_count,
        "createTime": fmt_dt(t.create_time),
        "updateTime": fmt_dt(t.update_time),
        "keywordIds": kw_ids,
        "keywordNames": [k.word for k in kws],
    }


@router.get("/topic/list")
def topic_list(
    page: int = 1, pageSize: int = 10,
    keyword: Optional[str] = None,
    categoryId: Optional[int] = None,
    difficulty: Optional[int] = None,
    status: Optional[int] = None,
    teacherId: Optional[int] = None,
    mine: Optional[int] = 0,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    q = db.query(Topic)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(or_(Topic.title.like(like), Topic.direction.like(like)))
    if categoryId: q = q.filter(Topic.category_id == categoryId)
    if difficulty: q = q.filter(Topic.difficulty == difficulty)
    if status is not None: q = q.filter(Topic.status == status)
    if teacherId: q = q.filter(Topic.teacher_id == teacherId)
    if mine:
        roles = get_user_roles(db, user.id)
        if "teacher" in roles:
            q = q.filter(Topic.teacher_id == user.id)
    # 学生不应该看到未通过的（除非通过 status 显式过滤）
    roles = get_user_roles(db, user.id)
    if "admin" not in roles and "teacher" not in roles and status is None:
        q = q.filter(Topic.status == 1)
    q = q.order_by(Topic.id.desc())
    return ok(page_result(q, page, pageSize, transformer=lambda t: _topic_dto(db, t)))


@router.get("/topic/{tid}")
def topic_detail(tid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    t = db.query(Topic).filter(Topic.id == tid).first()
    if not t: return fail("选题不存在")
    # 记录浏览
    db.add(BehaviorLog(user_id=user.id, topic_id=tid, action="view"))
    t.view_count = (t.view_count or 0) + 1
    db.commit()
    return ok(_topic_dto(db, t))


@router.post("/topic", dependencies=[Depends(require_role("teacher", "admin"))])
def topic_create(body: TopicIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    t = Topic(
        title=body.title, category_id=body.category_id, teacher_id=user.id,
        direction=body.direction, difficulty=body.difficulty, description=body.description,
        required_skill=body.required_skill, cover=body.cover, quota=body.quota or 1,
        status=0,
    )
    db.add(t); db.commit(); db.refresh(t)
    for kid in body.keyword_ids:
        db.add(TopicKeywordRel(topic_id=t.id, keyword_id=kid))
    db.commit()
    return ok({"id": t.id})


@router.put("/topic/{tid}", dependencies=[Depends(require_role("teacher", "admin"))])
def topic_update(tid: int, body: TopicIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    t = db.query(Topic).filter(Topic.id == tid).first()
    if not t: return fail("选题不存在")
    roles = get_user_roles(db, user.id)
    if "admin" not in roles and t.teacher_id != user.id:
        return fail("无权限")
    for k in ("title", "category_id", "direction", "difficulty", "description",
              "required_skill", "cover", "quota"):
        v = getattr(body, k, None)
        if v is not None:
            setattr(t, k, v)
    # 修改后重新审核
    if "admin" not in roles:
        t.status = 0
    db.query(TopicKeywordRel).filter(TopicKeywordRel.topic_id == tid).delete()
    for kid in body.keyword_ids:
        db.add(TopicKeywordRel(topic_id=tid, keyword_id=kid))
    db.commit()
    return ok()


@router.delete("/topic/{tid}")
def topic_delete(tid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    t = db.query(Topic).filter(Topic.id == tid).first()
    if not t: return fail("选题不存在")
    roles = get_user_roles(db, user.id)
    if "admin" not in roles and t.teacher_id != user.id:
        return fail("无权限")
    db.query(Topic).filter(Topic.id == tid).delete()
    db.query(TopicKeywordRel).filter(TopicKeywordRel.topic_id == tid).delete()
    db.commit(); return ok()


class AuditIn(BaseModel):
    status: int   # 1 通过 2 驳回
    reject_reason: Optional[str] = None


@router.post("/topic/{tid}/audit", dependencies=[Depends(require_role("admin"))])
def topic_audit(tid: int, body: AuditIn, db: Session = Depends(get_db)):
    t = db.query(Topic).filter(Topic.id == tid).first()
    if not t: return fail("选题不存在")
    t.status = body.status
    t.reject_reason = body.reject_reason if body.status == 2 else None
    db.commit(); return ok()


@router.post("/topic/{tid}/withdraw")
def topic_withdraw(tid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    t = db.query(Topic).filter(Topic.id == tid).first()
    if not t: return fail("选题不存在")
    if t.teacher_id != user.id:
        return fail("无权限")
    t.status = 3
    db.commit(); return ok()
