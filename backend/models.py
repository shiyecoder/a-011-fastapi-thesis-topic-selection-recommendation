"""ORM 模型定义"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, Float, SmallInteger, Date
from database import Base


class SysUser(Base):
    __tablename__ = "sys_user"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    real_name = Column(String(50))
    email = Column(String(100))
    phone = Column(String(20))
    gender = Column(SmallInteger, default=0)
    avatar = Column(String(255))
    status = Column(SmallInteger, default=1)
    remark = Column(String(255))
    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class SysRole(Base):
    __tablename__ = "sys_role"
    id = Column(Integer, primary_key=True)
    role_code = Column(String(50), unique=True, nullable=False)
    role_name = Column(String(50), nullable=False)
    remark = Column(String(255))
    create_time = Column(DateTime, default=datetime.now)


class SysMenu(Base):
    __tablename__ = "sys_menu"
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, default=0)
    menu_name = Column(String(50), nullable=False)
    menu_type = Column(SmallInteger, default=1)
    path = Column(String(200))
    component = Column(String(200))
    icon = Column(String(50))
    perms = Column(String(100))
    sort_no = Column(Integer, default=0)
    hidden = Column(SmallInteger, default=0)
    create_time = Column(DateTime, default=datetime.now)


class SysUserRole(Base):
    __tablename__ = "sys_user_role"
    user_id = Column(Integer, primary_key=True)
    role_id = Column(Integer, primary_key=True)


class SysRoleMenu(Base):
    __tablename__ = "sys_role_menu"
    role_id = Column(Integer, primary_key=True)
    menu_id = Column(Integer, primary_key=True)


class TopicCategory(Base):
    __tablename__ = "topic_category"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(255))
    create_time = Column(DateTime, default=datetime.now)


class TopicKeyword(Base):
    __tablename__ = "topic_keyword"
    id = Column(Integer, primary_key=True)
    word = Column(String(50), unique=True, nullable=False)
    create_time = Column(DateTime, default=datetime.now)


class Topic(Base):
    __tablename__ = "topic"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    category_id = Column(Integer)
    teacher_id = Column(Integer)
    direction = Column(String(100))
    difficulty = Column(SmallInteger)
    description = Column(Text)
    required_skill = Column(String(255))
    cover = Column(String(255))
    quota = Column(Integer, default=1)
    status = Column(SmallInteger, default=0)
    reject_reason = Column(String(255))
    view_count = Column(Integer, default=0)
    favorite_count = Column(Integer, default=0)
    apply_count = Column(Integer, default=0)
    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class TopicKeywordRel(Base):
    __tablename__ = "topic_keyword_rel"
    topic_id = Column(Integer, primary_key=True)
    keyword_id = Column(Integer, primary_key=True)


class StudentProfile(Base):
    __tablename__ = "student_profile"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True, nullable=False)
    student_no = Column(String(50))
    major = Column(String(100))
    grade = Column(String(10))
    bio = Column(String(500))
    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class StudentInterest(Base):
    __tablename__ = "student_interest"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    keyword_id = Column(Integer, nullable=False)
    weight = Column(Float, default=1.0)
    create_time = Column(DateTime, default=datetime.now)


class StudentCourse(Base):
    __tablename__ = "student_course"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    course_name = Column(String(100), nullable=False)
    score = Column(Float)
    semester = Column(String(20))
    create_time = Column(DateTime, default=datetime.now)


class StudentLiterature(Base):
    __tablename__ = "student_literature"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    direction = Column(String(100))
    read_date = Column(Date)
    create_time = Column(DateTime, default=datetime.now)


class BehaviorLog(Base):
    __tablename__ = "behavior_log"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    topic_id = Column(Integer, nullable=False)
    action = Column(String(20), nullable=False)
    create_time = Column(DateTime, default=datetime.now)


class Favorite(Base):
    __tablename__ = "favorite"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    topic_id = Column(Integer, nullable=False)
    create_time = Column(DateTime, default=datetime.now)


class Application(Base):
    __tablename__ = "application"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    topic_id = Column(Integer, nullable=False)
    reason = Column(String(500))
    status = Column(SmallInteger, default=0)
    reply = Column(String(500))
    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class RecommendLog(Base):
    __tablename__ = "recommend_log"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    topic_id = Column(Integer, nullable=False)
    score = Column(Float)
    reason = Column(String(500))
    create_time = Column(DateTime, default=datetime.now)
