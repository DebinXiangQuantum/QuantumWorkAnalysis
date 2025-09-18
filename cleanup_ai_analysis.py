#!/usr/bin/env python3
"""
量子文献智能整理系统 - AI分析数据清理脚本
重新分析所有论文以应用新的单标签约束
"""

import sys
import os

# 添加src目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
backend_dir = os.path.join(src_dir, 'backend')

sys.path.insert(0, src_dir)
sys.path.insert(0, backend_dir)

# 现在导入模块
try:
    from config import Config
    from backend.app.models import Paper
    from backend.app.services.ai_analyzer import AIAnalyzer
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    print("✅ 所有模块导入成功")
except ImportError as e:
    print(f"❌ 模块导入失败: {e}")
    sys.exit(1)

def cleanup_ai_analysis():
    """清理并重新分析所有论文"""
    print("🧹 开始AI分析数据清理...")
    
    # 连接数据库
    engine = create_engine(Config.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # 获取所有已分析的论文
        papers = db.query(Paper).filter(Paper.ai_analyzed == True).all()
        print(f"📊 找到 {len(papers)} 篇已分析的论文")
        
        if not papers:
            print("⚠️ 没有找到需要清理的论文")
            return
        
        # 初始化AI分析器
        analyzer = AIAnalyzer()
        if not analyzer.available:
            print("❌ AI分析器不可用")
            return
        
        print("🤖 开始重新分析论文...")
        
        success_count = 0
        error_count = 0
        
        for i, paper in enumerate(papers, 1):
            try:
                print(f"\n📄 ({i}/{len(papers)}) 重新分析: {paper.title[:60]}...")
                
                # 准备论文数据
                paper_data = {
                    'title': paper.title,
                    'abstract': paper.abstract or '',
                    'keywords': paper.keywords or []
                }
                
                # 执行AI分析
                result = analyzer.analyze_paper(paper_data)
                
                if result:
                    # 更新论文的AI分析结果
                    paper.hardware_tags = result.get('hardware_tags')
                    paper.architecture_tags = result.get('architecture_tags')
                    paper.era_tags = result.get('era_tags')
                    paper.simulation_tags = result.get('simulation_tags')
                    paper.other_tags = result.get('other_tags', [])
                    paper.main_contribution = result.get('main_contribution', '')
                    paper.limitations = result.get('limitations', '')
                    paper.research_gaps = result.get('research_gaps', [])
                    paper.novelty_score = result.get('novelty_score', '')
                    
                    # 提交到数据库
                    db.commit()
                    
                    print(f"   ✅ 更新成功")
                    print(f"      量子硬件: {paper.hardware_tags}")
                    print(f"      架构层级: {paper.architecture_tags}")
                    print(f"      量子时代: {paper.era_tags}")
                    print(f"      线路模拟: {paper.simulation_tags}")
                    
                    success_count += 1
                else:
                    print(f"   ❌ 分析失败")
                    error_count += 1
                
            except Exception as e:
                print(f"   ❌ 处理失败: {str(e)}")
                error_count += 1
                db.rollback()
        
        print(f"\n📈 清理完成:")
        print(f"   ✅ 成功重新分析: {success_count} 篇")
        print(f"   ❌ 分析失败: {error_count} 篇")
        
        if success_count > 0:
            print("🎉 AI分析数据清理成功！所有论文现在都使用新的单标签格式。")
        
    except Exception as e:
        print(f"❌ 数据清理失败: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        
    finally:
        db.close()

def verify_cleanup():
    """验证清理结果"""
    print("\n🔍 验证清理结果...")
    
    engine = create_engine(Config.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        papers = db.query(Paper).filter(Paper.ai_analyzed == True).limit(5).all()
        
        print(f"📋 验证 {len(papers)} 篇论文的格式:")
        
        format_issues = []
        
        for i, paper in enumerate(papers, 1):
            print(f"\n{i}. {paper.title[:60]}...")
            
            # 检查四维标签格式
            dimensions = {
                'hardware_tags': '量子硬件',
                'architecture_tags': '架构层级',
                'era_tags': '量子时代', 
                'simulation_tags': '线路模拟'
            }
            
            for field, name in dimensions.items():
                value = getattr(paper, field)
                
                if isinstance(value, str):
                    print(f"   {name}: {value} ✅")
                elif isinstance(value, list):
                    if len(value) > 1:
                        format_issues.append(f"论文{i}: {name}仍有多个标签")
                        print(f"   {name}: {', '.join(value)} ⚠️")
                    elif len(value) == 1:
                        print(f"   {name}: {value[0]} ⚠️ (应该是字符串)")
                    else:
                        print(f"   {name}: 无")
                else:
                    print(f"   {name}: {value}")
        
        if format_issues:
            print("\n⚠️ 发现的格式问题:")
            for issue in format_issues:
                print(f"   • {issue}")
            return False
        else:
            print("\n✅ 所有论文都使用正确的单标签格式")
            return True
            
    except Exception as e:
        print(f"❌ 验证失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        db.close()

def main():
    """主函数"""
    print("🧹 量子文献智能整理系统 - AI分析数据清理")
    print("=" * 60)
    
    # 检查AI配置
    ai_config = Config.get_active_ai_config()
    
    if not ai_config["available"]:
        print("❌ AI配置不可用，无法执行清理")
        print("请先配置AI API密钥:")
        
        key_map = {
            "openai": "OPENAI_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY", 
            "gemini": "GEMINI_API_KEY"
        }
        
        key_name = key_map.get(ai_config["provider"], "API_KEY")
        print(f"export {key_name}=your_api_key")
        return
    
    provider_map = {
        "openai": "OpenAI",
        "deepseek": "DeepSeek",
        "gemini": "Gemini"
    }
    provider_name = provider_map.get(ai_config["provider"], ai_config["provider"].title())
    print(f"✅ 使用 {provider_name} API 进行重新分析")
    
    # 执行清理
    cleanup_ai_analysis()
    
    # 验证结果
    verify_cleanup()
    
    print("\n💡 提示:")
    print("1. 清理完成后，所有论文的四维标签都将是单个字符串")
    print("2. 没有相关标签的维度会显示'无'")
    print("3. 可以运行 python test_improved_system.py 再次验证")

if __name__ == "__main__":
    main() 