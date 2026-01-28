from fastapi import FastAPI, status, Form, Response, Cookie
from fastapi.staticfiles import StaticFiles
import uvicorn
import random
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse, RedirectResponse, JSONResponse

from starlette.status import HTTP_303_SEE_OTHER

from fastapi.exceptions import HTTPException
from typing import Union
import requests
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request
from fastapi.templating import Jinja2Templates
from pydantic import HttpUrl
from sqlalchemy.orm import Session

from my import crud, schemas
from my.database import engine, Base, SessionLocal
from my.schemas import CreateUser
from my.models import User, Exercise

from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta

app = FastAPI(
    title='FastAPI 答题系统',
    description='FastAPI 答题系统，',
    version='1.0',
    docs_url='/docs',
    redocs_url='/redocs',
)

app.mount(path='/static', app=StaticFiles(directory='./static'), name='static')
# templates = Jinja2Templates(directory='templates')
templates = Jinja2Templates(directory='./static/dist')

Base.metadata.create_all(bind=engine)


@app.exception_handler(HTTPException)  # 重写HTTPException异常处理
async def http_exception_handler(request, exc):
    return PlainTextResponse(str(exc.detail), status_code=exc.status_code)


@app.exception_handler(RequestValidationError)  # 重写RequestValidationError异常处理
async def validation_exception_handler(request, exc):
    return PlainTextResponse(str(exc), status_code=400)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home(req: Request, ):
    return templates.TemplateResponse("index.html", context={"request": req})



SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


class Token(BaseModel):
    access_token: str
    token_type: str


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# oauth2_schema = OAuth2PasswordBearer(tokenUrl="/jwt/token")


@app.post("/create_user", response_model=schemas.ReadUser)  # 创建用户接口
def create_user(user: schemas.CreateUser, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_name(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="User already registered")
    user.password = pwd_context.hash(user.password)
    return crud.create_user(db=db, user=user)
@app.post("/create_exercise",)  # 创建习题接口
def createExercise(req: Request,exercise: schemas.CreateExercise, db: Session = Depends(get_db)):
    #图片处理逻辑

    return crud.create_exercise(db=db, exercise=exercise)

def verity_password(plain_password, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


def created_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(claims=to_encode, key=SECRET_KEY, algorithm=ALGORITHM)
    return encode_jwt


async def jwt_get_current_user(token: str, db: Session = Depends(get_db)):  # 校验TOKEN（学生）
    credentials_exception = HTTPException(status.HTTP_401_UNAUTHORIZED,
                                          detail="Could not validate credentials",
                                          headers={"WWW-Authenticate": "bearer"}, )
    try:
        payload = jwt.decode(token=token, key=SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = crud.get_user_by_name(db=db, username=username)
    if user is None:
        raise credentials_exception
    return user


@app.post("/api/token")  # 生产TOKEN并返回（学生）
async def login_for_access_token(form_data: schemas.LoginUser,
                                 db: Session = Depends(get_db), ):
    user_db = crud.get_user_by_name(db=db, username=form_data.username)
    if not user_db:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username",
                            headers={"WWW-Authenticate": "bearer"}, )

    if not verity_password(plain_password=form_data.password, hashed_password=user_db.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username or password",
                            headers={"WWW-Authenticate": "bearer"}, )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = created_access_token(
        data={"sub": user_db.username}, expires_delta=access_token_expires)
    user = vars(user_db)
    user.pop("password")
    user['token'] = access_token
    return user

async def jwt_get_current_teacheruser(token: str, db: Session = Depends(get_db)):  # 校验TOKEN(教师)
    credentials_exception = HTTPException(status.HTTP_401_UNAUTHORIZED,
                                          detail="Could not validate credentials",
                                          headers={"WWW-Authenticate": "bearer"}, )
    try:
        payload = jwt.decode(token=token, key=SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = crud.get_user_by_teachername(db=db, username=username)
    if user is None:
        raise credentials_exception
    return user


@app.post("/api/teachertoken")  # 生产TOKEN并返回（教师）
async def login_for_access_token(form_data: schemas.LoginUser,
                                 db: Session = Depends(get_db), ):
    user_db = crud.get_user_by_teachername(db=db, username=form_data.username)
    if not user_db:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username",
                            headers={"WWW-Authenticate": "bearer"}, )

    if not verity_password(plain_password=form_data.password, hashed_password=user_db.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username or password",
                            headers={"WWW-Authenticate": "bearer"}, )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = created_access_token(
        data={"sub": user_db.username}, expires_delta=access_token_expires)
    user = vars(user_db)
    user.pop("password")
    user['token'] = access_token
    return user


@app.post("/api/rePassword")  # 修改密码
async def jwt_read_users_me(req: Request, form_data: schemas.reUserPassword, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    user = await jwt_get_current_user(token=access_token, db=db)

    if form_data.username != user.username or verity_password(plain_password=form_data.password,
                                                              hashed_password=user.password) == False:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username or password",
                            headers={"WWW-Authenticate": "bearer"}, )
    newpassword = pwd_context.hash(form_data.newPassword)
    crud.cheange_user_password(db=db, username=form_data.username, newpassword=newpassword)
    return


subject = '科学'
semester = 2  # 学期


"""@app.get("/api/exercise")  # 获取习题
async def jwt_read_users_me(req: Request, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    user = await jwt_get_current_user(token=access_token, db=db)
    user_count = crud.get_user_count_by_userid(db=db, userID=user.id, subject=subject, grade=user.grade,
                                               semester=semester)
    exercise = crud.get_exercise_by_finished(db, finished=user_count.finished, subject=subject, grade=user.grade)
    return exercise"""


@app.post("/api/doExercise")  # 顺序获取习题
async def do_exercise(req: Request, form_data: schemas.doexercise, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    user = await jwt_get_current_user(token=access_token, db=db)
    standard = 1
    if form_data.exerciseID == 0:
        usercount = crud.get_user_count_by_userid(db=db, userID=user.id, subject=form_data.subject, grade=user.grade,
                                          semester=semester,standard=standard)
        exercise = crud.get_exercise_by_finished(db, finished=usercount.finished, subject=form_data.subject, grade=user.grade,
                                                 semester=semester,standard=standard)
        return exercise
    else:
        if form_data.answer:
            usercount = crud.cheange_user_true(db=db, exercise_id=form_data.exerciseID, userID=user.id,
                                       subject=form_data.subject, grade=user.grade, semester=semester,standard=standard)
            exercise = crud.get_exercise_by_finished(db, finished=usercount.finished, subject=form_data.subject, grade=user.grade,
                                                     semester=semester,standard=standard)
            return exercise
        if not form_data.answer:
            usercount = crud.cheange_user_flase(db=db, exercise_id=form_data.exerciseID, userID=user.id,
                                        subject=form_data.subject, grade=user.grade, semester=semester,standard=standard)
            exercise = crud.get_exercise_by_finished(db, finished=usercount.finished, subject=form_data.subject, grade=user.grade,
                                                     semester=semester,standard=standard)
            return exercise


@app.post("/api/WrongExercise")  # 获取错题
async def stu(req: Request, form_data: schemas.WrongExercise, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    user = await jwt_get_current_user(token=access_token, db=db)
    i = crud.get_user_data_by_userid(db=db, userID=user.id, grade=user.grade, semester=semester, subject=form_data.subject,
                                     serialnumber=form_data.SerialNumber)
    exercise = crud.get_exercise_by_id(db=db, id=i.exerciseID)
    return exercise


@app.post("/api/LevelExercise")  # 等级答题
async def stu(req: Request, form_data: schemas.LevelExercise, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    standard = 1
    user = await jwt_get_current_user(token=access_token, db=db)
    if not form_data.answer:
        crud.add_user_data(db=db, userID=user.id, exercise_id=form_data.exerciseID, subject=form_data.subject,
                           grade=user.grade, semester=semester)
    exercise = crud.get_exercise_by_level(db=db, subject=form_data.subject, grade=user.grade, semester=semester,
                                          level=form_data.level,standard=standard)

    return exercise
@app.post("/api/mobileExercise")  # 移动端顺序获取习题
async def do_exercise(req: Request, form_data: schemas.doexercise, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    user = await jwt_get_current_user(token=access_token, db=db)
    standard = 1
    if form_data.exerciseID == 0:
        usercount = crud.get_user_count_by_userid(db=db, userID=user.id, subject=form_data.subject, grade=user.grade,
                                          semester=semester,standard=form_data.standard)
        exercise = crud.get_exercise_by_finished(db, finished=usercount.finished, subject=form_data.subject, grade=user.grade,
                                                 semester=semester,standard=form_data.standard)
        return {'exercise': exercise,'usercount': usercount}
    else:
        if form_data.answer:
            usercount = crud.cheange_user_true(db=db, exercise_id=form_data.exerciseID, userID=user.id,
                                       subject=form_data.subject, grade=user.grade, semester=semester,standard=form_data.standard)
            exercise = crud.get_exercise_by_finished(db, finished=usercount.finished, subject=form_data.subject, grade=user.grade,
                                                     semester=semester,standard=form_data.standard)
            return {'exercise':exercise,'usercount':usercount}
        if not form_data.answer:
            usercount = crud.mobile_cheange_user_flase(db=db, exercise_id=form_data.exerciseID, userID=user.id,
                                        subject=form_data.subject, grade=user.grade, semester=semester,standard=form_data.standard)
            exercise = crud.get_exercise_by_finished(db, finished=usercount.finished, subject=form_data.subject, grade=user.grade,
                                                     semester=semester,standard=form_data.standard)
            return {'exercise': exercise,'usercount': usercount}

@app.post("/api/mobileWrongExercise")  # 移动端获取错题
async def stu(req: Request, form_data: schemas.WrongExercise, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    user = await jwt_get_current_user(token=access_token, db=db)
    exercise = crud.get_exercise_by_id(db=db, id=form_data.SerialNumber)
    return {'exercise': exercise}

@app.post("/api/mobileLevelExercise")  # 移动端等级答题
async def stu(req: Request, form_data: schemas.LevelExercise, db: Session = Depends(get_db)):
    access_token = req.headers.get('Authorization')
    user = await jwt_get_current_user(token=access_token, db=db)
    exercise = crud.get_exercise_by_level(db=db, subject=form_data.subject, grade=user.grade, semester=semester,standard=form_data.standard,
                                          level=form_data.level)
    return {'exercise': exercise}

@app.get("/api/teaExercise")  # 增加答案GET接口
async def jwt_read_exercise(db: Session = Depends(get_db)):
    exercise = crud.tea_get_exercise_by_id(db)
    return exercise


@app.post("/api/addExeAns")  # 增加答案POST接口
async def tea(req: Request, form_data: schemas.addExerciseAns, db: Session = Depends(get_db)):
    crud.add_exercise_answer(db=db, exercise_true_answer=form_data.answer, exercise_id=form_data.exerciseID,
                             analyze=form_data.analyze)
    exercise = crud.tea_get_exercise_by_id(db)
    return exercise


"""@app.post("/jwt/token")#生产TOKEN并存储在COOKIE中
async def login_for_access_token(response: Response, form_data: OAuth2PasswordRequestForm = Depends(),
                                 db: Session = Depends(get_db),):
    user_db = crud.get_user_by_name(db=db, username=form_data.username)
    if not user_db:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username",
                            headers={"WWW-Authenticate": "bearer"}, )

    if verity_password(plain_password=form_data.password, hashed_password=user_db.password) == False:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username or password",
                            headers={"WWW-Authenticate": "bearer"}, )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = created_access_token(
        data={"sub": user_db.username}, expires_delta=access_token_expires)
    #response.set_cookie("access_token", access_token,expires=3600,domain='127.0.0.1',path='/')
    response = RedirectResponse(url="/users",status_code=302)
    response.set_cookie("access_token",access_token,expires=3600,domain='192.168.2.253',path='/')
    return response


@app.get("/login")  # 登陆页面
async def users(req: Request, ):
    return templates.TemplateResponse("login.html", context={"request": req})

@app.get("/users")#答题页面
async def jwt_read_users_me(req: Request,access_token: str = Cookie(default=None), db: Session = Depends(get_db)):
    access_token=access_token
    user=await jwt_get_current_user(token=access_token, db=db)
    user_info= {"id":user.id,"name":user.username,"real_name":user.real_name,"finished":user.finished,"score":user.score}
    i = user.finished
    exercise = crud.get_exercise_by_id(db, id=i)
    exercise_info=vars(exercise)
    temp = templates.TemplateResponse("index.html",
                                      context={"request": req, 'user_info': user_info, 'exercise_info': exercise_info})
    return temp

@app.post("/do")
async def stu(req: Request, db: Session = Depends(get_db),user_id=Form(...),exercise_question=Form(...),exercise_id=Form(...),true_answer=Form(...),user_answer=Form(...),access_token: str = Cookie(default=None)):
    access_token = access_token
    user=await jwt_get_current_user(token=access_token, db=db)
    if user_answer==true_answer:
        crud.cheange_user_true(db=db,exercise_id=exercise_id,user_id=user_id)
        response = RedirectResponse(url="/users", status_code=302)
        return response
    if user_answer!=true_answer:
        crud.cheange_user_flase(db=db, exercise_id=exercise_id, user_id=user_id)
        info = {"question": exercise_question,
                "true_answer": true_answer,"content":"您答错了"}
        temp = templates.TemplateResponse("wrong.html", context={"request": req, "info": info})
        return temp"""

if __name__ == "__main__":
    uvicorn.run('main:app', host='0.0.0.0', port=8880, reload=True, debug=True, workers=8)
