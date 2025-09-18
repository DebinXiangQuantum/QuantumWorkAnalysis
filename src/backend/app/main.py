from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# 添加父目录到路径以导入config
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import Config

from .database import init_db
from .api.papers import router as papers_router

# 创建FastAPI应用
app = FastAPI(
    title=Config.APP_NAME,
    version=Config.APP_VERSION,
    description="量子文献智能整理系统API"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制为特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含路由
app.include_router(papers_router)

@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    # 初始化数据库
    init_db()
    
    # 验证配置
    Config.validate_config()
    
    print(f"🚀 {Config.APP_NAME} v{Config.APP_VERSION} 启动成功!")
    print(f"📚 API文档: http://localhost:8000/docs")

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用{Config.APP_NAME}",
        "version": Config.APP_VERSION,
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 