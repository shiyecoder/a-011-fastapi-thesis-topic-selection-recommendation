"""推荐与统计仪表盘"""
from datetime import datetime, timedelta
from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import (
    SysUser, SysRole, SysUserRole, Topic, TopicCategory, TopicKeyword,
    TopicKeywordRel, BehaviorLog, Favorite, Application, RecommendLog,
    StudentInterest,
)
from utils import ok, fmt_dt
from deps import get_current_user, get_user_roles
from recommend import recommend_for_user

router = APIRouter(prefix="/api", tags=["recommend_dashboard"])


# ---------------- 推荐 ----------------
@router.get("/recommend")
def my_recommend(top: int = 10, db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    res = recommend_for_user(db, user.id, top)
    data = []
    for t, s, r in res:
        cat = db.query(TopicCategory).filter(TopicCategory.id == t.category_id).first()
        teacher = db.query(SysUser).filter(SysUser.id == t.teacher_id).first()
        data.append({
            "topicId": t.id, "title": t.title,
            "categoryName": cat.name if cat else "",
            "teacherName": teacher.real_name if teacher else "",
            "direction": t.direction, "difficulty": t.difficulty,
            "cover": t.cover, "score": s, "reason": r,
        })
    return ok(data)


# ---------------- 行为分析（公共） ----------------
@router.get("/behavior/stats")
def behavior_stats(db: Session = Depends(get_db), _: SysUser = Depends(get_current_user)):
    # 选题热度 Top10（按 view+fav+apply 复合）
    rows = (
        db.query(Topic.id, Topic.title, Topic.view_count, Topic.favorite_count, Topic.apply_count)
        .order_by((Topic.view_count + Topic.favorite_count * 3 + Topic.apply_count * 5).desc())
        .limit(10).all()
    )
    hot_topics = [{"title": r[1], "view": r[2] or 0, "favorite": r[3] or 0, "apply": r[4] or 0} for r in rows]

    # 学科方向分布
    direction_rows = db.query(Topic.direction, func.count(Topic.id)).filter(Topic.status == 1).group_by(Topic.direction).all()
    directions = [{"name": d or "未分类", "value": c} for d, c in direction_rows]

    # 每日行为趋势（近 14 天）
    since = datetime.now() - timedelta(days=14)
    trend_rows = (
        db.query(func.date(BehaviorLog.create_time), BehaviorLog.action, func.count(BehaviorLog.id))
        .filter(BehaviorLog.create_time >= since)
        .group_by(func.date(BehaviorLog.create_time), BehaviorLog.action).all()
    )
    trend_map = defaultdict(lambda: {"view": 0, "favorite": 0, "apply": 0})
    for d, act, c in trend_rows:
        trend_map[str(d)][act] = c
    days = sorted(trend_map.keys())
    trend = {"days": days,
             "view": [trend_map[d]["view"] for d in days],
             "favorite": [trend_map[d]["favorite"] for d in days],
             "apply": [trend_map[d]["apply"] for d in days]}

    # 关键词云：根据 topic_keyword_rel 出现频次
    cloud_rows = (
        db.query(TopicKeyword.word, func.count(TopicKeywordRel.keyword_id))
        .join(TopicKeywordRel, TopicKeywordRel.keyword_id == TopicKeyword.id)
        .group_by(TopicKeyword.word).order_by(func.count(TopicKeywordRel.keyword_id).desc()).limit(30).all()
    )
    cloud = [{"name": w, "value": int(c)} for w, c in cloud_rows]

    # 漏斗：浏览/收藏/申请总数
    funnel = []
    for act, label in [("view", "浏览"), ("favorite", "收藏"), ("apply", "申请")]:
        n = db.query(func.count(BehaviorLog.id)).filter(BehaviorLog.action == act).scalar() or 0
        funnel.append({"name": label, "value": int(n)})

    return ok({"hotTopics": hot_topics, "directions": directions,
               "trend": trend, "cloud": cloud, "funnel": funnel})


# ---------------- 仪表盘（按角色） ----------------
@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    roles = get_user_roles(db, user.id)

    # 卡片基础
    def _admin():
        user_cnt = db.query(func.count(SysUser.id)).scalar() or 0
        topic_cnt = db.query(func.count(Topic.id)).scalar() or 0
        apply_cnt = db.query(func.count(Application.id)).scalar() or 0
        pending_audit = db.query(func.count(Topic.id)).filter(Topic.status == 0).scalar() or 0

        # 角色分布
        role_rows = (
            db.query(SysRole.role_name, func.count(SysUserRole.user_id))
            .join(SysUserRole, SysUserRole.role_id == SysRole.id)
            .group_by(SysRole.role_name).all()
        )
        role_dist = [{"name": r, "value": int(c)} for r, c in role_rows]

        # 选题状态分布
        status_map = {0: "待审核", 1: "已通过", 2: "已驳回", 3: "已撤销"}
        status_rows = db.query(Topic.status, func.count(Topic.id)).group_by(Topic.status).all()
        status_dist = [{"name": status_map.get(int(s), "其他"), "value": int(c)} for s, c in status_rows]

        # 每日新增选题（近 14 天）
        since = datetime.now() - timedelta(days=14)
        new_rows = (
            db.query(func.date(Topic.create_time), func.count(Topic.id))
            .filter(Topic.create_time >= since)
            .group_by(func.date(Topic.create_time)).all()
        )
        new_map = {str(d): int(c) for d, c in new_rows}
        days = [(datetime.now().date() - timedelta(days=i)).isoformat() for i in range(13, -1, -1)]
        new_topic = {"days": days, "values": [new_map.get(d, 0) for d in days]}

        # 热门关键词 Top10
        kw_rows = (
            db.query(TopicKeyword.word, func.count(TopicKeywordRel.keyword_id))
            .join(TopicKeywordRel, TopicKeywordRel.keyword_id == TopicKeyword.id)
            .group_by(TopicKeyword.word).order_by(func.count(TopicKeywordRel.keyword_id).desc()).limit(10).all()
        )
        hot_kw = [{"name": w, "value": int(c)} for w, c in kw_rows]

        # 行为漏斗
        funnel = []
        for act, label in [("view", "浏览"), ("favorite", "收藏"), ("apply", "申请")]:
            n = db.query(func.count(BehaviorLog.id)).filter(BehaviorLog.action == act).scalar() or 0
            funnel.append({"name": label, "value": int(n)})

        # 近30天活跃用户
        since30 = datetime.now() - timedelta(days=30)
        active_rows = (
            db.query(func.date(BehaviorLog.create_time), func.count(func.distinct(BehaviorLog.user_id)))
            .filter(BehaviorLog.create_time >= since30)
            .group_by(func.date(BehaviorLog.create_time)).all()
        )
        active_map = {str(d): int(c) for d, c in active_rows}
        days30 = [(datetime.now().date() - timedelta(days=i)).isoformat() for i in range(29, -1, -1)]
        active = {"days": days30, "values": [active_map.get(d, 0) for d in days30]}

        return {
            "role": "admin",
            "cards": [
                {"label": "用户总数", "value": user_cnt, "icon": "User", "color": "#1677ff"},
                {"label": "选题总数", "value": topic_cnt, "icon": "Document", "color": "#52c41a"},
                {"label": "申请总数", "value": apply_cnt, "icon": "Tickets", "color": "#13c2c2"},
                {"label": "待审选题", "value": pending_audit, "icon": "Clock", "color": "#f5222d"},
            ],
            "charts": {
                "roleDist": role_dist,
                "topicStatusDist": status_dist,
                "newTopicTrend": new_topic,
                "hotKeywords": hot_kw,
                "funnel": funnel,
                "activeUsers": active,
            },
        }

    def _teacher():
        base = db.query(Topic).filter(Topic.teacher_id == user.id)
        my_cnt = base.count()
        pending = base.filter(Topic.status == 0).count()
        passed = base.filter(Topic.status == 1).count()
        my_topic_ids = [t[0] for t in db.query(Topic.id).filter(Topic.teacher_id == user.id).all()]
        apply_cnt = 0
        if my_topic_ids:
            apply_cnt = db.query(func.count(Application.id)).filter(Application.topic_id.in_(my_topic_ids)).scalar() or 0

        status_map = {0: "待审核", 1: "已通过", 2: "已驳回", 3: "已撤销"}
        status_rows = base.with_entities(Topic.status, func.count(Topic.id)).group_by(Topic.status).all()
        status_dist = [{"name": status_map.get(int(s), "其他"), "value": int(c)} for s, c in status_rows]

        # 申请趋势
        since = datetime.now() - timedelta(days=14)
        days = [(datetime.now().date() - timedelta(days=i)).isoformat() for i in range(13, -1, -1)]
        apply_trend_map = {}
        if my_topic_ids:
            rows = (
                db.query(func.date(Application.create_time), func.count(Application.id))
                .filter(Application.topic_id.in_(my_topic_ids), Application.create_time >= since)
                .group_by(func.date(Application.create_time)).all()
            )
            apply_trend_map = {str(d): int(c) for d, c in rows}
        apply_trend = {"days": days, "values": [apply_trend_map.get(d, 0) for d in days]}

        # 申请来源方向
        direction_rows = []
        if my_topic_ids:
            direction_rows = (
                db.query(Topic.direction, func.count(Application.id))
                .join(Application, Application.topic_id == Topic.id)
                .filter(Topic.teacher_id == user.id)
                .group_by(Topic.direction).all()
            )
        directions = [{"name": d or "未分类", "value": int(c)} for d, c in direction_rows]

        # 我的关键词词云
        kw_rows = []
        if my_topic_ids:
            kw_rows = (
                db.query(TopicKeyword.word, func.count(TopicKeywordRel.keyword_id))
                .join(TopicKeywordRel, TopicKeywordRel.keyword_id == TopicKeyword.id)
                .filter(TopicKeywordRel.topic_id.in_(my_topic_ids))
                .group_by(TopicKeyword.word).all()
            )
        cloud = [{"name": w, "value": int(c)} for w, c in kw_rows]

        # 浏览/收藏 Top
        hot_rows = base.order_by((Topic.view_count + Topic.favorite_count * 3).desc()).limit(8).all()
        hot = [{"title": t.title, "view": t.view_count or 0, "favorite": t.favorite_count or 0} for t in hot_rows]

        return {
            "role": "teacher",
            "cards": [
                {"label": "我的选题", "value": my_cnt, "icon": "Document", "color": "#1677ff"},
                {"label": "审核中", "value": pending, "icon": "Clock", "color": "#13c2c2"},
                {"label": "已通过", "value": passed, "icon": "Check", "color": "#52c41a"},
                {"label": "申请数", "value": apply_cnt, "icon": "Tickets", "color": "#0958d9"},
            ],
            "charts": {
                "topicStatusDist": status_dist,
                "applyTrend": apply_trend,
                "directions": directions,
                "cloud": cloud,
                "hotTopics": hot,
            },
        }

    def _student():
        fav_cnt = db.query(func.count(Favorite.id)).filter(Favorite.user_id == user.id).scalar() or 0
        app_cnt = db.query(func.count(Application.id)).filter(Application.user_id == user.id).scalar() or 0
        rec_cnt = db.query(func.count(RecommendLog.id)).filter(RecommendLog.user_id == user.id).scalar() or 0
        interest_cnt = db.query(func.count(StudentInterest.id)).filter(StudentInterest.user_id == user.id).scalar() or 0

        # 兴趣雷达：取兴趣 keyword 权重
        rad = (
            db.query(TopicKeyword.word, StudentInterest.weight)
            .join(StudentInterest, StudentInterest.keyword_id == TopicKeyword.id)
            .filter(StudentInterest.user_id == user.id).limit(8).all()
        )
        radar = {"indicators": [{"name": w, "max": 1.2} for w, _ in rad],
                 "values": [float(v) for _, v in rad]}

        # 关键词云：兴趣+行为推断
        bk_rows = (
            db.query(TopicKeyword.word, func.count(TopicKeywordRel.topic_id))
            .join(TopicKeywordRel, TopicKeywordRel.keyword_id == TopicKeyword.id)
            .join(BehaviorLog, BehaviorLog.topic_id == TopicKeywordRel.topic_id)
            .filter(BehaviorLog.user_id == user.id)
            .group_by(TopicKeyword.word).order_by(func.count(TopicKeywordRel.topic_id).desc()).limit(20).all()
        )
        cloud = [{"name": w, "value": int(c)} for w, c in bk_rows]

        # 申请进度（状态分布）
        status_map = {0: "待审", 1: "通过", 2: "拒绝"}
        ap_rows = (
            db.query(Application.status, func.count(Application.id))
            .filter(Application.user_id == user.id).group_by(Application.status).all()
        )
        appl_dist = [{"name": status_map.get(int(s), "其他"), "value": int(c)} for s, c in ap_rows]

        # 最近浏览方向（近 30 天）
        since = datetime.now() - timedelta(days=30)
        dir_rows = (
            db.query(Topic.direction, func.count(BehaviorLog.id))
            .join(Topic, Topic.id == BehaviorLog.topic_id)
            .filter(BehaviorLog.user_id == user.id, BehaviorLog.create_time >= since,
                    BehaviorLog.action == "view")
            .group_by(Topic.direction).all()
        )
        directions = [{"name": d or "未分类", "value": int(c)} for d, c in dir_rows]

        # 推荐命中率：推荐过的选题里被收藏/申请的占比
        rec_topics = [r[0] for r in db.query(RecommendLog.topic_id).filter(RecommendLog.user_id == user.id).all()]
        hits = 0
        if rec_topics:
            hits = (
                db.query(func.count(func.distinct(Favorite.topic_id)))
                .filter(Favorite.user_id == user.id, Favorite.topic_id.in_(rec_topics)).scalar() or 0
            )
        hit_rate = round(hits / len(rec_topics) * 100, 2) if rec_topics else 0
        hit_gauge = {"rate": hit_rate, "total": len(rec_topics), "hit": hits}

        return {
            "role": "student",
            "cards": [
                {"label": "推荐选题", "value": rec_cnt, "icon": "MagicStick", "color": "#1677ff"},
                {"label": "我的收藏", "value": fav_cnt, "icon": "Star", "color": "#13c2c2"},
                {"label": "我的申请", "value": app_cnt, "icon": "Tickets", "color": "#52c41a"},
                {"label": "兴趣标签", "value": interest_cnt, "icon": "PriceTag", "color": "#0958d9"},
            ],
            "charts": {
                "radar": radar,
                "cloud": cloud,
                "applicationDist": appl_dist,
                "directions": directions,
                "hitGauge": hit_gauge,
            },
        }

    if "admin" in roles: return ok(_admin())
    if "teacher" in roles: return ok(_teacher())
    return ok(_student())
