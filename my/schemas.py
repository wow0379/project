from datetime import date as date_
from datetime import datetime

from pydantic import BaseModel

class LoginUser(BaseModel):
    username: str
    password: str

class reUserPassword(LoginUser):
    newPassword:str

class doexercise(BaseModel):
    subject: str
    answer: bool
    exerciseID: int
    standard: int

class WrongExercise(BaseModel):
    subject: str
    SerialNumber: int
    standard: int
class LevelExercise(BaseModel):
    subject: str
    level: int
    exerciseID: int
    answer: bool
    standard: int

class addExerciseAns(BaseModel):
    answer: str
    exerciseID: int
    analyze: str


class CreateUser(BaseModel):

    username: str
    real_name: str
    password: str
    school: str = "铁村小学"
    grade: str = 51

    class Config:
        orm_mode = True


class User(CreateUser):
    finished: int = 1
    score: int = 0
    wrong: str = None

    class Config:
        orm_mode = True


class ReadUser(BaseModel):
    username: str
    real_name: str
    school: str
    finished: int = None
    score: int = None

    class Config:
        orm_mode = True


class CreateExercise(BaseModel):

    question: str
    answer: str

    true_answer: str
    analyze: str
    ana_img: str
    ana_video: str

    count: int = 1
    false_count: int = 1
    #level: str

    subject: str
    #version: str
    grade: int

    #reserve: str

    class Config:
        orm_mode = True

class ReadExercise(CreateExercise):
    class Config:
        orm_mode = True
