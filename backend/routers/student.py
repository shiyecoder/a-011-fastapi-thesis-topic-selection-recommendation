"""学生画像：兴趣、课程、文献"""
from typing import Optional, List
from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import (
    StudentProfile, StudentInterest, StudentCourse, StudentLiterature,
    TopicKeyword, SysUser,
)
from utils import ok, fail, fmt_dt, page_result
from deps import get_current_user

router = APIRouter(prefix="/api/student", tags=["student"])


class ProfileIn(BaseModel):
    student_no: Optional[str] = None
    major: Optional[str] = None
    grade: Optional[str] = None
    bio: Optional[str] = None


@router.get("/profile")
def get_profile(db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    p = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not p:
        p = StudentProfile(user_id=user.id); db.add(p); db.commit(); db.refresh(p)
    return ok({
        "id": p.id, "userId": p.user_id, "studentNo": p.student_no,
        "major": p.major, "grade": p.grade, "bio": p.bio,
        "createTime": fmt_dt(p.create_time),
    })


@router.put("/profile")
def upd_profile(body: ProfileIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    p = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not p:
        p = StudentProfile(user_id=user.id); db.add(p)
    for k, v in body.dict(exclude_none=True).items():
        setattr(p, k, v)
    db.commit(); return ok()


# ---- 兴趣 ----
class InterestIn(BaseModel):
    keyword_ids: List[int]


@router.get("/interest/list")
def interest_list(db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    rows = db.query(StudentInterest).filter(StudentInterest.user_id == user.id).all()
    kw_map = {k.id: k.word for k in db.query(TopicKeyword).all()}
    return ok([{
        "id": r.id, "keywordId": r.keyword_id, "keywordName": kw_map.get(r.keyword_id, ""),
        "weight": r.weight, "createTime": fmt_dt(r.create_time),
    } for r in rows])


@router.post("/interest")
def interest_set(body: InterestIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    db.query(StudentInterest).filter(StudentInterest.user_id == user.id).delete()
    for kid in body.keyword_ids:
        db.add(StudentInterest(user_id=user.id, keyword_id=kid, weight=1.0))
    db.commit(); return ok()


# ---- 课程 ----
class CourseIn(BaseModel):
    course_name: str
    score: Optional[float] = None
    semester: Optional[str] = None


@router.get("/course/list")
def course_list(page: int = 1, pageSize: int = 10, db: Session = Depends(get_db),
                user: SysUser = Depends(get_current_user)):
    q = db.query(StudentCourse).filter(StudentCourse.user_id == user.id).order_by(StudentCourse.id.desc())
    def _t(c): return {"id": c.id, "courseName": c.course_name, "score": c.score,
                        "semester": c.semester, "createTime": fmt_dt(c.create_time)}
    return ok(page_result(q, page, pageSize, transformer=_t))


@router.post("/course")
def course_create(body: CourseIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    c = StudentCourse(user_id=user.id, **body.dict()); db.add(c); db.commit(); db.refresh(c)
    return ok({"id": c.id})


@router.put("/course/{cid}")
def course_update(cid: int, body: CourseIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    c = db.query(StudentCourse).filter(StudentCourse.id == cid, StudentCourse.user_id == user.id).first()
    if not c: return fail("课程不存在")
    for k, v in body.dict().items(): setattr(c, k, v)
    db.commit(); return ok()


@router.delete("/course/{cid}")
def course_delete(cid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    db.query(StudentCourse).filter(StudentCourse.id == cid, StudentCourse.user_id == user.id).delete()
    db.commit(); return ok()


# ---- 文献 ----
class LiteratureIn(BaseModel):
    title: str
    direction: Optional[str] = None
    read_date: Optional[date] = None


@router.get("/literature/list")
def lit_list(page: int = 1, pageSize: int = 10, db: Session = Depends(get_db),
             user: SysUser = Depends(get_current_user)):
    q = db.query(StudentLiterature).filter(StudentLiterature.user_id == user.id).order_by(StudentLiterature.id.desc())
    def _t(l): return {"id": l.id, "title": l.title, "direction": l.direction,
                        "readDate": l.read_date.isoformat() if l.read_date else None,
                        "createTime": fmt_dt(l.create_time)}
    return ok(page_result(q, page, pageSize, transformer=_t))


@router.post("/literature")
def lit_create(body: LiteratureIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    l = StudentLiterature(user_id=user.id, **body.dict()); db.add(l); db.commit(); db.refresh(l)
    return ok({"id": l.id})


@router.put("/literature/{lid}")
def lit_update(lid: int, body: LiteratureIn, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    l = db.query(StudentLiterature).filter(StudentLiterature.id == lid,
                                            StudentLiterature.user_id == user.id).first()
    if not l: return fail("文献不存在")
    for k, v in body.dict().items(): setattr(l, k, v)
    db.commit(); return ok()


@router.delete("/literature/{lid}")
def lit_delete(lid: int, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    db.query(StudentLiterature).filter(StudentLiterature.id == lid,
                                       StudentLiterature.user_id == user.id).delete()
    db.commit(); return ok()
