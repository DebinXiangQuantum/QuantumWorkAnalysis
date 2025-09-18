#!/usr/bin/env python3
"""
量子文献智能整理系统 - 主运行脚本
"""

import os
import sys
import subprocess
import time
import signal
import threading
from config import Config

def start_backend():
    """启动后端服务"""
    print("🚀 启动后端服务...")
    os.chdir("backend")
    
    # 安装依赖
    print("📦 安装后端依赖...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    
    # 启动FastAPI服务
    backend_process = subprocess.Popen([
        sys.executable, "-m", "uvicorn", 
        "app.main:app", 
        "--host", "0.0.0.0", 
        "--port", "8000",
        "--reload"
    ])
    
    os.chdir("..")
    return backend_process

def start_frontend():
    """启动前端服务"""
    print("🚀 启动前端服务...")
    os.chdir("frontend")
    
    # 安装依赖
    print("📦 安装前端依赖...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    
    # 等待后端启动
    print("⏳ 等待后端服务启动...")
    time.sleep(5)
    
    # 启动Streamlit服务
    frontend_process = subprocess.Popen([
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.port", "8501",
        "--server.address", "0.0.0.0"
    ])
    
    os.chdir("..")
    return frontend_process

def main():
    """主函数"""
    print(f"🔬 {Config.APP_NAME} v{Config.APP_VERSION}")
    print("=" * 50)
    
    # 验证配置
    Config.validate_config()
    
    try:
        # 启动后端
        backend_process = start_backend()
        
        # 启动前端
        frontend_process = start_frontend()
        
        print("\n✅ 系统启动成功!")
        print("📚 后端API: http://localhost:8000")
        print("🌐 前端界面: http://localhost:8501")
        print("📖 API文档: http://localhost:8000/docs")
        print("\n按 Ctrl+C 停止服务")
        
        # 等待进程
        try:
            backend_process.wait()
            frontend_process.wait()
        except KeyboardInterrupt:
            print("\n🛑 正在停止服务...")
            backend_process.terminate()
            frontend_process.terminate()
            
            # 等待进程结束
            backend_process.wait()
            frontend_process.wait()
            
            print("✅ 服务已停止")
    
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 