
from sqlalchemy import Column, String, Integer, BigInteger, Date, DateTime, ForeignKey, func,BLOB,BOOLEAN
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = 'user'  # 用户表

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=False, nullable=False, comment='用户名')
    real_name = Column(String(100), unique=False, nullable=True, comment='姓名')
    password = Column(String(100), nullable=True, comment='密码')

    area = Column(String,nullable=True, comment='地区')
    school = Column(String,nullable=True, comment='单位')
    grade = Column(Integer,nullable=True, comment='年级')
    _class = Column(Integer, nullable=True, comment='班级')
    subjects = Column(Integer, nullable=True, comment='科目')
    teacher_id = Column(Integer,nullable=True, comment='老师ID')

    finished = Column(Integer, default=1, comment='完成数')
    score = Column(Integer, default=1, comment='成绩')
    level = Column(Integer, nullable=True, comment='等级')

    reserve = Column(String, nullable=True, comment='保留备用')


    __mapper_args__ = {"order_by": id}  # 默认是正序，倒序加上.desc()方法

class User_Count(Base):
    __tablename__ = 'user_count'  # 用户数据表

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userID = Column(String(100), unique=False, nullable=False, comment='用户名,关联user表ID')
    grade = Column(Integer, nullable=True, comment='年级，关联exercise表grade')
    subject = Column(String, nullable=True, comment='科目,，关联exercise表subject')
    semester = Column(Integer, nullable=True, comment='学期')
    standard = Column(Integer, nullable=True, comment='是否标准答案')


    finished = Column(Integer, default=1, comment='完成数')
    score = Column(Integer, default=1, comment='成绩')
    level = Column(Integer, nullable=True, comment='等级')

    reserve = Column(String, nullable=True, comment='保留备用')

class User_data(Base):
    __tablename__ = 'user_data'  # 用户错题表

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userID = Column(Integer, nullable=False, comment='用户ID，关联user表ID')
    exerciseID = Column(Integer, nullable=False, comment='错题ID，关联exercise表ID')
    grade = Column(String, nullable=False, comment='年级')
    subject = Column(String, nullable=False, comment='科目')
    semester = Column(Integer, nullable=True, comment='学期')
    reserve = Column(String, nullable=True, comment='保留备用')

    created_at = Column(DateTime, server_default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment='更新时间')

    __mapper_args__ = {"order_by": id.desc()}  # 默认是正序，倒序加上.desc()方法


class Exercise(Base):
    __tablename__ = 'exercise'# 习题表

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    question = Column(String,nullable=False ,comment='题目')
    answer = Column(String,nullable=True ,comment='答案1')
    true_answer = Column(String, nullable=True, comment='正确答案')
    analyze = Column(String, nullable=True, comment='解析')
    ana_img = Column(String, nullable=True, comment='解析图片')
    ana_video = Column(String, nullable=True, comment='解析视频')

    count = Column(Integer, nullable=True, comment='做题次数')
    false_count = Column(Integer, nullable=True, comment='错误次数')
    level=Column(Integer, nullable=True, comment='等级')

    subject=Column(String, nullable=True, comment='科目')
    version=Column(String, nullable=True, comment='版本')
    grade = Column(Integer,nullable=True, comment='年级')
    semester = Column(Integer, nullable=True, comment='学期')
    standard = Column(Integer, nullable=True, comment='是否标准答案')
    phase = Column(Integer, nullable=True, comment='阶段')
    keyword=Column(String, nullable=True, comment='关键词')

    reserve=Column(String,nullable=True, comment='保留备用')



    __mapper_args__ = {"order_by": false_count}  # 按错误次数降序排列

class Teacher(Base):
    __tablename__ = 'teacher'  # 用户表

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=False, nullable=False, comment='用户名')
    real_name = Column(String(100), unique=False, nullable=True, comment='姓名')
    password = Column(String(100), nullable=True, comment='密码')

    area = Column(String,nullable=True, comment='地区')
    school = Column(String,nullable=True, comment='单位')
    grade = Column(Integer,nullable=True, comment='年级')
    subject = Column(Integer, nullable=True, comment=' 科目')
    semester = Column(Integer, nullable=True, comment='学期')
    standard = Column(Integer, nullable=True, comment='是否标准答案')


    finished = Column(Integer, default=1, comment='完成数')

    reserve = Column(String, nullable=True, comment='保留备用')


class AExercise(Exercise):
    pass
"""SQLAlchemy的基本操作大全 
    http://www.taodudu.cc/news/show-175725.html

Python3+SQLAlchemy+Sqlite3实现ORM教程 
    https://www.cnblogs.com/jiangxiaobo/p/12350561.html

SQLAlchemy基础知识 Autoflush和Autocommit
    https://zhuanlan.zhihu.com/p/48994990 """