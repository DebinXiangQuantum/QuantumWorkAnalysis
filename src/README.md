# 量子文献智能整理系统 - MVP版本

> 🔬 基于AI的量子计算文献智能分析与管理系统

## 项目概述

这是量子文献智能整理系统的最小可行产品(MVP)版本，专为量子计算研究领域设计。系统通过AI技术自动分析和分类学术论文，按照四个核心维度构建坐标系统，为研究人员提供结构化的文献导航和研究空白分析。

## 核心特性

🚀 **快速部署** - 一键启动前后端服务  
📚 **BibTeX导入** - 支持标准BibTeX格式文献导入  
🤖 **AI智能分析** - 自动提取贡献、局限性并进行多维度分类  
🔍 **多样化浏览** - 表格视图和卡片视图支持  
📊 **统计分析** - 实时统计和标签分布分析  
🏷️ **四维坐标系统** - 量子硬件、架构层级、量子时代、线路模拟

## 快速开始

### 前置要求

- Python 3.8+
- 2GB+ 内存
- 网络连接

### 安装运行

1. **下载项目**
   ```bash
   cd quantum-literature-system/src
   ```

2. **配置AI API（可选）**
   ```bash
   # 使用OpenAI (默认)
   export OPENAI_API_KEY=your_openai_api_key
   
   # 或使用DeepSeek (更便宜，中文友好)
   export AI_PROVIDER=deepseek
   export DEEPSEEK_API_KEY=your_deepseek_api_key
   ```

3. **启动系统**
   ```bash
   python run.py
   ```

4. **访问系统**
   - 前端界面: http://localhost:8501
   - 后端API: http://localhost:8000

## 技术栈

### 后端
- **FastAPI** - 现代化的Python Web框架
- **SQLAlchemy** - Python ORM工具
- **SQLite** - 轻量级数据库
- **AI服务** - 支持OpenAI和DeepSeek API

### 前端
- **Streamlit** - Python Web应用框架
- **pandas** - 数据处理和展示

## 使用流程

1. **导入文献** - 粘贴BibTeX格式的文献数据
2. **AI分析** - 自动分析论文内容和分类
3. **浏览筛选** - 多维度筛选和查看论文
4. **统计分析** - 查看数据统计和分布

## 四维坐标系统

- **量子硬件维度** - 超导、离子阱、光子等
- **架构层级维度** - 硬件层、控制层、应用层等  
- **量子时代维度** - NISQ、早期容错、容错计算
- **线路模拟维度** - 无噪、含噪、Clifford模拟

## 文档

- [安装说明](docs/installation.md)
- [使用指南](docs/usage.md)  
- [示例数据](docs/sample.bib)

🔬 **开始探索量子文献的智能世界！**