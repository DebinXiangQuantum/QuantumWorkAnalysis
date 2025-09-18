#!/usr/bin/env python3
"""
改进后的量子文献智能整理系统测试脚本
测试AI分析的准确性和Gemini API支持
"""

import os
import sys
import requests
import json

# 添加src目录到路径
sys.path.append('./src')
sys.path.append('./src/backend')

from config import Config

def test_ai_config():
    """测试AI配置"""
    print("🔧 测试AI配置...")
    
    # 显示当前配置
    print(f"当前AI提供商: {Config.AI_PROVIDER}")
    
    ai_config = Config.get_active_ai_config()
    provider_map = {
        "openai": "OpenAI",
        "deepseek": "DeepSeek",
        "gemini": "Gemini"
    }
    provider_name = provider_map.get(ai_config["provider"], ai_config["provider"].title())
    
    if ai_config["available"]:
        print(f"✅ {provider_name} API 已配置")
        print(f"   模型: {ai_config['model']}")
        print(f"   端点: {ai_config['base_url']}")
        return True
    else:
        print(f"❌ {provider_name} API 未配置")
        print(f"   需要设置的环境变量：")
        if ai_config["provider"] == "openai":
            print(f"   export OPENAI_API_KEY=your_key")
        elif ai_config["provider"] == "deepseek":
            print(f"   export DEEPSEEK_API_KEY=your_key")
        elif ai_config["provider"] == "gemini":
            print(f"   export GEMINI_API_KEY=your_key")
        return False

def test_ai_analyzer():
    """测试AI分析器"""
    print("\n🤖 测试AI分析器...")
    
    try:
        from backend.app.services.ai_analyzer import AIAnalyzer
        
        analyzer = AIAnalyzer()
        
        if not analyzer.available:
            print("❌ AI分析器不可用")
            return False
        
        # 测试论文数据
        test_paper = {
            "title": "Quantum supremacy using a programmable superconducting processor",
            "abstract": "The promise of quantum computers is that certain computational tasks might be executed exponentially faster on a quantum processor than on a classical processor. A fundamental challenge is to build a high-fidelity processor capable of running quantum algorithms in an exponentially large computational space. Here we report the use of a processor with programmable superconducting qubits to create quantum states on 53 qubits, corresponding to a computational state-space of dimension 2^53 (about 10^16). Measurements from repeated experiments sample the resulting probability distribution, which we verify using classical simulations.",
            "keywords": ["quantum computing", "superconducting", "quantum supremacy"]
        }
        
        print("📊 开始AI分析测试...")
        result = analyzer.analyze_paper(test_paper)
        
        print("📋 分析结果:")
        print(f"   量子硬件: {result.get('hardware_tags', '无')}")
        print(f"   架构层级: {result.get('architecture_tags', '无')}")
        print(f"   量子时代: {result.get('era_tags', '无')}")
        print(f"   线路模拟: {result.get('simulation_tags', '无')}")
        print(f"   其他标签: {result.get('other_tags', [])}")
        print(f"   创新度评分: {result.get('novelty_score', '无')}")
        
        if result.get('main_contribution'):
            print(f"   主要贡献: {result['main_contribution'][:100]}...")
        
        # 验证格式
        errors = []
        
        # 检查每个维度是否为单个字符串
        for dim in ['hardware_tags', 'architecture_tags', 'era_tags', 'simulation_tags']:
            value = result.get(dim)
            if value and not isinstance(value, str):
                errors.append(f"{dim} 不是字符串格式: {type(value)}")
        
        # 检查其他标签是否为列表
        other_tags = result.get('other_tags')
        if other_tags and not isinstance(other_tags, list):
            errors.append(f"other_tags 不是列表格式: {type(other_tags)}")
        
        if errors:
            print("⚠️ 格式问题:")
            for error in errors:
                print(f"   • {error}")
            return False
        else:
            print("✅ AI分析格式正确")
            return True
            
    except Exception as e:
        print(f"❌ AI分析器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_backend_connection():
    """测试后端连接"""
    print("\n🌐 测试后端连接...")
    
    try:
        response = requests.get("http://localhost:8000/api/papers/statistics", timeout=5)
        if response.status_code == 200:
            stats = response.json()
            print("✅ 后端连接正常")
            print(f"   总论文数: {stats.get('total_papers', 0)}")
            print(f"   已AI分析: {stats.get('ai_analyzed_papers', 0)}")
            print(f"   分析率: {stats.get('ai_analysis_rate', 0):.1%}")
            return True
        else:
            print(f"❌ 后端连接失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 后端连接失败: {str(e)}")
        print("💡 请确保后端服务已启动: python run.py")
        return

def test_improved_ai_analysis():
    """测试改进后的AI分析接口"""
    print("\n🚀 测试改进后的AI分析接口...")
    
    try:
        # 测试AI分析接口
        response = requests.post("http://localhost:8000/api/papers/analyze", timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ AI分析接口调用成功")
            print(f"   分析了 {result.get('analyzed_count', 0)} 篇论文")
            
            if result.get('errors'):
                print("⚠️ 分析过程中的错误:")
                for error in result['errors']:
                    print(f"   • {error}")
            
            return True
        else:
            print(f"❌ AI分析接口调用失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ AI分析接口测试失败: {str(e)}")
        return False

def test_paper_analysis_quality():
    """测试论文分析质量"""
    print("\n📊 测试论文分析质量...")
    
    try:
        # 获取已分析的论文
        response = requests.get("http://localhost:8000/api/papers?has_ai_analysis=true&limit=5", timeout=10)
        
        if response.status_code != 200:
            print(f"❌ 无法获取论文数据: {response.status_code}")
            return False
        
        papers = response.json()
        
        if not papers:
            print("⚠️ 没有找到已分析的论文")
            return False
        
        print(f"📋 分析了 {len(papers)} 篇论文的质量:")
        
        quality_issues = []
        
        for i, paper in enumerate(papers, 1):
            print(f"\n{i}. {paper['title'][:60]}...")
            
            # 检查AI分析结果的格式
            analysis_fields = ['hardware_tags', 'architecture_tags', 'era_tags', 'simulation_tags']
            
            for field in analysis_fields:
                value = paper.get(field)
                field_name = {
                    'hardware_tags': '量子硬件',
                    'architecture_tags': '架构层级', 
                    'era_tags': '量子时代',
                    'simulation_tags': '线路模拟'
                }[field]
                
                if isinstance(value, str):
                    if value == "无":
                        print(f"   {field_name}: 无")
                    else:
                        print(f"   {field_name}: {value}")
                elif isinstance(value, list):
                    if value:
                        print(f"   {field_name}: {', '.join(value)}")
                        if len(value) > 1:
                            quality_issues.append(f"论文{i}: {field_name}有多个标签: {value}")
                    else:
                        print(f"   {field_name}: 无")
                else:
                    print(f"   {field_name}: {value}")
            
            # 检查其他标签
            other_tags = paper.get('other_tags', [])
            if other_tags:
                print(f"   其他标签: {', '.join(other_tags)}")
            
            # 检查主要贡献是否有内容
            if paper.get('main_contribution'):
                print(f"   主要贡献: {paper['main_contribution'][:50]}...")
            else:
                quality_issues.append(f"论文{i}: 缺少主要贡献分析")
        
        if quality_issues:
            print("\n⚠️ 发现的质量问题:")
            for issue in quality_issues:
                print(f"   • {issue}")
            return False
        else:
            print("\n✅ 所有论文的AI分析质量良好")
            return True
            
    except Exception as e:
        print(f"❌ 论文分析质量测试失败: {str(e)}")
        return False

def test_api_configuration():
    """测试API配置选项"""
    print("\n🔧 测试API配置选项...")
    
    # 测试所有支持的API提供商
    providers = ["openai", "deepseek", "gemini"]
    
    for provider in providers:
        print(f"\n测试 {provider.title()} 配置:")
        
        # 临时设置提供商
        original_provider = Config.AI_PROVIDER
        Config.AI_PROVIDER = provider
        
        ai_config = Config.get_active_ai_config()
        
        key_map = {
            "openai": "OPENAI_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY",
            "gemini": "GEMINI_API_KEY"
        }
        
        key_name = key_map[provider]
        
        if ai_config["available"]:
            print(f"   ✅ {key_name} 已设置")
            print(f"   模型: {ai_config['model']}")
            print(f"   端点: {ai_config['base_url']}")
        else:
            print(f"   ❌ {key_name} 未设置")
        
        # 恢复原始配置
        Config.AI_PROVIDER = original_provider
    
    return True

def main():
    """主测试函数"""
    print("🚀 量子文献智能整理系统 - 改进版本测试")
    print("=" * 60)
    
    tests = [
        ("AI配置", test_ai_config),
        ("API配置选项", test_api_configuration),
        ("AI分析器", test_ai_analyzer),
        ("后端连接", test_backend_connection),
        ("改进的AI分析", test_improved_ai_analysis),
        ("论文分析质量", test_paper_analysis_quality)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name}测试异常: {str(e)}")
            results[test_name] = False
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试结果总结:")
    
    passed = 0
    total = len(tests)
    
    for test_name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📈 总体结果: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统运行正常。")
    elif passed >= total * 0.7:
        print("⚠️ 大部分测试通过，系统基本可用。")
    else:
        print("❌ 多项测试失败，需要检查系统配置。")
    
    print("\n💡 使用提示:")
    print("1. 如需切换AI提供商，设置环境变量 AI_PROVIDER=openai/deepseek/gemini")
    print("2. 确保设置对应的API密钥")
    print("3. 新版本AI分析每个维度只返回一个最相关的标签")
    print("4. 如果没有相关标签，系统会返回'无'")

if __name__ == "__main__":
    main() 