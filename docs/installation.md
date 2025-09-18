# 量子文献智能整理系统 - 安装说明

## 系统要求

- Python 3.8+
- 至少 2GB 内存
- 500MB 磁盘空间
- 网络连接（用于AI分析）

## 安装步骤

### 1. 克隆或下载项目

```bash
# 如果使用Git
git clone <repository-url>
cd quantum-literature-system

# 或直接下载并解压项目文件
```

### 2. 环境配置

#### 2.1 创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

#### 2.2 配置AI API（可选，用于AI分析）

系统支持两种AI服务提供商：

**选项1: 使用OpenAI API**
```bash
# Linux/Mac:
export AI_PROVIDER=openai
export OPENAI_API_KEY=your_openai_api_key_here

# Windows:
set AI_PROVIDER=openai
set OPENAI_API_KEY=your_openai_api_key_here
```

**选项2: 使用DeepSeek API**
```bash
# Linux/Mac:
export AI_PROVIDER=deepseek
export DEEPSEEK_API_KEY=your_deepseek_api_key_here

# Windows:
set AI_PROVIDER=deepseek
set DEEPSEEK_API_KEY=your_deepseek_api_key_here
```

**注意**: 
- 如果不设置 `AI_PROVIDER`，系统默认使用 OpenAI
- 如果不配置任何AI API，系统仍可正常运行，但AI分析功能将不可用
- DeepSeek API通常价格更便宜，且对中文支持更好

### 3. 运行系统

#### 一键启动（推荐）

```bash
cd src
python run.py
```

#### 分别启动

**终端1 - 启动后端:**
```bash
cd src/backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**终端2 - 启动前端:**
```bash
cd src/frontend
streamlit run app.py --server.port 8501
```

### 4. 访问系统

- **前端界面**: http://localhost:8501
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

## 验证安装

1. 打开浏览器访问 http://localhost:8501
2. 应该看到"量子文献智能整理系统"界面
3. 侧边栏显示各个功能模块

## 常见问题

### Q: 启动时提示端口被占用
A: 修改端口号或停止占用端口的程序

### Q: AI分析不工作
A: 检查AI配置：
- 确认已设置正确的环境变量（OPENAI_API_KEY 或 DEEPSEEK_API_KEY）
- 检查 AI_PROVIDER 设置是否正确（openai 或 deepseek）
- 验证API密钥是否有效
- 确认网络连接正常

### Q: 模块导入错误
A: 确保在正确目录下运行命令并安装了依赖

## 相关文档

- [配置示例](config-example.md) - 详细的AI API配置说明和对比
- [使用指南](usage.md) - 系统功能使用说明
- [示例数据](sample.bib) - 测试用的BibTeX数据