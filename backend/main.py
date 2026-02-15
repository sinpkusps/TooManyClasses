from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World", "Status": "后端运行正常"}

@app.get("/login_test")
def login(username: str):
    # 这里未来会放你的爬虫逻辑
    return {"message": f"收到用户: {username}，准备开始爬取数据..."}