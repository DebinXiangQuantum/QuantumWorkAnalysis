import requests
import json
import sys
import os
from typing import Dict, List, Any, Optional

# 添加父目录到路径以导入config
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
from config import Config

class AIAnalyzer:
    """改进的AI分析器，支持OpenAI、DeepSeek和Gemini API，提高分析准确性"""
    
    def __init__(self):
        self.ai_config = Config.get_active_ai_config()
        self.available = self.ai_config["available"]
        
        if self.available:
            provider_name = self.ai_config["provider"].title()
            print(f"✅ AI分析器已初始化，使用 {provider_name} API")
            print(f"   模型: {self.ai_config['model']}")
            print(f"   API端点: {self.ai_config['base_url']}")
            
            # 测试API连接
            self._test_api_connection()
        else:
            provider_name = self.ai_config["provider"].title()
            print(f"⚠️ {provider_name} API未配置，AI分析功能不可用")
            print(f"   当前AI_PROVIDER: {Config.AI_PROVIDER}")
            print(f"   API密钥状态: {'已设置' if self.ai_config['api_key'] else '未设置'}")
    
    def _test_api_connection(self):
        """测试API连接"""
        try:
            if self.ai_config["provider"] == "gemini":
                self._test_gemini_connection()
            else:
                self._test_openai_compatible_connection()
        except Exception as e:
            print(f"⚠️ AI API连接测试失败: {str(e)}")
    
    def _test_gemini_connection(self):
        """测试Gemini API连接"""
        url = f"{self.ai_config['base_url']}/models/{self.ai_config['model']}:generateContent"
        
        headers = {
            "Content-Type": "application/json"
        }
        
        params = {
            "key": self.ai_config["api_key"]
        }
        
        data = {
            "contents": [{
                "parts": [{"text": "Hello, please respond with 'OK' only."}]
            }],
            "generationConfig": {
                "maxOutputTokens": 10,
                "temperature": 0
            }
        }
        
        response = requests.post(url, headers=headers, params=params, json=data, timeout=10)
        
        if response.status_code == 200:
            print("✅ Gemini API连接测试成功")
        else:
            print(f"⚠️ Gemini API连接测试失败: {response.status_code}")
    
    def _test_openai_compatible_connection(self):
        """测试OpenAI兼容API连接"""
        headers = {
            "Authorization": f"Bearer {self.ai_config['api_key']}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.ai_config["model"],
            "messages": [
                {"role": "user", "content": "Hello, please respond with 'OK' only."}
            ],
            "max_tokens": 10,
            "temperature": 0
        }
        
        response = requests.post(
            f"{self.ai_config['base_url']}/chat/completions",
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ AI API连接测试成功")
        else:
            print(f"⚠️ AI API连接测试失败: {response.status_code}")
    
    def analyze_paper(self, paper_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析单篇论文"""
        if not self.available:
            print("AI分析不可用，返回空结果")
            return self._get_empty_analysis()
        
        try:
            # 构建分析prompt
            analysis_prompt = self._build_analysis_prompt(paper_data)
            title = paper_data.get('title', 'Unknown')[:50]
            print(f"🤖 准备分析论文: {title}")
            
            # 调用AI API
            print(f"📡 调用AI API: {self.ai_config['base_url']}")
            
            if self.ai_config["provider"] == "gemini":
                response_content = self._call_gemini_api(analysis_prompt)
            else:
                response_content = self._call_openai_compatible_api(analysis_prompt)
            
            if response_content:
                print("✅ AI API调用成功，解析响应中...")
                print(f"📝 AI响应长度: {len(response_content)} 字符")
                
                # 解析响应
                analysis_result = self._parse_ai_response(response_content)
                
                # 验证分析结果
                if self._is_valid_analysis(analysis_result):
                    print(f"✅ AI分析完成: {analysis_result.get('main_contribution', '')[:50]}...")
                    print(f"   硬件标签: {analysis_result.get('hardware_tags', '无')}")
                    print(f"   架构标签: {analysis_result.get('architecture_tags', '无')}")
                    print(f"   时代标签: {analysis_result.get('era_tags', '无')}")
                    return analysis_result
                else:
                    print("⚠️ AI分析结果验证失败，返回空结果")
                    return self._get_empty_analysis()
            else:
                print("❌ AI API调用失败")
                return self._get_empty_analysis()
            
        except Exception as e:
            print(f"❌ AI分析失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return self._get_empty_analysis()
    
    def _call_gemini_api(self, analysis_prompt: str) -> Optional[str]:
        """调用Gemini API"""
        url = f"{self.ai_config['base_url']}/models/{self.ai_config['model']}:generateContent"
        
        headers = {
            "Content-Type": "application/json"
        }
        
        params = {
            "key": self.ai_config["api_key"]
        }
        
        # 组合系统提示和用户提示
        full_prompt = self._get_system_prompt() + "\n\n" + analysis_prompt
        
        data = {
            "contents": [{
                "parts": [{"text": full_prompt}]
            }],
            "generationConfig": {
                "maxOutputTokens": 2000,
                "temperature": 0.3
            }
        }
        
        response = requests.post(url, headers=headers, params=params, json=data, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    return candidate["content"]["parts"][0]["text"]
        else:
            print(f"❌ Gemini API调用失败: {response.status_code}")
            print(f"错误响应: {response.text[:200]}")
        
        return None
    
    def _call_openai_compatible_api(self, analysis_prompt: str) -> Optional[str]:
        """调用OpenAI兼容API（OpenAI和DeepSeek）"""
        headers = {
            "Authorization": f"Bearer {self.ai_config['api_key']}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.ai_config["model"],
            "messages": [
                {"role": "system", "content": self._get_system_prompt()},
                {"role": "user", "content": analysis_prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 2000
        }
        
        response = requests.post(
            f"{self.ai_config['base_url']}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"错误响应: {response.text[:200]}")
        
        return None
    
    def _is_valid_analysis(self, analysis: Dict[str, Any]) -> bool:
        """验证分析结果是否有效"""
        if not analysis:
            return False
        
        # 检查是否有基本的分析内容（允许"无"作为有效值）
        has_content = any([
            analysis.get('hardware_tags'),
            analysis.get('architecture_tags'),
            analysis.get('era_tags'),
            analysis.get('simulation_tags'),
            analysis.get('other_tags'),
            analysis.get('main_contribution', '').strip()
        ])
        
        return has_content
    
    def batch_analyze_papers(self, papers_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量分析论文"""
        results = []
        total = len(papers_data)
        
        for i, paper_data in enumerate(papers_data):
            print(f"📊 分析进度: {i+1}/{total}")
            analysis = self.analyze_paper(paper_data)
            results.append(analysis)
            
            # 添加小延迟避免API频率限制
            import time
            time.sleep(0.5)
            
        return results
    
    def _get_system_prompt(self) -> str:
        """获取改进的系统提示词，强调准确性和单选"""
        return """你是一个专业的量子计算领域研究分析师。你的任务是精确分析量子计算相关论文，并按照四维坐标系统进行分类。

**重要要求：**
1. 每个维度只能选择一个最相关的标签
2. 如果论文与某个维度不相关，该维度返回"无"
3. 必须基于论文实际内容进行准确判断，不得随意猜测

**量子计算四维坐标系统：**

**1. 量子硬件维度（只选一个最相关的）：**
- 超导：超导量子比特系统
- 离子阱：离子阱量子计算系统
- 中性原子：中性原子量子计算
- 硅基量子点：硅基半导体量子点
- 光子计算：光子量子计算系统
- 拓扑量子计算：拓扑量子比特
- 无：如果论文不涉及具体硬件实现

**2. 架构层级维度（只选一个最相关的）：**
- 硬件层：量子硬件、芯片设计、物理实现
- 控制层：量子控制系统、量子校准、测量
- 编译优化层：量子编译器、线路优化、映射
- 应用层：量子算法、变分算法应用
- 无：如果论文不明确属于某个层级

**3. 量子时代维度（只选一个最相关的）：**
- NISQ时代：当前含噪中等规模量子设备
- 早期容错：初步错误纠正实现
- 容错计算时代：大规模容错量子计算
- 无：如果论文不涉及特定时代特征

**4. 量子线路模拟维度（只选一个最相关的）：**
- 无噪模拟：理想量子线路模拟
- 含噪模拟：考虑噪声的现实模拟
- Clifford模拟：经典可模拟的量子线路
- 无：如果论文不涉及量子线路模拟

请仔细分析论文内容，确保分类准确。返回有效的JSON格式。"""
    
    def _build_analysis_prompt(self, paper_data: Dict[str, Any]) -> str:
        """构建改进的分析提示词"""
        title = paper_data.get('title', '')
        abstract = paper_data.get('abstract', '')
        keywords = paper_data.get('keywords', [])
        
        prompt = f"""请对以下量子计算论文进行精确分析：

**论文信息：**
标题：{title}

摘要：{abstract}

关键词：{', '.join(keywords) if keywords else '无'}

**分析要求：**
请仔细阅读论文内容，为每个维度选择一个最准确的标签。如果某个维度与论文内容不相关，请标记为"无"。

返回JSON格式（严格按照格式）：

{{
    "hardware_tags": "选择一个最相关的量子硬件标签，或者无",
    "architecture_tags": "选择一个最相关的架构层级标签，或者无",
    "era_tags": "选择一个最相关的量子时代标签，或者无",
    "simulation_tags": "选择一个最相关的模拟标签，或者无",
    "other_tags": "最多选择2个其他相关标签，如量子化学、机器学习、密码学等",
    "main_contribution": "详细描述论文的主要贡献和创新点（100-200字）",
    "limitations": "分析论文存在的局限性或不足（50-100字）",
    "research_gaps": ["列出1-3个识别的研究空白或未来方向"],
    "novelty_score": "根据创新程度评分：低/中/高"
}}

**注意事项：**
1. 每个维度标签必须是上述列表中的选项之一，或者"无"
2. 主要贡献必须基于论文实际内容，不能凭空想象
3. 确保JSON格式正确，不要包含其他文本
4. 如果不确定，宁可标记为"无"也不要猜测"""
        return prompt
    
    def _parse_ai_response(self, response_text: str) -> Dict[str, Any]:
        """解析AI响应"""
        try:
            print(f"🔍 解析AI响应，内容预览: {response_text[:200]}...")
            
            # 尝试提取JSON部分
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_text = response_text[start_idx:end_idx]
                print(f"📋 提取的JSON内容: {json_text[:300]}...")
                
                try:
                    result = json.loads(json_text)
                    print("✅ JSON解析成功")
                    
                    # 验证和清理结果
                    cleaned_result = self._clean_analysis_result(result)
                    return cleaned_result
                    
                except json.JSONDecodeError as e:
                    print(f"❌ JSON解析失败: {str(e)}")
                    print(f"💭 尝试修复JSON格式...")
                    # 尝试修复常见的JSON格式问题
                    fixed_json = self._try_fix_json(json_text)
                    if fixed_json:
                        result = json.loads(fixed_json)
                        return self._clean_analysis_result(result)
                    
            print("⚠️ 无法提取有效JSON，返回空结果")
            return self._get_empty_analysis()
                
        except Exception as e:
            print(f"❌ 响应解析异常: {str(e)}")
            return self._get_empty_analysis()
    
    def _try_fix_json(self, json_text: str) -> Optional[str]:
        """尝试修复常见的JSON格式问题"""
        try:
            # 移除可能的markdown标记
            json_text = json_text.replace('```json', '').replace('```', '').strip()
            
            # 尝试解析
            json.loads(json_text)
            return json_text
        except:
            return None
    
    def _clean_analysis_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """清理和验证分析结果，确保单选和准确性"""
        cleaned = {
            'hardware_tags': self._clean_single_tag(result.get('hardware_tags')),
            'architecture_tags': self._clean_single_tag(result.get('architecture_tags')),
            'era_tags': self._clean_single_tag(result.get('era_tags')),
            'simulation_tags': self._clean_single_tag(result.get('simulation_tags')),
            'other_tags': self._clean_other_tags(result.get('other_tags')),
            'main_contribution': str(result.get('main_contribution', '')).strip(),
            'limitations': str(result.get('limitations', '')).strip(),
            'research_gaps': self._ensure_list(result.get('research_gaps', [])),
            'novelty_score': str(result.get('novelty_score', '')).strip()
        }
        
        return cleaned
    
    def _clean_single_tag(self, value) -> str:
        """清理单个标签值，确保只有一个值"""
        if isinstance(value, list):
            # 如果是列表，取第一个非空值
            for item in value:
                if str(item).strip() and str(item).strip() != "无":
                    return str(item).strip()
            return "无"
        elif isinstance(value, str):
            cleaned = value.strip()
            return cleaned if cleaned else "无"
        else:
            return "无"
    
    def _clean_other_tags(self, value) -> List[str]:
        """清理其他标签，最多保留2个"""
        if isinstance(value, list):
            tags = [str(item).strip() for item in value if str(item).strip() and str(item).strip() != "无"]
            return tags[:2]  # 最多2个
        elif isinstance(value, str):
            if value.strip() and value.strip() != "无":
                return [value.strip()]
            return []
        else:
            return []
    
    def _ensure_list(self, value) -> List[str]:
        """确保值是字符串列表"""
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        elif isinstance(value, str):
            return [value.strip()] if value.strip() else []
        else:
            return []
    
    def _get_empty_analysis(self) -> Dict[str, Any]:
        """获取空的分析结果"""
        return {
            'hardware_tags': "无",
            'architecture_tags': "无",
            'era_tags': "无",
            'simulation_tags': "无",
            'other_tags': [],
            'main_contribution': "",
            'limitations': "",
            'research_gaps': [],
            'novelty_score': ""
        }
    
    def extract_coordinates(self, analysis_result: Dict[str, Any]) -> Dict[str, List[str]]:
        """从分析结果中提取坐标标签"""
        return {
            'hardware_tags': [analysis_result.get('hardware_tags', "无")] if analysis_result.get('hardware_tags') != "无" else [],
            'architecture_tags': [analysis_result.get('architecture_tags', "无")] if analysis_result.get('architecture_tags') != "无" else [],
            'era_tags': [analysis_result.get('era_tags', "无")] if analysis_result.get('era_tags') != "无" else [],
            'simulation_tags': [analysis_result.get('simulation_tags', "无")] if analysis_result.get('simulation_tags') != "无" else [],
            'other_tags': analysis_result.get('other_tags', [])
        } 