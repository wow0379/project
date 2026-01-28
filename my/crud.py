import random

from sqlalchemy.orm import Session
from sqlalchemy import and_
from sqlalchemy import desc

from my import models, schemas
def create_user(db: Session, user: schemas.CreateUser)  :  # 创建用户接口
    db_user = models.User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def cheange_user_password(db: Session, username: str ,newpassword :str)  :  # 用户修改密码
    db_user =db.query(models.User).filter(models.User.username == username).first()
    db_user.password =newpassword
    db.commit()


def get_user_by_name(db: Session, username: str):
     return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_teachername(db: Session, username: str):
    return db.query(models.Teacher).filter(models.Teacher.username == username).first()

def get_exercise_by_true_answer(db: Session, ):
    return db.query(models.Exercise).filter(models.Exercise.true_answer == None).first()


def get_exercise_by_id(db: Session, id: int):
    return db.query(models.Exercise).filter(models.Exercise.id == id).first()

def get_exercise_by_finished(db: Session, finished: int ,subject :str ,grade :str,semester:int,standard:int):
    return db.query(models.Exercise).filter(and_(models.Exercise.grade == grade ,
                                                 models.Exercise.subject==subject,
                                                 models.Exercise.semester==semester,
                                                 models.Exercise.standard==standard,
                                                 )).order_by('id').all()[finished]

def get_user_count_by_userid(db: Session ,userID :int ,subject :str ,grade :str,semester:int,standard:int):
    user_count = db.query(models.User_Count).filter(and_(models.User_Count.userID==userID ,
                                                         models.User_Count.grade == grade,
                                                         models.User_Count.subject == subject,
                                                         models.User_Count.semester==semester,
                                                         models.User_Count.standard==standard)).first()
    if user_count:
        return user_count
    else:
        db.add(models.User_Count(userID=userID, subject=subject ,grade=grade ,semester=semester,finished=0 ,score=0, standard=standard))
        db.commit()
        return db.query(models.User_Count).filter(and_(models.User_Count.userID==userID ,
                                                       models.User_Count.grade == grade,
                                                       models.User_Count.subject == subject,
                                                       models.User_Count.semester==semester,
                                                       models.User_Count.standard==standard)).first()

def get_user_data_by_userid(db :Session ,userID :int ,subject :str ,semester:int,grade :str ,serialnumber :int):
     return db.query(models.User_data).filter(and_(models.User_data.userID==userID ,
                                                   models.User_data.grade == grade,
                                                   models.User_data.semester==semester,
                                                   models.User_data.subject == subject)).all()[serialnumber]


def get_exercise_by_level(db :Session ,subject :str ,grade :str, semester:int,level :int,standard:int):
     i = db.query(models.Exercise).filter(and_(models.Exercise.grade == grade ,
                                                  models.Exercise.subject==subject ,
                                                  models.Exercise.semester==semester,
                                                  models.Exercise.standard==standard,
                                                  models.Exercise.level <(level+2),
                                                  models.Exercise.level >(level-2))).all()

     a = random.randint(0,len(i)-1)
     return i[a]

def add_user_data(db: Session, exercise_id: int, userID: str, subject: str, grade: str,semester: int):
    db.add(models.User_data(userID=userID, exerciseID=exercise_id,subject=subject,grade=grade,semester=semester))
    db.commit()
    return

def tea_get_exercise_by_id(db: Session):
    db_user = db.query(models.User).filter(models.User.id == 1).all()[0]
    # print(db_user)
    #rows = db_user.fetchone()
    #db_user =(db.execute('SELECT * FROM user WHERE id=1'))
    new_user_finished = db_user.finished + 1
    db_user.finished = new_user_finished
    db.commit()
    return db.query(models.Exercise).filter(models.Exercise.id == new_user_finished).first()


def cheange_user_true(db: Session, exercise_id: int, userID: str, subject: str, grade: str,semester:int,standard:int):  # 用户答对修改分数数据,网页端手机端共用
    # 修改习题分数数据
    db_exercise = db.query(models.Exercise).filter(models.Exercise.id == exercise_id).first()
    #new_exercise_count = db_exercise.count + 1
    #db_exercise.count = new_exercise_count
    db_exercise.count += 1
    # 修改用户分数数据
    user_count = db.query(models.User_Count).filter(
        and_(models.User_Count.userID == userID,
             models.User_Count.grade == grade,
             models.User_Count.semester == semester,
             models.User_Count.subject == subject,
             models.User_Count.standard==standard)).first()
    user_count.finished += 1
    user_count.score += 1

    db.commit()
    return user_count


def cheange_user_flase(db: Session, exercise_id: int, userID: str, subject: str, grade: str,
                       semester: int,standard:int):  # 用户答错修改分数数据 网页端（错题数据写入服务器数据库）
    # 修改习题分数数据
    db_exercise = db.query(models.Exercise).filter(models.Exercise.id == exercise_id).first()
    #new_exercise_count = db_exercise.count + 1
    #db_exercise.count = new_exercise_count
    db_exercise.count += 1
    #new_exercise_false_count = db_exercise.false_count + 1
    #db_exercise.false_count = new_exercise_false_count
    db_exercise.false_count += 1
    # 修改用户分数数据
    user_count = db.query(models.User_Count).filter(
        and_(models.User_Count.userID == userID,
             models.User_Count.grade == grade,
             models.User_Count.semester == semester,
             models.User_Count.subject == subject,
             models.User_Count.standard==standard)).first()
    #new_user_finished = user_count.finished + 1
    user_count.finished += 1 #= new_user_finished
    # 增加错题数据
    db.add(models.User_data(userID=userID, exerciseID=exercise_id,subject=subject,grade=grade,semester=semester))
    db.commit()
    return user_count

def mobile_cheange_user_flase(db: Session, exercise_id: int, userID: str, subject: str, grade: str,
                       semester: int,standard:int):  # 用户答错修改分数数据  移动端（错题数据不写入服务器数据库写入手机数据库）
    # 修改习题分数数据
    db_exercise = db.query(models.Exercise).filter(models.Exercise.id == exercise_id).first()
    db_exercise.count += 1
    db_exercise.false_count += 1
    # 修改用户分数数据
    user_count = db.query(models.User_Count).filter(
        and_(models.User_Count.userID == userID,
             models.User_Count.grade == grade,
             models.User_Count.semester == semester,
             models.User_Count.subject == subject,
             models.User_Count.standard == standard)).first()
    #new_user_finished = user_count.finished + 1
    user_count.finished += 1
    db.commit()
    return user_count





def add_exercise_answer(db: Session, exercise_id: int, exercise_true_answer: str, analyze: str):  # 增加习题正确答案
    db_exercise = db.query(models.Exercise).filter(models.Exercise.id == exercise_id).first()
    db_exercise.true_answer = exercise_true_answer
    db_exercise.analyze = analyze
    db.commit()


def create_exercise(db: Session, exercise: schemas.CreateExercise):
    db_exercise = models.Exercise(**exercise.dict())
    db.add(db_exercise)
    db.commit()
    db.refresh(db_exercise)
    return db_exercise


"""def get_data(db: Session, city: str = None, skip: int = 0, limit: int = 10):
    if city:
        return db.query(models.Data).filter(models.Data.city.has(province=city))  # 外键关联查询，这里不是像Django ORM那样Data.city.province
    return db.query(models.Data).offset(skip).limit(limit).all()


def create_city_data(db: Session, data: schemas.CreateData, city_id: int):
    db_data = models.Data(**data.dict(), city_id=city_id)
    db.add(db_data)
    db.commit()
    db.refresh(db_data)
    return db_dat
"""