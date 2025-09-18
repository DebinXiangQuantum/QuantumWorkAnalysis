# 环境变量配置示例

## 配置文件

您可以通过设置环境变量或创建 `.env` 文件来配置系统。

### 方法1: 环境变量

**使用OpenAI（默认）:**
```bash
export AI_PROVIDER=openai
export OPENAI_API_KEY=sk-your_openai_api_key_here
```

**使用DeepSeek:**
```bash
export AI_PROVIDER=deepseek
export DEEPSEEK_API_KEY=sk-your_deepseek_api_key_here
```

### 方法2: .env 文件

在项目根目录创建 `.env` 文件：

```env
# AI服务提供商配置
AI_PROVIDER=openai

# OpenAI API 配置
OPENAI_API_KEY=sk-your_openai_api_key_here

# DeepSeek API 配置  
DEEPSEEK_API_KEY=sk-your_deepseek_api_key_here
```

## AI提供商对比

| 特性 | OpenAI | DeepSeek |
|------|--------|----------|
| **价格** | 较贵 | 便宜 |
| **中文支持** | 良好 | 优秀 |
| **英文支持** | 优秀 | 良好 |
| **模型质量** | 很高 | 高 |
| **API兼容性** | 原生 | OpenAI兼容 |
| **网络要求** | 需科学上网 | 国内直连 |

## 获取API密钥

### OpenAI API密钥
1. 访问 [OpenAI Platform](https://platform.openai.com/api-keys)
2. 注册/登录账户
3. 创建新的API密钥
4. 复制密钥并设置为环境变量

### DeepSeek API密钥  
1. 访问 [DeepSeek Platform](https://platform.deepseek.com)
2. 注册/登录账户
3. 在控制台创建API密钥
4. 复制密钥并设置为环境变量

## 配置验证

启动系统后，检查日志输出：
- ✅ 表示API配置成功
- ⚠️ 表示API未配置，但系统仍可运行（无AI功能）

## 模型配置

系统使用以下默认模型：
- **OpenAI**: `gpt-3.5-turbo`
- **DeepSeek**: `deepseek-chat`

如需使用其他模型，可在 `config.py` 中修改：
```python
OPENAI_MODEL = "gpt-4"  # 或其他OpenAI模型
DEEPSEEK_MODEL = "deepseek-coder"  # 或其他DeepSeek模型
```

## 故障排除

### 常见问题

**Q: API密钥无效**
- 检查密钥是否正确复制
- 确认API密钥未过期
- 验证账户是否有余额

**Q: 网络连接失败**  
- OpenAI需要科学上网
- DeepSeek支持国内直连
- 检查防火墙设置

**Q: 切换AI提供商**
```bash
# 从OpenAI切换到DeepSeek
export AI_PROVIDER=deepseek
export DEEPSEEK_API_KEY=your_key

# 重启系统
python run.py
``` 