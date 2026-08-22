"""FastAPI 入口：注册路由、CORS、启动建表。"""
import os
import sys

# 确保 backend 目录在 sys.path，便于 `python -m` 或直接运行 main.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from routers import auth, users, games, matches

# 启动时建表（首次运行生成 app.db）
Base.metadata.create_all(bind=engine)

app = FastAPI(title="恋爱交友游戏 API", version="1.0.0")

# 允许前端跨域（开发环境 Vite 默认 5173）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(games.router)
app.include_router(matches.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "恋爱交友游戏 API"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
