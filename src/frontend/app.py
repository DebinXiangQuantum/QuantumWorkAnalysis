import streamlit as st
import requests
import pandas as pd
from typing import Dict, List, Optional
import sys
import os

# 添加父目录到路径
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import Config

# 页面配置
st.set_page_config(
    page_title=Config.APP_NAME,
    page_icon="🔬",
    layout="wide"
)

# API基础URL
API_BASE_URL = "http://localhost:8000/api"

def get_papers(params=None):
    """获取论文列表"""
    try:
        response = requests.get(f"{API_BASE_URL}/papers/", params=params)
        return response.json() if response.status_code == 200 else []
    except:
        return []

def get_paper_detail(paper_id: int):
    """获取论文详情"""
    try:
        response = requests.get(f"{API_BASE_URL}/papers/{paper_id}")
        return response.json() if response.status_code == 200 else None
    except:
        return None

def get_all_tags():
    """获取所有标签"""
    try:
        response = requests.get(f"{API_BASE_URL}/papers/tags/all")
        return response.json() if response.status_code == 200 else {}
    except:
        return {}

def import_bib_text(content):
    """导入BibTeX文本"""
    try:
        response = requests.post(f"{API_BASE_URL}/papers/import/text", data={"bib_content": content})
        if response.status_code == 200:
            return response.json()
        else:
            print(f"导入请求失败: {response.status_code}")
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        print(f"导入请求异常: {str(e)}")
        return {"success": False, "error": str(e)}

def analyze_papers():
    """AI分析论文"""
    try:
        response = requests.post(f"{API_BASE_URL}/papers/analyze")
        if response.status_code == 200:
            return response.json()
        else:
            print(f"AI分析请求失败: {response.status_code}")
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as e:
        print(f"AI分析请求异常: {str(e)}")
        return {"success": False, "error": str(e)}

def get_statistics():
    """获取统计信息"""
    try:
        response = requests.get(f"{API_BASE_URL}/papers/statistics")
        return response.json() if response.status_code == 200 else {}
    except:
        return {}

def format_tags(tags_data):
    """格式化标签数据（支持字符串和列表格式）"""
    if not tags_data:
        return "无"
    
    # 处理新格式：单个标签字符串
    if isinstance(tags_data, str):
        return tags_data if tags_data.strip() and tags_data != "无" else "无"
    
    # 处理旧格式：标签列表
    if isinstance(tags_data, list):
        if not tags_data:
            return "无"
        return ", ".join(tags_data[:3]) + ("..." if len(tags_data) > 3 else "")
    
    return str(tags_data)

def show_paper_detail(paper):
    """显示论文详情"""
    st.subheader(f"📄 {paper['title']}")
    
    # 基础信息
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**ID:** {paper['id']}")
        if paper.get('authors'):
            st.write(f"**作者:** {', '.join(paper['authors'])}")
        if paper.get('corresponding_author'):
            st.write(f"**通讯作者:** {paper['corresponding_author']}")
        if paper.get('institutions'):
            st.write(f"**机构:** {', '.join(paper['institutions'])}")
    
    with col2:
        st.write(f"**发表时间:** {paper.get('publication_date', '未知')}")
        st.write(f"**期刊:** {paper.get('journal', '未知')}")
        if paper.get('doi'):
            st.write(f"**DOI:** {paper['doi']}")
        st.write(f"**AI分析状态:** {'✅ 已分析' if paper.get('ai_analyzed') else '❌ 未分析'}")
    
    # 摘要
    if paper.get('abstract'):
        st.write("**摘要:**")
        st.write(paper['abstract'])
    
    # AI分析结果
    if paper.get('ai_analyzed'):
        st.write("### 🤖 AI分析结果")
        
        # 四维坐标系统
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.write("**量子硬件:**")
            hardware_tag = paper.get('hardware_tags')
            if isinstance(hardware_tag, str) and hardware_tag != "无":
                st.write(f"• {hardware_tag}")
            elif isinstance(hardware_tag, list) and hardware_tag:
                for tag in hardware_tag:
                    st.write(f"• {tag}")
            else:
                st.write("无")
        
        with col2:
            st.write("**架构层级:**")
            arch_tag = paper.get('architecture_tags')
            if isinstance(arch_tag, str) and arch_tag != "无":
                st.write(f"• {arch_tag}")
            elif isinstance(arch_tag, list) and arch_tag:
                for tag in arch_tag:
                    st.write(f"• {tag}")
            else:
                st.write("无")
        
        with col3:
            st.write("**量子时代:**")
            era_tag = paper.get('era_tags')
            if isinstance(era_tag, str) and era_tag != "无":
                st.write(f"• {era_tag}")
            elif isinstance(era_tag, list) and era_tag:
                for tag in era_tag:
                    st.write(f"• {tag}")
            else:
                st.write("无")
        
        with col4:
            st.write("**线路模拟:**")
            sim_tag = paper.get('simulation_tags')
            if isinstance(sim_tag, str) and sim_tag != "无":
                st.write(f"• {sim_tag}")
            elif isinstance(sim_tag, list) and sim_tag:
                for tag in sim_tag:
                    st.write(f"• {tag}")
            else:
                st.write("无")
        
        # 其他标签
        if paper.get('other_tags'):
            st.write("**其他标签:**")
            if isinstance(paper['other_tags'], list):
                st.write(", ".join(paper['other_tags']))
            else:
                st.write(str(paper['other_tags']))
        
        # 分析结果
        if paper.get('main_contribution'):
            st.write("**主要贡献:**")
            st.write(paper['main_contribution'])
        
        if paper.get('limitations'):
            st.write("**局限性分析:**")
            st.write(paper['limitations'])
        
        if paper.get('research_gaps'):
            st.write("**研究空白:**")
            gaps = paper['research_gaps']
            if isinstance(gaps, list):
                for gap in gaps:
                    st.write(f"• {gap}")
            else:
                st.write(str(gaps))
        
        if paper.get('novelty_score'):
            st.write(f"**创新度评分:** {paper['novelty_score']}")
    
    # 个人笔记
    if paper.get('personal_summary'):
        st.write("### 📝 个人总结")
        st.write(paper['personal_summary'])
    
    if paper.get('user_tags'):
        st.write("**用户标签:**")
        if isinstance(paper['user_tags'], list):
            st.write(", ".join(paper['user_tags']))
        else:
            st.write(str(paper['user_tags']))

def main():
    st.title("🔬 量子文献智能整理系统")
    
    # 侧边栏导航
    with st.sidebar:
        page = st.selectbox("选择页面", ["数据统计", "论文浏览", "多维筛选", "数据导入", "AI分析"])
    
    if page == "数据统计":
        show_statistics()
    elif page == "论文浏览":
        show_papers()
    elif page == "多维筛选":
        show_multidimensional_filter()
    elif page == "数据导入":
        show_import()
    elif page == "AI分析":
        show_ai_analysis()

def show_statistics():
    st.header("📊 数据统计")
    stats = get_statistics()
    
    if stats:
        # 基础统计
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("总论文数", stats.get('total_papers', 0))
        with col2:
            st.metric("已AI分析", stats.get('ai_analyzed_papers', 0))
        with col3:
            rate = stats.get('ai_analysis_rate', 0)
            st.metric("分析率", f"{rate:.1%}")
        
        # 标签统计
        tag_stats = stats.get('tag_statistics', {})
        if tag_stats:
            st.subheader("🏷️ 标签分布统计")
            
            tab1, tab2, tab3, tab4, tab5 = st.tabs(["量子硬件", "架构层级", "量子时代", "线路模拟", "其他"])
            
            with tab1:
                hardware_stats = tag_stats.get('hardware', {})
                if hardware_stats:
                    df = pd.DataFrame(list(hardware_stats.items()), columns=['标签', '论文数'])
                    st.bar_chart(df.set_index('标签'))
                else:
                    st.write("暂无数据")
            
            with tab2:
                arch_stats = tag_stats.get('architecture', {})
                if arch_stats:
                    df = pd.DataFrame(list(arch_stats.items()), columns=['标签', '论文数'])
                    st.bar_chart(df.set_index('标签'))
                else:
                    st.write("暂无数据")
            
            with tab3:
                era_stats = tag_stats.get('era', {})
                if era_stats:
                    df = pd.DataFrame(list(era_stats.items()), columns=['标签', '论文数'])
                    st.bar_chart(df.set_index('标签'))
                else:
                    st.write("暂无数据")
            
            with tab4:
                sim_stats = tag_stats.get('simulation', {})
                if sim_stats:
                    df = pd.DataFrame(list(sim_stats.items()), columns=['标签', '论文数'])
                    st.bar_chart(df.set_index('标签'))
                else:
                    st.write("暂无数据")
            
            with tab5:
                other_stats = tag_stats.get('other', {})
                if other_stats:
                    df = pd.DataFrame(list(other_stats.items()), columns=['标签', '论文数'])
                    st.bar_chart(df.set_index('标签'))
                else:
                    st.write("暂无数据")

def show_papers():
    st.header("📚 论文浏览")
    
    # 简单筛选器
    with st.expander("📋 基础筛选"):
        col1, col2 = st.columns(2)
        with col1:
            search = st.text_input("🔍 搜索关键词")
            ai_filter = st.selectbox("AI分析状态", ["全部", "已分析", "未分析"])
        with col2:
            view_mode = st.radio("显示模式", ["表格视图", "卡片视图", "详细视图"])
            limit = st.slider("显示数量", 10, 100, 20)
    
    # 构建查询参数
    params = {"limit": limit}
    if search:
        params["search"] = search
    if ai_filter == "已分析":
        params["has_ai_analysis"] = True
    elif ai_filter == "未分析":
        params["has_ai_analysis"] = False
    
    # 获取论文
    papers = get_papers(params)
    
    if papers:
        st.write(f"找到 {len(papers)} 篇论文")
        
        if view_mode == "表格视图":
            # 增强的表格视图，包含AI分析结果
            df_data = []
            for paper in papers:
                df_data.append({
                    'ID': paper['id'],
                    '标题': paper['title'][:60] + '...' if len(paper['title']) > 60 else paper['title'],
                    '作者': ', '.join(paper.get('authors', [])[:2]) + ('...' if len(paper.get('authors', [])) > 2 else ''),
                    '发表时间': paper.get('publication_date', ''),
                    '期刊': (paper.get('journal', '')[:20] + '...') if len(paper.get('journal', '')) > 20 else paper.get('journal', ''),
                    'AI分析': '✅' if paper.get('ai_analyzed') else '❌',
                    '量子硬件': format_tags(paper.get('hardware_tags')),
                    '架构层级': format_tags(paper.get('architecture_tags')),
                    '量子时代': format_tags(paper.get('era_tags')),
                    '线路模拟': format_tags(paper.get('simulation_tags')),
                    '主要贡献': (paper.get('main_contribution', '')[:50] + '...') if len(paper.get('main_contribution', '')) > 50 else paper.get('main_contribution', '')
                })
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
            
        elif view_mode == "卡片视图":
            # 增强的卡片视图
            for paper in papers:
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.subheader(paper['title'])
                        if paper.get('authors'):
                            st.write(f"**作者:** {', '.join(paper['authors'][:3])}")
                        if paper.get('abstract'):
                            st.write(f"**摘要:** {paper['abstract'][:150]}...")
                    
                    with col2:
                        st.write(f"**AI分析:** {'✅' if paper.get('ai_analyzed') else '❌'}")
                        if st.button(f"查看详情", key=f"detail_{paper['id']}"):
                            st.session_state.detail_paper_id = paper['id']
                    
                    # 显示AI分析标签
                    if paper.get('ai_analyzed'):
                        tag_col1, tag_col2, tag_col3, tag_col4 = st.columns(4)
                        with tag_col1:
                            hardware_tag = paper.get('hardware_tags')
                            if hardware_tag and hardware_tag != "无":
                                display_tag = hardware_tag if isinstance(hardware_tag, str) else ", ".join(hardware_tag[:2])
                                st.write(f"🔧 {display_tag}")
                        with tag_col2:
                            arch_tag = paper.get('architecture_tags')
                            if arch_tag and arch_tag != "无":
                                display_tag = arch_tag if isinstance(arch_tag, str) else ", ".join(arch_tag[:2])
                                st.write(f"🏗️ {display_tag}")
                        with tag_col3:
                            era_tag = paper.get('era_tags')
                            if era_tag and era_tag != "无":
                                display_tag = era_tag if isinstance(era_tag, str) else ", ".join(era_tag[:2])
                                st.write(f"⏰ {display_tag}")
                        with tag_col4:
                            sim_tag = paper.get('simulation_tags')
                            if sim_tag and sim_tag != "无":
                                display_tag = sim_tag if isinstance(sim_tag, str) else ", ".join(sim_tag[:2])
                                st.write(f"💻 {display_tag}")
                    
                    st.markdown("---")
        
        elif view_mode == "详细视图":
            # 详细视图 - 显示完整AI分析结果
            for paper in papers[:5]:  # 限制详细视图数量
                with st.expander(f"📄 {paper['title']}", expanded=False):
                    show_paper_detail(paper)
    
    # 显示选中论文的详情
    if hasattr(st.session_state, 'detail_paper_id'):
        paper_detail = get_paper_detail(st.session_state.detail_paper_id)
        if paper_detail:
            with st.expander("📄 论文详情", expanded=True):
                show_paper_detail(paper_detail)
                if st.button("关闭详情"):
                    delattr(st.session_state, 'detail_paper_id')
                    st.rerun()
    
    if not papers:
        st.warning("没有找到符合条件的论文")

def show_multidimensional_filter():
    st.header("🔍 多维度筛选")
    st.write("根据四维坐标系统和其他条件筛选论文")
    
    # 获取所有可用标签
    all_tags = get_all_tags()
    
    with st.form("multidimensional_filter"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔧 量子硬件维度")
            hardware_tags = all_tags.get('hardware_tags', [])
            selected_hardware = st.multiselect("选择量子硬件标签", hardware_tags)
            
            st.subheader("🏗️ 架构层级维度")
            architecture_tags = all_tags.get('architecture_tags', [])
            selected_architecture = st.multiselect("选择架构层级标签", architecture_tags)
        
        with col2:
            st.subheader("⏰ 量子时代维度")
            era_tags = all_tags.get('era_tags', [])
            selected_era = st.multiselect("选择量子时代标签", era_tags)
            
            st.subheader("💻 线路模拟维度")
            simulation_tags = all_tags.get('simulation_tags', [])
            selected_simulation = st.multiselect("选择线路模拟标签", simulation_tags)
        
        st.subheader("🏷️ 其他标签")
        other_tags = all_tags.get('other_tags', [])
        selected_other = st.multiselect("选择其他标签", other_tags)
        
        col3, col4 = st.columns(2)
        with col3:
            search_term = st.text_input("🔍 关键词搜索")
            ai_status = st.selectbox("AI分析状态", ["全部", "已分析", "未分析"])
        with col4:
            result_limit = st.slider("结果数量", 10, 100, 50)
        
        submitted = st.form_submit_button("🔍 开始筛选")
    
    if submitted:
        # 构建查询参数
        params = {"limit": result_limit}
        
        if search_term:
            params["search"] = search_term
        if selected_hardware:
            params["hardware_tags"] = ",".join(selected_hardware)
        if selected_architecture:
            params["architecture_tags"] = ",".join(selected_architecture)
        if selected_era:
            params["era_tags"] = ",".join(selected_era)
        if selected_simulation:
            params["simulation_tags"] = ",".join(selected_simulation)
        if selected_other:
            params["other_tags"] = ",".join(selected_other)
        if ai_status == "已分析":
            params["has_ai_analysis"] = True
        elif ai_status == "未分析":
            params["has_ai_analysis"] = False
        
        # 执行查询
        with st.spinner("正在筛选..."):
            filtered_papers = get_papers(params)
        
        if filtered_papers:
            st.success(f"🎯 找到 {len(filtered_papers)} 篇符合条件的论文")
            
            # 显示筛选结果
            for paper in filtered_papers:
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**{paper['title']}**")
                        if paper.get('authors'):
                            st.write(f"作者: {', '.join(paper['authors'][:3])}")
                    with col2:
                        st.write(f"AI分析: {'✅' if paper.get('ai_analyzed') else '❌'}")
                    
                    # 匹配的标签高亮显示
                    if paper.get('ai_analyzed'):
                        matched_tags = []
                        hardware_tag = paper.get('hardware_tags')
                        arch_tag = paper.get('architecture_tags')
                        era_tag = paper.get('era_tags')
                        sim_tag = paper.get('simulation_tags')
                        other_tags = paper.get('other_tags', [])
                        
                        # 处理硬件标签
                        if isinstance(hardware_tag, str) and hardware_tag in selected_hardware:
                            matched_tags.append(f"🔧 {hardware_tag}")
                        elif isinstance(hardware_tag, list):
                            for tag in hardware_tag:
                                if tag in selected_hardware:
                                    matched_tags.append(f"🔧 {tag}")
                        
                        # 处理架构标签
                        if isinstance(arch_tag, str) and arch_tag in selected_architecture:
                            matched_tags.append(f"🏗️ {arch_tag}")
                        elif isinstance(arch_tag, list):
                            for tag in arch_tag:
                                if tag in selected_architecture:
                                    matched_tags.append(f"🏗️ {tag}")
                        
                        # 处理时代标签
                        if isinstance(era_tag, str) and era_tag in selected_era:
                            matched_tags.append(f"⏰ {era_tag}")
                        elif isinstance(era_tag, list):
                            for tag in era_tag:
                                if tag in selected_era:
                                    matched_tags.append(f"⏰ {tag}")
                        
                        # 处理模拟标签
                        if isinstance(sim_tag, str) and sim_tag in selected_simulation:
                            matched_tags.append(f"💻 {sim_tag}")
                        elif isinstance(sim_tag, list):
                            for tag in sim_tag:
                                if tag in selected_simulation:
                                    matched_tags.append(f"💻 {tag}")
                        
                        # 处理其他标签
                        if isinstance(other_tags, list):
                            for tag in other_tags:
                                if tag in selected_other:
                                    matched_tags.append(f"🏷️ {tag}")
                        
                        if matched_tags:
                            st.write(f"**匹配标签:** {' | '.join(matched_tags)}")
                    
                    st.markdown("---")
        else:
            st.warning("没有找到符合所有筛选条件的论文")

def show_import():
    st.header("📤 数据导入")
    
    # 示例按钮
    if st.button("📄 加载示例数据"):
        sample_bib = """@article{arute2019quantum,
  title={Quantum supremacy using a programmable superconducting processor},
  author={Arute, Frank and Arya, Kunal and Babbush, Ryan},
  journal={Nature},
  volume={574},
  pages={505--510},
  year={2019},
  abstract={The promise of quantum computers is that certain computational tasks might be executed exponentially faster on a quantum processor than on a classical processor.}
}

@article{preskill2018quantum,
  title={Quantum computing in the NISQ era and beyond},
  author={Preskill, John},
  journal={Quantum},
  volume={2},
  pages={79},
  year={2018},
  abstract={Noisy Intermediate-Scale Quantum (NISQ) technology will be available in the near future.}
}"""
        st.session_state.bib_content = sample_bib
    
    bib_content = st.text_area("粘贴BibTeX内容", height=300, value=st.session_state.get('bib_content', ''))
    
    if st.button("导入"):
        if bib_content.strip():
            with st.spinner("导入中..."):
                result = import_bib_text(bib_content)
                if result.get('success'):
                    st.success(f"✅ 导入成功! 导入了 {result.get('imported_count', 0)} 篇论文")
                    if result.get('skipped_count', 0) > 0:
                        st.info(f"ℹ️ 跳过了 {result['skipped_count']} 篇重复论文")
                    if result.get('errors'):
                        st.warning("⚠️ 部分论文导入失败:")
                        for error in result['errors']:
                            st.write(f"• {error}")
                else:
                    st.error(f"❌ 导入失败: {result.get('error', '未知错误')}")
                    if result.get('errors'):
                        st.write("详细错误信息:")
                        for error in result['errors']:
                            st.write(f"• {error}")
        else:
            st.warning("⚠️ 请输入BibTeX内容")

def show_ai_analysis():
    st.header("🤖 AI分析")
    
    # 获取AI配置信息
    ai_config = Config.get_active_ai_config()
    provider_map = {
        "openai": "OpenAI",
        "deepseek": "DeepSeek", 
        "gemini": "Gemini"
    }
    provider_name = provider_map.get(ai_config["provider"], ai_config["provider"].title())
    
    if ai_config["available"]:
        st.success(f"✅ {provider_name} API 已配置")
        st.info(f"当前使用模型: {ai_config['model']}")
        
        stats = get_statistics()
        total = stats.get('total_papers', 0)
        analyzed = stats.get('ai_analyzed_papers', 0)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("总论文数", total)
        with col2:
            st.metric("已分析", analyzed)
        
        if total > analyzed:
            if st.button("开始AI分析"):
                with st.spinner(f"使用{provider_name} API分析中..."):
                    result = analyze_papers()
                    if result.get('success'):
                        st.success(f"✅ 分析完成! 分析了 {result.get('analyzed_count', 0)} 篇论文")
                        if result.get('errors'):
                            st.warning("⚠️ 部分论文分析失败:")
                            for error in result['errors']:
                                st.write(f"• {error}")
                        st.rerun()  # 重新加载页面以显示更新的统计信息
                    else:
                        st.error(f"❌ 分析失败: {result.get('error', '未知错误')}")
                        if result.get('errors'):
                            st.write("详细错误信息:")
                            for error in result['errors']:
                                st.write(f"• {error}")
        else:
            st.success("🎉 所有论文都已分析完成!")
            
            # 显示分析结果预览
            recent_papers = get_papers({"has_ai_analysis": True, "limit": 5})
            if recent_papers:
                st.subheader("📊 最近分析结果预览")
                for paper in recent_papers:
                    with st.expander(f"📄 {paper['title'][:60]}..."):
                        col1, col2 = st.columns(2)
                        with col1:
                            hardware_tag = paper.get('hardware_tags')
                            if hardware_tag and hardware_tag != "无":
                                display_tag = hardware_tag if isinstance(hardware_tag, str) else ", ".join(hardware_tag)
                                st.write(f"**量子硬件:** {display_tag}")
                            
                            arch_tag = paper.get('architecture_tags')
                            if arch_tag and arch_tag != "无":
                                display_tag = arch_tag if isinstance(arch_tag, str) else ", ".join(arch_tag)
                                st.write(f"**架构层级:** {display_tag}")
                        with col2:
                            era_tag = paper.get('era_tags')
                            if era_tag and era_tag != "无":
                                display_tag = era_tag if isinstance(era_tag, str) else ", ".join(era_tag)
                                st.write(f"**量子时代:** {display_tag}")
                            
                            sim_tag = paper.get('simulation_tags')
                            if sim_tag and sim_tag != "无":
                                display_tag = sim_tag if isinstance(sim_tag, str) else ", ".join(sim_tag)
                                st.write(f"**线路模拟:** {display_tag}")
                        
                        if paper.get('main_contribution'):
                            st.write(f"**主要贡献:** {paper['main_contribution'][:200]}...")
    else:
        # 确定当前提供商和所需密钥
        key_map = {
            "openai": "OPENAI_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY",
            "gemini": "GEMINI_API_KEY"
        }
        api_key_name = key_map.get(ai_config["provider"], "API_KEY")
        
        st.error(f"❌ 请设置 {api_key_name} 环境变量")
        
        # 显示配置说明
        with st.expander("📖 配置说明"):
            st.markdown(f"""
            ### 当前AI提供商: {provider_name}
            
            **配置方法:**
            ```bash
            # 方法1: 设置环境变量
            export {api_key_name}=your_api_key
            
            # 方法2: 切换AI提供商
            export AI_PROVIDER=openai/deepseek/gemini
            export OPENAI_API_KEY=your_openai_key    # 如使用OpenAI
            export DEEPSEEK_API_KEY=your_deepseek_key # 如使用DeepSeek
            export GEMINI_API_KEY=your_gemini_key     # 如使用Gemini
            ```
            
            **支持的AI提供商:**
            - **OpenAI**: 设置 `AI_PROVIDER=openai` 和 `OPENAI_API_KEY`
            - **DeepSeek**: 设置 `AI_PROVIDER=deepseek` 和 `DEEPSEEK_API_KEY`
            - **Gemini**: 设置 `AI_PROVIDER=gemini` 和 `GEMINI_API_KEY`
            
            如未设置 `AI_PROVIDER`，默认使用 DeepSeek。
            """)

if __name__ == "__main__":
    main() 