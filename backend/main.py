"""FastAPI 入口"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from config import settings
from database import engine
from routers import auth, system, topic, student, interaction, dashboard

app = FastAPI(title="毕业论文选题智能推荐系统", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件（D:\thesis_recommend_system\uploads）
app.mount(settings.UPLOAD_URL_PREFIX, StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# 路由注册
app.include_router(auth.router)
app.include_router(system.router)
app.include_router(topic.router)
app.include_router(student.router)
app.include_router(interaction.router)
app.include_router(dashboard.router)


@app.get("/")
def root():
    return {"name": "毕业论文选题智能推荐系统 API", "version": "1.0.0"}


@app.on_event("startup")
def on_startup():
    """启动时检查数据库连通性"""
    try:
        with engine.connect() as c:
            c.execute(__import__("sqlalchemy").text("SELECT 1"))
        print("[OK] 数据库已连接")
    except Exception as e:
        print(f"[ERROR] 数据库连接失败：{e}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=settings.PORT, reload=False)
