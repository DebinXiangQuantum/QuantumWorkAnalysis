import os
from typing import Optional

class Config:
    # 数据库配置
    DATABASE_URL = "sqlite:///./quantum_papers.db"
    
    # AI服务提供商配置
    AI_PROVIDER = os.getenv("AI_PROVIDER", "deepseek")  # 支持 "openai", "deepseek", "gemini"
    
    # OpenAI API配置
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = "gpt-3.5-turbo"
    OPENAI_BASE_URL = "https://api.openai.com/v1"
    
    # DeepSeek API配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-8dd9c0ae455640ca8cb156e3aa2c0a27")
    DEEPSEEK_MODEL = "deepseek-chat"
    DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
    
    # Gemini API配置
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = "gemini-2.5-flash"
    GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
    
    # 应用配置
    APP_NAME = "量子文献智能整理系统"
    APP_VERSION = "1.0.0"
    DEBUG = True
    
    # 文件上传配置
    UPLOAD_FOLDER = "./uploads"
    MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
    
    # AI分析配置
    MAX_PAPERS_PER_BATCH = 10
    AI_TIMEOUT = 30  # seconds
    
    @staticmethod
    def get_active_ai_config():
        """获取当前激活的AI配置"""
        if Config.AI_PROVIDER.lower() == "gemini":
            return {
                "provider": "gemini",
                "api_key": Config.GEMINI_API_KEY,
                "model": Config.GEMINI_MODEL,
                "base_url": Config.GEMINI_BASE_URL,
                "available": bool(Config.GEMINI_API_KEY)
            }
        elif Config.AI_PROVIDER.lower() == "deepseek":
            return {
                "provider": "deepseek",
                "api_key": Config.DEEPSEEK_API_KEY,
                "model": Config.DEEPSEEK_MODEL,
                "base_url": Config.DEEPSEEK_BASE_URL,
                "available": bool(Config.DEEPSEEK_API_KEY)
            }
        else:  # openai
            return {
                "provider": "openai",
                "api_key": Config.OPENAI_API_KEY,
                "model": Config.OPENAI_MODEL,
                "base_url": Config.OPENAI_BASE_URL,
                "available": bool(Config.OPENAI_API_KEY)
            }
    
    @staticmethod
    def validate_config():
        """验证配置"""
        ai_config = Config.get_active_ai_config()
        
        if not ai_config["available"]:
            provider_map = {
                "deepseek": "DEEPSEEK_API_KEY",
                "openai": "OPENAI_API_KEY", 
                "gemini": "GEMINI_API_KEY"
            }
            provider_name = ai_config["provider"].title()
            api_key_name = provider_map.get(ai_config["provider"], "API_KEY")
            
            print(f"警告: 未设置{api_key_name}环境变量，AI分析功能将不可用")
            print(f"当前AI提供商: {provider_name}")
            print(f"支持的提供商: OpenAI, DeepSeek, Gemini")
            print(f"切换方法: 设置环境变量 AI_PROVIDER=openai/deepseek/gemini")
            return False
        
        provider_name = ai_config["provider"].title()
        print(f"✅ {provider_name} API 已配置")
        print(f"   模型: {ai_config['model']}")
        return True

# 创建上传目录
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True) 