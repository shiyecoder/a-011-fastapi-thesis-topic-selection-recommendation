"""智能推荐算法：内容相似度 + 协同过滤 加权融合"""
from collections import defaultdict
from sqlalchemy.orm import Session
from models import (
    Topic, TopicKeywordRel, StudentInterest, BehaviorLog, RecommendLog,
    TopicKeyword,
)


def _topic_keywords(db: Session):
    """返回 {topic_id: set(keyword_id)}"""
    res = defaultdict(set)
    for tid, kid in db.query(TopicKeywordRel.topic_id, TopicKeywordRel.keyword_id).all():
        res[tid].add(kid)
    return res


def _user_keywords_from_interest(db: Session, user_id: int):
    """学生显式兴趣 {keyword_id: weight}"""
    res = {}
    for kid, w in db.query(StudentInterest.keyword_id, StudentInterest.weight).filter(
        StudentInterest.user_id == user_id
    ).all():
        res[kid] = res.get(kid, 0) + (w or 1.0)
    return res


def _user_keywords_from_behavior(db: Session, user_id: int, topic_kws):
    """从行为反推关键词权重：view 0.2 / favorite 0.5 / apply 1.0"""
    w_map = {"view": 0.2, "favorite": 0.5, "apply": 1.0}
    res = defaultdict(float)
    for tid, action in db.query(BehaviorLog.topic_id, BehaviorLog.action).filter(
        BehaviorLog.user_id == user_id
    ).all():
        for kid in topic_kws.get(tid, set()):
            res[kid] += w_map.get(action, 0.1)
    return res


def _cosine_like(user_kw: dict, t_kws: set) -> float:
    """简化余弦：交集权重和 / sqrt(用户权重平方和) / sqrt(关键词数)"""
    if not user_kw or not t_kws:
        return 0.0
    inter = sum(user_kw.get(k, 0) for k in t_kws)
    u_norm = (sum(v * v for v in user_kw.values())) ** 0.5
    t_norm = len(t_kws) ** 0.5
    if u_norm == 0 or t_norm == 0:
        return 0.0
    return float(inter / (u_norm * t_norm))


def _cf_score(db: Session, user_id: int):
    """协同过滤：找出与当前用户行为相似学生，并取其偏好选题"""
    my_topics = set(
        t for (t,) in db.query(BehaviorLog.topic_id)
        .filter(BehaviorLog.user_id == user_id).all()
    )
    if not my_topics:
        return {}
    # 其他用户与我的共选数量
    sim = defaultdict(int)
    other_topics = defaultdict(set)
    for uid, tid in db.query(BehaviorLog.user_id, BehaviorLog.topic_id).all():
        if uid == user_id:
            continue
        other_topics[uid].add(tid)
        if tid in my_topics:
            sim[uid] += 1
    res = defaultdict(float)
    for uid, s in sim.items():
        if s <= 0:
            continue
        weight = s / (len(my_topics) + len(other_topics[uid]) - s + 1)
        for t in other_topics[uid] - my_topics:
            res[t] += weight
    # 归一化
    if res:
        mx = max(res.values())
        if mx > 0:
            for k in res:
                res[k] = res[k] / mx
    return dict(res)


def recommend_for_user(db: Session, user_id: int, top_n: int = 10):
    """主入口：返回 [(topic, score, reason)]"""
    topic_kws = _topic_keywords(db)
    user_kw = _user_keywords_from_interest(db, user_id)
    behav_kw = _user_keywords_from_behavior(db, user_id, topic_kws)
    for k, v in behav_kw.items():
        user_kw[k] = user_kw.get(k, 0) + v

    cf = _cf_score(db, user_id)

    # 仅推荐审核通过的选题
    topics = db.query(Topic).filter(Topic.status == 1).all()
    kw_name = {k.id: k.word for k in db.query(TopicKeyword).all()}

    scored = []
    for t in topics:
        cs = _cosine_like(user_kw, topic_kws.get(t.id, set()))
        cv = cf.get(t.id, 0.0)
        score = 0.6 * cs + 0.4 * cv
        if score <= 0:
            continue
        # 推荐理由
        matched = [kw_name[k] for k in topic_kws.get(t.id, set()) if k in user_kw]
        reason_parts = []
        if matched:
            reason_parts.append("匹配关键词：" + "/".join(matched[:5]))
        if cv > 0:
            reason_parts.append("相似同学也选择了该选题")
        reason = "；".join(reason_parts) or "热度推荐"
        scored.append((t, round(float(score), 4), reason))

    scored.sort(key=lambda x: x[1], reverse=True)
    top = scored[:top_n]

    # 落库（去重最新一条即可）
    for t, s, r in top:
        log = RecommendLog(user_id=user_id, topic_id=t.id, score=s, reason=r)
        db.add(log)
    db.commit()
    return top
