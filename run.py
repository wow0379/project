from fastapi import  FastAPI
from fastapi.staticfiles import StaticFiles
import  uvicorn
from tutorial import app03,app04,app05,app06,app07
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse
from fastapi.exceptions import HTTPException
from coronavirus import application
app = FastAPI(
    title='Fastapi Tutorial and Coronavirus Tracker API Docs',
    description='FastAPI教程 新冠病毒疫情跟踪器API接口文档，项目代码：https://github.com/liaogx/fastapi-tutorial',
    version=1.0,
    docs_url='/docs',
    redocs_url='/redocs',
 )
app.mount(path='/static',app=StaticFiles(directory='./coronavirus/static'),name='static')#静态方法、文件挂在
@app.exception_handler(HTTPException)#重写HTTPException异常处理
async def http_exception_handler(request,exc):
    return PlainTextResponse(str(exc.detail),status_code=exc.status_code)
@app.exception_handler(RequestValidationError)#重写RequestValidationError异常处理
async def validation_exception_handler(request,exc):
    return PlainTextResponse(str(exc),status_code=400)
app.include_router(app03,prefix='/chapter03',tags=['第三章请求参数和验证'])
app.include_router(app04,prefix='/chapter04',tags=['第四章相应处理和Fastapi配置'])
app.include_router(app05,prefix='/chapter05',tags=['第五章Fastapi的依赖注入系统'])
app.include_router(app06,prefix='/chapter06',tags=['第六章密码认证'])
app.include_router(application,prefix='/coronavirus',tags=['数据库结构与目录设计'])
if __name__=="__main__":
    uvicorn.run('run:app',host='0.0.0.0',port=8000,reload=True,debug=True,workers=8)