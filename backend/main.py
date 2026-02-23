from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
from pydantic import BaseModel
import os

# 导入自己写的模块
import db_manager
from PKUcrawler import PKUCrawler
from BJMUcrawler import BJMUCrawler
from csv_exporter import CSVExporter
from excel_exporter import generate_semester_excel, generate_weekly_excel

@asynccontextmanager
async def lifespan(app: FastAPI):
    db_manager.init_db()
    yield
    
app = FastAPI(lifespan=lifespan)
  
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发阶段允许所有源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据模型
class UserAuth(BaseModel):
    username: str
    password: str
class CrawlRequest(BaseModel):
    username: str 
    pku_username: str = ""
    pku_password: str = ""
    bjmu_username: str = ""
    bjmu_password: str = ""
    pku_weeks: int = 16
    bjmu_weeks: int = 18
    
# 用户认证接口
@app.post("/api/auth/register")
def register(user: UserAuth):
    """ 用户注册 """
    success = db_manager.create_user(user.username, user.password)
    if not success:
        raise HTTPException(status_code=400, detail="用户名已存在")
    return {"message": "注册成功", "username": user.username}

@app.post("/api/auth/login")
def login(user: UserAuth):
    """ 用户登录 """
    is_valid = db_manager.verify_user(user.username, user.password)
    if not is_valid:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    return {"message": "登录成功", "username": user.username, "status": "active"}

@app.get("/")
def read_root():
    return {"Status": "TooManyClasses 后端 API 运行正常"}

@app.post("/api/crawl")
def crawl_course(req: CrawlRequest):
    """ 
    接收前端账号密码并执行爬虫之后写入数据库
    """
    try:
        db_manager.update_user_settings(req.username, req.pku_weeks, req.bjmu_weeks)
        if req.pku_username and req.pku_password:
            pku_crawler = PKUCrawler()
            pku_crawler.login(req.pku_username, req.pku_password)
            pku_courses = pku_crawler.get_schedule(pku_weeks=req.pku_weeks)
            pku_crawler.close()
            if pku_courses:
                db_manager.save_courses(req.username, pku_courses, source="PKU")
                
        if req.bjmu_username and req.bjmu_password:
            bjmu_crawler = BJMUCrawler()
            bjmu_crawler.login(req.bjmu_username, req.bjmu_password)
            bjmu_courses = bjmu_crawler.get_schedule(bjmu_weeks=req.bjmu_weeks)
            bjmu_crawler.close()
            if bjmu_courses:
                db_manager.save_courses(req.username, bjmu_courses, source="BJMU")
        return {"message": "数据爬取与保存成功", "status": "success"}        
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"爬取过程中发生错误，可能由密码错误或者网络波动导致，请稍后尝试重试，报错信息：{str(e)}")
    
@app.get("/api/schedule/{username}")
def get_schedule(username: str):
    """
    前端获取合并后课表的数据接口
    """
    courses = db_manager.get_courses_by_user(username)
    return {"username": username, "courses": courses}

@app.get("/api/export/csv/{username}")
def export_csv(username: str):
    """
    导出 WakeUp 兼容的CSV课表
    """
    exporter = CSVExporter(username)
    file_path = exporter.to_csv()
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="没有可导出的数据，请先执行爬取")
    return FileResponse(file_path, filename=f"{username}_WakeUp_Schedule.csv")

@app.get("/api/export/excel/semester/{username}")
def export_excel(username: str):
    """
    导出精美的 Excel 学期总表
    """
    generate_semester_excel(username)
    file_path = os.path.join("exports", f"{username}_Semester_Schedule.xlsx")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="没有可导出的数据，请先执行爬取")
        
    return FileResponse(
        file_path, 
        filename=f"{username}_Semester_Schedule.xlsx", 
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    
@app.get("/api/export/excel/weekly/{username}")
def export_weekly_excel(username: str):
    """ 导出【周次分表】Excel """
    settings = db_manager.get_user_settings(username)
    # 取北大和北医周数的最大值
    max_weeks = 18 
    if settings:
        pku_w = settings.get('pku_weeks', 16)
        bjmu_w = settings.get('bjmu_weeks', 18)
        max_weeks = max(pku_w, bjmu_w)

    generate_weekly_excel(username, max_weeks=max_weeks)
    
    file_path = os.path.join("exports", f"{username}_Weekly_Schedule.xlsx")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="生成失败或无数据")
        
    return FileResponse(
        file_path, 
        filename=f"{username}_Weekly_Schedule.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )