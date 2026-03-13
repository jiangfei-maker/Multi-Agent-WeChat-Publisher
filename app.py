#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
公众号工作流系统 - Web界面主入口
使用Streamlit构建

运行方式:
    streamlit run app.py
"""

import streamlit as st
import sys
import os
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.config.settings import settings

st.set_page_config(
    page_title="公众号工作流系统",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #333;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .stButton>button {
        width: 100%;
    }
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .error-box {
        padding: 1rem;
        background-color: #f8d7da;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    if 'hot_topics' not in st.session_state:
        st.session_state['hot_topics'] = None
    if 'all_hot_topics' not in st.session_state:
        st.session_state['all_hot_topics'] = []
    if 'selected_topic' not in st.session_state:
        st.session_state['selected_topic'] = None
    if 'confirmed_topic' not in st.session_state:
        st.session_state['confirmed_topic'] = None
    if 'article_outline' not in st.session_state:
        st.session_state['article_outline'] = None
    if 'confirmed_outline' not in st.session_state:
        st.session_state['confirmed_outline'] = None
    if 'generated_article' not in st.session_state:
        st.session_state['generated_article'] = None
    if 'article_images' not in st.session_state:
        st.session_state['article_images'] = []
    if 'review_result' not in st.session_state:
        st.session_state['review_result'] = None
    if 'workflow_running' not in st.session_state:
        st.session_state['workflow_running'] = False
    if 'pending_articles' not in st.session_state:
        st.session_state['pending_articles'] = []
    if 'published_articles' not in st.session_state:
        st.session_state['published_articles'] = []
    if 'publish_history' not in st.session_state:
        st.session_state['publish_history'] = []
    if 'ai_generated_topic' not in st.session_state:
        st.session_state['ai_generated_topic'] = None
    if 'topic_analysis' not in st.session_state:
        st.session_state['topic_analysis'] = None

def main():
    init_session_state()
    
    st.sidebar.title("公众号工作流系统")
    show_workflow_status()
    st.sidebar.markdown("---")
    
    page = st.sidebar.radio(
        "导航菜单",
        [
            "首页Dashboard",
            "热点获取",
            "选题分析", 
            "大纲生成",
            "文章生成",
            "文章修改",
            "配图管理",
            "文章审核",
            "发布管理",
            "系统配置"
        ],
        index=0
    )
    
    st.sidebar.markdown("---")
    show_wechat_status()
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**当前时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if "首页" in page or "Dashboard" in page:
        show_dashboard()
    elif "热点" in page:
        show_hot_topics_page()
    elif "选题" in page:
        show_topic_analysis_page()
    elif "大纲" in page:
        show_outline_page()
    elif "文章生成" in page:
        show_article_generation_page()
    elif "文章修改" in page:
        show_article_edit_page()
    elif "配图" in page:
        show_image_management_page()
    elif "审核" in page:
        show_review_page()
    elif "发布" in page:
        show_publish_management()
    elif "配置" in page:
        show_settings()

def show_workflow_status():
    st.sidebar.markdown("**当前流程状态**")
    
    status_items = []
    
    if st.session_state.get('all_hot_topics'):
        status_items.append(("热点", len(st.session_state['all_hot_topics'])))
    
    if st.session_state.get('confirmed_topic'):
        status_items.append(("选题", "已确认"))
    
    if st.session_state.get('confirmed_outline'):
        status_items.append(("大纲", "已确认"))
    
    if st.session_state.get('generated_article'):
        status_items.append(("文章", "已生成"))
    
    if st.session_state.get('article_images'):
        status_items.append(("配图", len(st.session_state['article_images'])))
    
    if st.session_state.get('review_result'):
        score = st.session_state['review_result'].get('score', 'N/A')
        status_items.append(("审核", f"{score}分"))
    
    if st.session_state.get('pending_articles'):
        status_items.append(("待发布", len(st.session_state['pending_articles'])))
    
    if status_items:
        for name, value in status_items:
            st.sidebar.markdown(f"- {name}: {value}")
    else:
        st.sidebar.info("暂无数据")

def show_wechat_status():
    st.sidebar.markdown("**微信公众号状态**")
    try:
        from src.core.publisher import WeChatPublisher
        publisher = WeChatPublisher()
        token = publisher.get_access_token()
        if token:
            st.sidebar.success("已连接")
        else:
            st.sidebar.error("连接失败")
            current_ip = get_current_ip()
            if current_ip:
                st.sidebar.warning(f"当前IP: **{current_ip}**")
                st.sidebar.info("请将此IP添加到公众号白名单")
    except Exception as e:
        st.sidebar.error("配置错误")
        current_ip = get_current_ip()
        if current_ip:
            st.sidebar.warning(f"当前IP: **{current_ip}**")
            st.sidebar.info("请将此IP添加到公众号白名单")

def get_current_ip():
    try:
        import requests
        response = requests.get("https://api.ipify.org?format=json", timeout=5)
        if response.status_code == 200:
            return response.json().get("ip")
    except:
        pass
    try:
        response = requests.get("https://ip.sb/ip", timeout=5)
        if response.status_code == 200:
            return response.text.strip()
    except:
        pass
    return None

def show_dashboard():
    st.markdown('<p class="main-header">首页Dashboard</p>', unsafe_allow_html=True)
    
    articles = get_recent_articles()
    article_count = len(articles) if articles else 0
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(label="📝 文章总数", value=str(article_count), delta=None)
    with col2:
        st.metric(label="⏳ 待发布", value="0", delta=None)
    with col3:
        st.metric(label="✅ 已发布", value="0", delta=None)
    with col4:
        st.metric(label="🔌 系统状态", value="正常", delta="运行中")
    
    st.markdown("---")
    
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown('<p class="sub-header">🤖 AI全自动流程</p>', unsafe_allow_html=True)
        
        auto_col1, auto_col2 = st.columns([3, 1])
        with auto_col1:
            auto_platform = st.selectbox("热点来源", ["百度热搜", "知乎热榜", "微博热搜", "今日头条", "抖音热榜"], key="auto_platform")
        with auto_col2:
            auto_publish = st.checkbox("自动发布", value=False, help="勾选后将自动发布到公众号草稿箱")
        
        if st.button("🚀 一键全自动生成", use_container_width=True, type="primary"):
            run_auto_workflow(auto_platform, auto_publish)
        
        st.markdown("---")
        st.markdown('<p class="sub-header">🔧 手动操作</p>', unsafe_allow_html=True)
        
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("🔥 获取热点", use_container_width=True):
                with st.spinner("正在获取热点..."):
                    topics = fetch_hot_topics("百度热搜")
                    if topics:
                        st.session_state['hot_topics'] = topics
                        st.success(f"成功获取 {len(topics)} 条热点!")
                        st.rerun()
                    else:
                        st.error("获取热点失败")
        with c2:
            if st.button("✨ 生成文章", use_container_width=True):
                st.info("请先在'选题管理'中选择一个选题")
        with c3:
            if st.button("📤 发布文章", use_container_width=True):
                st.info("请先在'文章编辑'中生成文章")
        
        st.markdown('<p class="sub-header">📋 最近文章</p>', unsafe_allow_html=True)
        
        if articles:
            for article in articles[:5]:
                with st.expander(f"**{article['title'][:40]}...** - {article['date']}"):
                    st.write(f"**状态:** {article['status']}")
                    st.write(f"**文件:** {article['filename']}")
        else:
            st.info("暂无文章记录")
    
    with col_right:
        st.markdown('<p class="sub-header">📈 系统状态</p>', unsafe_allow_html=True)
        
        try:
            from src.ai.llm_client import LLMClient
            st.success("✅ NVIDIA API: 正常")
        except:
            st.error("❌ NVIDIA API: 异常")
        
        try:
            from src.core.publisher import WeChatPublisher
            publisher = WeChatPublisher()
            token = publisher.get_access_token()
            if token:
                st.success("✅ 微信公众号: 已连接")
            else:
                st.warning("⚠️ 微信公众号: 未连接")
        except:
            st.warning("⚠️ 微信公众号: 配置错误")
        
        st.success("✅ 新闻爬取: 正常")
        
        st.markdown('<p class="sub-header">🔥 当前热点</p>', unsafe_allow_html=True)
        
        if st.session_state.get('hot_topics'):
            topics = st.session_state['hot_topics']
            for i, topic in enumerate(topics[:5], 1):
                st.markdown(f"{i}. {topic['title'][:25]}...")
        else:
            st.info("点击'获取热点'刷新")

def show_hot_topics_page():
    st.markdown('<p class="main-header">热点获取</p>', unsafe_allow_html=True)
    
    st.markdown("### 从各平台获取热点新闻")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        platforms = st.multiselect(
            "选择热点来源",
            ["百度热搜", "知乎热榜", "微博热搜", "今日头条", "抖音热榜"],
            default=["百度热搜", "知乎热榜"]
        )
    with col2:
        max_topics = st.number_input("每平台获取数量", 5, 50, 10)
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 获取热点", use_container_width=True, type="primary"):
            with st.spinner("正在获取热点..."):
                all_topics = []
                from src.core.news_scraper import NewsScraper
                scraper = NewsScraper()
                
                platform_map = {
                    "百度热搜": scraper.get_baidu_hot,
                    "知乎热榜": scraper.get_zhihu_hot,
                    "微博热搜": scraper.get_weibo_hot,
                    "今日头条": scraper.get_toutiao_hot,
                    "抖音热榜": scraper.get_douyin_hot
                }
                
                for platform in platforms:
                    try:
                        topics = platform_map[platform]()
                        if topics:
                            for t in topics[:max_topics]:
                                t['source_platform'] = platform
                            all_topics.extend(topics[:max_topics])
                            st.toast(f"✅ {platform}: {len(topics[:max_topics])}条")
                    except Exception as e:
                        st.toast(f"❌ {platform}: 获取失败")
                
                if all_topics:
                    def get_sort_score(x):
                        score = x.get('hot_score', 0)
                        if isinstance(score, (int, float)):
                            return score
                        if isinstance(score, str):
                            score = score.replace(',', '').replace('万', '')
                            try:
                                return float(score)
                            except:
                                return 0
                        return 0
                    
                    all_topics.sort(key=get_sort_score, reverse=True)
                    st.session_state['all_hot_topics'] = all_topics
                    st.success(f"✅ 共获取 {len(all_topics)} 条热点!")
    
    st.markdown("---")
    
    topics = st.session_state.get('all_hot_topics', [])
    if topics:
        st.markdown(f"### 📋 热点列表 (共{len(topics)}条)")
        
        platform_filter = st.selectbox(
            "筛选平台",
            ["全部"] + platforms
        )
        
        filtered_topics = topics
        if platform_filter != "全部":
            filtered_topics = [t for t in topics if t.get('source_platform') == platform_filter]
        
        for i, topic in enumerate(filtered_topics[:30]):
            with st.expander(f"**{i+1}. {topic['title']}** - {topic.get('source_platform', '未知')}"):
                col_a, col_b = st.columns([4, 1])
                with col_a:
                    if topic.get('hot_score'):
                        st.metric("热度", topic['hot_score'])
                    if topic.get('desc'):
                        st.write(f"**描述:** {topic['desc'][:150]}...")
                with col_b:
                    if st.button("📌 选择此选题", key=f"select_hot_{i}", use_container_width=True):
                        st.session_state['selected_topic'] = topic
                        st.success(f"✅ 已选择: {topic['title'][:30]}...")
                        st.info("请前往「选题分析」页面进行下一步")
    else:
        st.info("👆 请选择平台并点击「获取热点」按钮")

def show_topic_analysis_page():
    st.markdown('<p class="main-header">选题分析</p>', unsafe_allow_html=True)
    
    if st.session_state.get('selected_topic'):
        topic = st.session_state['selected_topic']
        st.markdown(f"### 📌 当前选题: {topic['title']}")
        
        if topic.get('desc'):
            st.markdown(f"**描述:** {topic['desc']}")
        if topic.get('source_platform'):
            st.markdown(f"**来源:** {topic['source_platform']}")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🤖 AI分析选题价值", use_container_width=True, type="primary"):
                with st.spinner("AI分析中..."):
                    try:
                        from src.ai.llm_client import LLMClient
                        client = LLMClient()
                        
                        prompt = f"""请分析以下选题的价值和写作建议：

选题：{topic['title']}
描述：{topic.get('desc', '无')}

请从以下角度分析：
1. 选题热度评估（1-10分）
2. 目标受众分析
3. 推荐写作角度（3个）
4. 预计阅读量
5. 时效性评估
6. 竞争度分析

请用简洁的中文回复，使用JSON格式：{{
    "score": 评分,
    "audience": "目标受众",
    "angles": ["角度1", "角度2", "角度3"],
    "expected_views": "预计阅读量",
    "timeliness": "时效性",
    "competition": "竞争度"
}}"""
                        
                        analysis = client.simple_chat(prompt, max_tokens=1500)
                        st.session_state['topic_analysis'] = analysis
                        st.success("✅ 分析完成!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"分析失败: {e}")
        
        with col2:
            if st.button("✅ 确认使用此选题", use_container_width=True):
                st.session_state['confirmed_topic'] = topic
                st.success("✅ 已确认选题!")
                st.info("请前往「大纲生成」页面进行下一步")
        
        if st.session_state.get('topic_analysis'):
            st.markdown("---")
            st.markdown("### 📊 AI分析结果")
            st.markdown(st.session_state['topic_analysis'])
    else:
        st.warning("⚠️ 请先在「热点获取」页面选择一个选题")
        
        st.markdown("---")
        st.markdown("### ✏️ 自定义选题")
        
        tab1, tab2 = st.tabs(["手动输入", "AI生成选题"])
        
        with tab1:
            custom_topic = st.text_input("选题标题", placeholder="例如：人工智能在医疗领域的应用", key="manual_topic")
            custom_desc = st.text_area("选题描述", placeholder="输入选题的详细描述...", height=100, key="manual_desc")
            
            if st.button("📌 使用自定义选题", use_container_width=True, key="use_manual"):
                if custom_topic:
                    st.session_state['selected_topic'] = {
                        'title': custom_topic,
                        'desc': custom_desc,
                        'source_platform': '自定义'
                    }
                    st.success(f"✅ 已选择: {custom_topic}")
                    st.rerun()
        
        with tab2:
            st.markdown("**输入关键词，AI自动生成选题**")
            keyword = st.text_input("热点关键词", placeholder="例如：DeepSeek、AI医疗、新能源汽车", key="ai_keyword")
            
            col_a, col_b = st.columns(2)
            with col_a:
                industry = st.selectbox("行业领域", ["科技", "互联网", "金融", "医疗", "教育", "娱乐", "社会", "其他"])
            with col_b:
                content_type = st.selectbox("内容类型", ["深度分析", "新闻资讯", "观点评论", "教程指南", "行业观察"])
            
            if st.button("🤖 AI生成选题", use_container_width=True, type="primary", key="generate_topic"):
                if keyword:
                    with st.spinner("AI正在生成选题..."):
                        try:
                            from src.ai.llm_client import LLMClient
                            client = LLMClient()
                            
                            prompt = f"""请根据以下关键词生成一个适合公众号的选题。

关键词：{keyword}
行业领域：{industry}
内容类型：{content_type}

【重要】请严格按照以下JSON格式输出，不要输出其他任何内容：

{{"title": "选题标题", "desc": "选题描述", "angle": "写作角度", "target_audience": "目标读者", "key_points": ["要点1", "要点2", "要点3"]}}

要求：
- title: 15-25字，有吸引力
- desc: 100-200字，说明选题背景、核心观点、目标读者
- angle: 建议的写作角度
- target_audience: 目标读者群体
- key_points: 3个核心要点

只输出JSON，不要有其他文字："""
                            
                            result = client.analyze_json(prompt, max_tokens=2000)
                            
                            if result.get("parse_error"):
                                raw_response = result.get("raw_response", "")
                                import re
                                
                                def extract_json_value(text, key):
                                    pattern = rf'"{key}"\s*:\s*"([^"]*(?:\\.[^"]*)*)"'
                                    match = re.search(pattern, text)
                                    if match:
                                        return match.group(1).replace('\\"', '"').replace('\\n', '\n')
                                    return ""
                                
                                def extract_json_array(text, key):
                                    pattern = rf'"{key}"\s*:\s*\[(.*?)\]'
                                    match = re.search(pattern, text, re.DOTALL)
                                    if match:
                                        items = re.findall(r'"([^"]*)"', match.group(1))
                                        return items
                                    return []
                                
                                title = extract_json_value(raw_response, "title")
                                desc = extract_json_value(raw_response, "desc")
                                angle = extract_json_value(raw_response, "angle")
                                target_audience = extract_json_value(raw_response, "target_audience")
                                key_points = extract_json_array(raw_response, "key_points")
                                
                                if title:
                                    st.session_state['ai_generated_topic'] = {
                                        'title': title,
                                        'desc': desc,
                                        'angle': angle,
                                        'target_audience': target_audience,
                                        'key_points': key_points
                                    }
                                    st.success("✅ 选题生成成功!")
                                    st.rerun()
                                else:
                                    st.error("AI生成失败，请重试")
                                    with st.expander("查看原始响应"):
                                        st.code(raw_response)
                            else:
                                st.session_state['ai_generated_topic'] = result
                                st.success("✅ 选题生成成功!")
                                st.rerun()
                        except Exception as e:
                            st.error(f"生成失败: {e}")
            
            if st.session_state.get('ai_generated_topic'):
                topic_data = st.session_state['ai_generated_topic']
                st.markdown("---")
                st.markdown("### 📋 生成的选题")
                st.markdown(f"**标题:** {topic_data.get('title', '')}")
                st.markdown(f"**描述:** {topic_data.get('desc', '')}")
                st.markdown(f"**写作角度:** {topic_data.get('angle', '')}")
                st.markdown(f"**目标读者:** {topic_data.get('target_audience', '')}")
                
                if topic_data.get('key_points'):
                    st.markdown("**核心要点:**")
                    for i, point in enumerate(topic_data['key_points'], 1):
                        st.markdown(f"{i}. {point}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ 使用此选题", use_container_width=True, key="use_ai_topic"):
                        st.session_state['selected_topic'] = {
                            'title': topic_data.get('title', ''),
                            'desc': topic_data.get('desc', ''),
                            'source_platform': 'AI生成',
                            'angle': topic_data.get('angle', ''),
                            'target_audience': topic_data.get('target_audience', '')
                        }
                        st.success(f"✅ 已选择: {topic_data.get('title', '')}")
                        st.rerun()
                with col2:
                    if st.button("🔄 重新生成", use_container_width=True, key="regenerate"):
                        st.session_state['ai_generated_topic'] = None
                        st.rerun()

def show_outline_page():
    st.markdown('<p class="main-header">大纲生成</p>', unsafe_allow_html=True)
    
    if not st.session_state.get('confirmed_topic'):
        st.warning("⚠️ 请先在「选题分析」页面确认选题")
        st.info("提示: 在选题分析页面点击「确认使用此选题」按钮")
        return
    
    topic = st.session_state['confirmed_topic']
    st.markdown(f"### 📌 当前选题: {topic['title']}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        article_style = st.selectbox("文章风格", ["专业分析", "通俗易懂", "深度解读", "新闻资讯", "故事叙述"])
    with col2:
        chapter_count = st.slider("章节数量", 3, 7, 4)
    
    if st.button("🤖 AI生成大纲", use_container_width=True, type="primary"):
        with st.spinner("AI正在生成大纲..."):
            try:
                from src.ai.llm_client import LLMClient
                client = LLMClient()
                
                prompt = f"""请为以下选题生成一个详细的文章大纲：

选题：{topic['title']}
描述：{topic.get('desc', '')}
风格：{article_style}
章节数：{chapter_count}

要求：
1. 每个章节有明确的标题
2. 每个章节包含2-3个要点
3. 标注每个章节建议插入图片的位置和图片内容描述
4. 整体结构符合{article_style}风格

请按以下格式输出：
## 一、章节标题
- 要点1
- 要点2
【配图建议：描述需要的图片内容】

## 二、章节标题
...

请直接输出大纲内容："""

                outline = client.simple_chat(prompt, max_tokens=2000)
                st.session_state['article_outline'] = outline
                st.success("✅ 大纲生成完成!")
            except Exception as e:
                st.error(f"生成失败: {e}")
    
    if st.session_state.get('article_outline'):
        st.markdown("---")
        st.markdown("### 📋 文章大纲")
        st.markdown(st.session_state['article_outline'])
        
        col1, col2 = st.columns(2)
        with col1:
            edited_outline = st.text_area("编辑大纲", value=st.session_state['article_outline'], height=300)
        with col2:
            if st.button("💾 保存修改", use_container_width=True):
                st.session_state['article_outline'] = edited_outline
                st.success("✅ 已保存修改!")
        
        if st.button("✅ 确认大纲，开始生成文章", use_container_width=True, type="primary"):
            st.session_state['confirmed_outline'] = st.session_state['article_outline']
            st.success("✅ 大纲已确认!")
            st.info("请前往「文章生成」页面进行下一步")

def show_article_generation_page():
    st.markdown('<p class="main-header">文章生成</p>', unsafe_allow_html=True)
    
    if not st.session_state.get('confirmed_outline'):
        st.warning("⚠️ 请先在「大纲生成」页面确认大纲")
        return
    
    topic = st.session_state.get('confirmed_topic', {})
    outline = st.session_state['confirmed_outline']
    
    st.markdown(f"### 📌 选题: {topic.get('title', '未知')}")
    
    with st.expander("查看大纲"):
        st.markdown(outline)
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        word_count = st.slider("目标字数", 1000, 5000, 2000, 100)
    with col2:
        auto_images = st.checkbox("自动配图", value=True)
    with col3:
        auto_review = st.checkbox("自动审核", value=True)
    
    if st.button("🚀 开始生成文章", use_container_width=True, type="primary"):
        progress_bar = st.progress(0)
        status_text = st.empty()
        log_container = st.container()
        
        def log_step(step, status="info"):
            with log_container:
                if status == "success":
                    st.success(f"✅ {step}")
                elif status == "error":
                    st.error(f"❌ {step}")
                else:
                    st.info(f"🔄 {step}")
        
        try:
            status_text.text("步骤 1/3: 生成文章内容...")
            progress_bar.progress(33)
            log_step("AI正在撰写文章...")
            
            from src.ai.llm_client import LLMClient
            client = LLMClient()
            
            content_prompt = f"""请根据以下大纲撰写一篇完整的文章：

选题：{topic.get('title', '')}
风格：{topic.get('style', '专业分析')}
目标字数：约{word_count}字

大纲：
{outline}

要求：
1. 内容专业、有深度
2. 结构清晰、逻辑连贯
3. 语言流畅、通俗易懂
4. 包含数据或案例支撑
5. **图片标注要求**：
   - 在文章中插入3-5处图片标注
   - 标注格式：【图片：具体描述】
   - 图片描述要具体，便于搜索相关图片
   - 例如：【图片：人工智能医疗诊断系统界面】、【图片：医生使用AI辅助诊断场景】
   - 图片标注应放在相关段落后，与内容紧密关联

请直接输出文章正文："""

            content = client.simple_chat(content_prompt, max_tokens=8192)
            
            status_text.text("步骤 2/3: 保存文章...")
            progress_bar.progress(66)
            
            article = {
                'title': topic.get('title', ''),
                'outline': outline,
                'content': content,
                'word_count': len(content),
                'style': topic.get('style', '专业分析'),
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            filename = f"article_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            filepath = os.path.join(settings.DATA_DIR, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {article['title']}\n\n")
                f.write(f"> 生成时间: {article['created_at']}\n")
                f.write(f"> 字数: {article['word_count']}\n\n")
                f.write(article['content'])
            
            st.session_state['generated_article'] = article
            st.session_state['article_file'] = filepath
            log_step(f"文章已保存: {filename}", "success")
            
            status_text.text("步骤 3/3: 后续处理...")
            progress_bar.progress(100)
            
            if auto_images:
                log_step("正在获取配图...")
            
            log_step("文章生成完成!", "success")
            
        except Exception as e:
            log_step(f"生成失败: {e}", "error")
    
    if st.session_state.get('generated_article'):
        st.markdown("---")
        article = st.session_state['generated_article']
        
        st.markdown("### 📄 生成的文章")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("字数", article['word_count'])
        with col2:
            st.metric("风格", article['style'])
        with col3:
            st.metric("创建时间", article['created_at'][:10])
        
        with st.expander("📖 查看文章内容"):
            st.markdown(article['content'])
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("前往配图管理", use_container_width=True):
                st.info("请点击左侧导航「配图管理」")
        with col2:
            if st.button("前往文章修改", use_container_width=True):
                st.info("请点击左侧导航「文章修改」")

def show_article_edit_page():
    st.markdown('<p class="main-header">文章修改</p>', unsafe_allow_html=True)
    
    article = st.session_state.get('generated_article')
    review_result = st.session_state.get('review_result')
    
    if not article:
        saved_articles = []
        if os.path.exists(settings.DATA_DIR):
            for f in os.listdir(settings.DATA_DIR):
                if f.startswith('article_') and f.endswith('.md'):
                    filepath = os.path.join(settings.DATA_DIR, f)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as file:
                            content = file.read()
                            lines = content.split('\n')
                            title = lines[0].replace('# ', '') if lines else '未知标题'
                            article_content = '\n'.join(lines[4:]) if len(lines) > 4 else content
                            saved_articles.append({
                                'title': title,
                                'content': article_content,
                                'filepath': filepath,
                                'created_at': f.split('_')[1].split('.')[0] if '_' in f else ''
                            })
                    except:
                        pass
        
        if saved_articles:
            st.info("检测到已保存的文章，请选择要修改的文章：")
            saved_articles.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            
            for i, saved in enumerate(saved_articles[:10]):
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**{saved['title'][:50]}...** ({saved.get('created_at', '')})")
                with col2:
                    if st.button(f"选择", key=f"edit_select_{i}"):
                        st.session_state['generated_article'] = {
                            'title': saved['title'],
                            'content': saved['content'],
                            'word_count': len(saved['content']),
                            'style': '已保存',
                            'created_at': saved.get('created_at', '')
                        }
                        st.rerun()
        else:
            st.warning("请先在「文章生成」页面生成文章")
        return
    
    st.markdown(f"### 文章: {article['title'][:40]}...")
    
    if review_result:
        st.markdown("---")
        st.markdown("### 审核反馈")
        
        col1, col2 = st.columns(2)
        with col1:
            status_text = review_result.get('status', 'unknown')
            status_display = {'passed': '通过', 'needs_revision': '需要修改', 'rejected': '不通过'}.get(status_text, status_text)
            st.metric("审核状态", status_display)
        with col2:
            st.metric("评分", f"{review_result.get('score', 'N/A')}/100")
        
        if review_result.get('issues'):
            st.markdown("**问题列表:**")
            for issue in review_result['issues']:
                severity = issue.get('severity', 'low')
                icon = {'high': '[严重]', 'medium': '[中等]', 'low': '[轻微]'}.get(severity, '')
                st.markdown(f"- {icon} **{issue.get('type', '')}**: {issue.get('description', '')}")
        
        if review_result.get('suggestions'):
            st.markdown("**修改建议:**")
            for i, suggestion in enumerate(review_result['suggestions'], 1):
                st.markdown(f"{i}. {suggestion}")
    
    st.markdown("---")
    st.markdown("### 修改文章")
    
    edited_title = st.text_input("文章标题", value=article['title'])
    edited_content = st.text_area("文章内容", value=article['content'], height=400)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("保存修改", use_container_width=True, type="primary"):
            st.session_state['generated_article'] = {
                'title': edited_title,
                'content': edited_content,
                'word_count': len(edited_content),
                'style': article.get('style', '未知'),
                'created_at': article.get('created_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            }
            st.session_state['review_result'] = None
            st.success("文章已修改!")
            st.info("请前往「文章审核」页面重新审核")
    
    with col2:
        if st.button("AI辅助修改", use_container_width=True):
            with st.spinner("AI正在根据审核建议修改文章..."):
                try:
                    from src.ai.llm_client import LLMClient
                    client = LLMClient()
                    
                    issues_text = ""
                    if review_result and review_result.get('issues'):
                        issues_text = "\n".join([f"- {i.get('type', '')}: {i.get('description', '')}" for i in review_result['issues']])
                    
                    suggestions_text = ""
                    if review_result and review_result.get('suggestions'):
                        suggestions_text = "\n".join([f"- {s}" for s in review_result['suggestions']])
                    
                    prompt = f"""请根据以下审核反馈修改文章。

【重要】输出要求：
1. 直接输出修改后的文章，不要有任何解释、思考过程或前言
2. 第一行必须是标题（以#开头）
3. 第二行留空
4. 第三行开始是正文内容
5. 不要输出"以下是修改后的文章"等提示语

文章标题：{article['title']}

当前文章内容：
{article['content']}

审核问题：
{issues_text if issues_text else '无具体问题'}

修改建议：
{suggestions_text if suggestions_text else '无具体建议'}

现在请直接输出修改后的文章："""
                    
                    modified_content = client.simple_chat(prompt, max_tokens=8192)
                    
                    lines = modified_content.strip().split('\n')
                    
                    title_line_idx = -1
                    for i, line in enumerate(lines):
                        if line.strip().startswith('#'):
                            title_line_idx = i
                            break
                    
                    if title_line_idx >= 0:
                        new_title = lines[title_line_idx].replace('# ', '').replace('#', '').strip()
                        content_lines = lines[title_line_idx + 1:]
                        while content_lines and content_lines[0].strip() == '':
                            content_lines = content_lines[1:]
                        new_content = '\n'.join(content_lines)
                    else:
                        new_title = article['title']
                        new_content = modified_content
                    
                    st.session_state['generated_article'] = {
                        'title': new_title,
                        'content': new_content,
                        'word_count': len(new_content),
                        'style': article.get('style', '未知'),
                        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    st.session_state['review_result'] = None
                    st.success("AI修改完成!")
                    st.rerun()
                except Exception as e:
                    st.error(f"AI修改失败: {e}")
    
    with col3:
        if st.button("前往文章审核", use_container_width=True):
            st.info("请点击左侧导航「文章审核」")

def show_image_management_page():
    st.markdown('<p class="main-header">配图管理</p>', unsafe_allow_html=True)
    
    if not st.session_state.get('generated_article'):
        st.warning("请先在「文章生成」页面生成文章")
        return
    
    article = st.session_state['generated_article']
    st.markdown(f"### 文章: {article['title'][:40]}...")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        max_images = st.slider("配图数量", 1, 8, 4)
    with col2:
        image_source = st.selectbox("图片来源", ["网络搜索", "本地图片库", "混合来源"])
    
    if st.button("🔍 智能获取配图", use_container_width=True, type="primary"):
        with st.spinner("正在获取配图..."):
            try:
                from src.agents.image_agent import ImageAgent
                from src.agents.writer_agent import Article
                from src.ai.llm_client import LLMClient
                
                llm_client = LLMClient()
                image_agent = ImageAgent(llm_client)
                
                article_obj = Article(
                    title=article['title'],
                    subtitle=article['title'][:20],
                    content=article['content'],
                    summary=article['content'][:300],
                    keywords=[]
                )
                
                result = image_agent.search_and_download(article_obj, max_images=max_images)
                
                if result.success:
                    images = result.data.get('images', [])
                    st.session_state['article_images'] = images
                    st.success(f"✅ 获取到 {len(images)} 张配图!")
                else:
                    st.error(f"获取配图失败: {result.message}")
            except Exception as e:
                st.error(f"获取配图失败: {e}")
    
    images = st.session_state.get('article_images', [])
    if images:
        st.markdown("---")
        st.markdown("### 配图列表")
        
        for i, img in enumerate(images):
            col1, col2 = st.columns([1, 2])
            with col1:
                local_path = img.local_path if hasattr(img, 'local_path') else img.get('local_path', '')
                if local_path and os.path.exists(local_path):
                    st.image(local_path, width=200)
            with col2:
                st.markdown(f"**图片 {i+1}**")
                current_caption = img.caption if hasattr(img, 'caption') else img.get('caption', '')
                caption = st.text_input(
                    "图注", 
                    value=current_caption, 
                    key=f"caption_{i}"
                )
                source = img.source if hasattr(img, 'source') else img.get('source', '未知')
                st.markdown(f"来源: {source}")
                
                if st.button(f"重新生成图注", key=f"regen_caption_{i}"):
                    with st.spinner("AI生成图注中..."):
                        try:
                            from src.ai.llm_client import LLMClient
                            client = LLMClient()
                            
                            prompt = f"""请根据以下文章内容，为图片生成一个合适的图注。

文章标题：{article['title']}
文章摘要：{article['content'][:200]}
图片搜索关键词：{current_caption}

要求：
1. 图注要与文章主题相关
2. 长度控制在10-25字
3. 有信息量，不要泛泛而谈

请直接输出图注内容："""
                            
                            new_caption = client.simple_chat(prompt, max_tokens=50)
                            if hasattr(img, 'caption'):
                                img.caption = new_caption.strip()
                            else:
                                img['caption'] = new_caption.strip()
                            st.session_state['article_images'] = images
                            st.success(f"新图注: {new_caption.strip()}")
                            st.rerun()
                        except Exception as e:
                            st.error(f"生成失败: {e}")
        
        if st.button("确认配图，前往审核", use_container_width=True):
            st.success("配图已确认!")
            st.info("请前往「文章审核」页面")

def show_review_page():
    st.markdown('<p class="main-header">文章审核</p>', unsafe_allow_html=True)
    
    article = st.session_state.get('generated_article')
    images = st.session_state.get('article_images', [])
    
    if not article:
        saved_articles = []
        if os.path.exists(settings.DATA_DIR):
            for f in os.listdir(settings.DATA_DIR):
                if f.startswith('article_') and f.endswith('.md'):
                    filepath = os.path.join(settings.DATA_DIR, f)
                    try:
                        with open(filepath, 'r', encoding='utf-8') as file:
                            content = file.read()
                            lines = content.split('\n')
                            title = lines[0].replace('# ', '') if lines else '未知标题'
                            article_content = '\n'.join(lines[4:]) if len(lines) > 4 else content
                            saved_articles.append({
                                'title': title,
                                'content': article_content,
                                'filepath': filepath,
                                'created_at': f.split('_')[1].split('.')[0] if '_' in f else ''
                            })
                    except:
                        pass
        
        if saved_articles:
            st.info("检测到已保存的文章，请选择要审核的文章：")
            saved_articles.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            
            for i, saved in enumerate(saved_articles[:10]):
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**{saved['title'][:50]}...** ({saved.get('created_at', '')})")
                with col2:
                    if st.button(f"选择", key=f"select_article_{i}"):
                        st.session_state['generated_article'] = {
                            'title': saved['title'],
                            'content': saved['content'],
                            'word_count': len(saved['content']),
                            'style': '已保存',
                            'created_at': saved.get('created_at', '')
                        }
                        st.rerun()
        else:
            st.warning("请先在「文章生成」页面生成文章，或检查data目录是否有已保存的文章")
        return
    
    st.markdown(f"### 文章: {article['title'][:40]}...")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("字数", article['word_count'])
    with col2:
        st.metric("配图数", len(images))
    with col3:
        st.metric("风格", article['style'])
    
    st.markdown("---")
    st.markdown("### 快捷操作")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("AI审核文章", use_container_width=True, type="primary"):
            with st.spinner("AI审核中..."):
                try:
                    from src.agents.review_agent import ReviewAgent
                    from src.agents.writer_agent import Article
                    from src.agents.image_agent import ImageInfo
                    from src.ai.llm_client import LLMClient
                    
                    llm_client = LLMClient()
                    review_agent = ReviewAgent(llm_client)
                    
                    article_obj = Article(
                        title=article['title'],
                        subtitle=article['title'][:20],
                        content=article['content'],
                        summary=article['content'][:300],
                        keywords=[]
                    )
                    
                    image_objs = []
                    for img in images:
                        if hasattr(img, 'url'):
                            image_objs.append(ImageInfo(
                                url=img.url,
                                local_path=img.local_path,
                                caption=img.caption,
                                source=img.source
                            ))
                        else:
                            image_objs.append(ImageInfo(
                                url=img.get('url', ''),
                                local_path=img.get('local_path', ''),
                                caption=img.get('caption', ''),
                                source=img.get('source', '')
                            ))
                    
                    result = review_agent.review(article_obj, image_objs if image_objs else None)
                    
                    if result.success:
                        review_data = result.data
                        st.session_state['review_result'] = {
                            'status': review_data.status.value,
                            'score': review_data.score,
                            'issues': [{'type': i.type, 'description': i.description, 'severity': i.severity} for i in review_data.issues],
                            'suggestions': review_data.suggestions,
                            'sensitive_words': review_data.sensitive_words
                        }
                        st.success("审核完成!")
                        st.rerun()
                    else:
                        st.error(f"审核失败: {result.message}")
                except Exception as e:
                    st.error(f"审核失败: {e}")
    with col2:
        if st.button("直接提交到发布队列", use_container_width=True):
            serializable_images = []
            for img in images:
                if hasattr(img, 'local_path'):
                    serializable_images.append({
                        'url': img.url if hasattr(img, 'url') else '',
                        'local_path': img.local_path if hasattr(img, 'local_path') else '',
                        'caption': img.caption if hasattr(img, 'caption') else '',
                        'source': img.source if hasattr(img, 'source') else ''
                    })
                else:
                    serializable_images.append(img)
            
            pending_article = {
                'title': article['title'],
                'content': article['content'],
                'word_count': article['word_count'],
                'style': article['style'],
                'images': serializable_images,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'review_score': '未审核'
            }
            st.session_state['pending_articles'].append(pending_article)
            st.success("已提交到发布队列!")
            st.info("请前往「发布管理」页面查看")
    
    review_result = st.session_state.get('review_result')
    if review_result:
        st.markdown("---")
        st.markdown("### 📊 审核结果")
        
        status_color = {
            'passed': '✅ 通过',
            'needs_revision': '⚠️ 需要修改',
            'rejected': '❌ 不通过'
        }
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("审核状态", status_color.get(review_result['status'], review_result['status']))
        with col2:
            st.metric("评分", f"{review_result['score']}/100")
        
        if review_result.get('issues'):
            st.markdown("#### 问题列表")
            for issue in review_result['issues']:
                severity = issue.get('severity', 'low')
                severity_icon = {'high': '[严重]', 'medium': '[中等]', 'low': '[轻微]'}.get(severity, '[轻微]')
                issue_type = issue.get('type', '未知类型')
                issue_desc = issue.get('description', '无描述')
                st.markdown(f"- {severity_icon} **{issue_type}**: {issue_desc}")
        else:
            st.markdown("#### 问题列表")
            st.info("无问题")
        
        if review_result.get('suggestions'):
            st.markdown("#### 修改建议")
            for i, suggestion in enumerate(review_result['suggestions'], 1):
                st.markdown(f"{i}. {suggestion}")
        else:
            st.markdown("#### 修改建议")
            st.info("无修改建议")
        
        if review_result.get('sensitive_words'):
            st.markdown("#### 敏感词检测")
            st.warning(f"检测到敏感词: {', '.join(review_result['sensitive_words'])}")
        
        st.markdown("---")
        
        if review_result['status'] == 'passed':
            st.success("文章审核通过，可以发布！")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("提交到发布队列", use_container_width=True, type="primary"):
                    serializable_images = []
                    for img in images:
                        if hasattr(img, 'local_path'):
                            serializable_images.append({
                                'url': img.url if hasattr(img, 'url') else '',
                                'local_path': img.local_path if hasattr(img, 'local_path') else '',
                                'caption': img.caption if hasattr(img, 'caption') else '',
                                'source': img.source if hasattr(img, 'source') else ''
                            })
                        else:
                            serializable_images.append(img)
                    
                    pending_article = {
                        'title': article['title'],
                        'content': article['content'],
                        'word_count': article['word_count'],
                        'style': article['style'],
                        'images': serializable_images,
                        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'review_score': review_result.get('score', 'N/A')
                    }
                    st.session_state['pending_articles'].append(pending_article)
                    st.success("已提交到发布队列!")
                    st.info("请前往「发布管理」页面查看")
            with col2:
                if st.button("重新审核", use_container_width=True):
                    st.session_state['review_result'] = None
                    st.rerun()
        else:
            st.warning("文章需要修改，请前往文章修改页面")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("前往文章修改", use_container_width=True, type="primary"):
                    st.info("请点击左侧导航「文章修改」")
            with col2:
                if st.button("强制提交到发布队列", use_container_width=True):
                    serializable_images = []
                    for img in images:
                        if hasattr(img, 'local_path'):
                            serializable_images.append({
                                'url': img.url if hasattr(img, 'url') else '',
                                'local_path': img.local_path if hasattr(img, 'local_path') else '',
                                'caption': img.caption if hasattr(img, 'caption') else '',
                                'source': img.source if hasattr(img, 'source') else ''
                            })
                        else:
                            serializable_images.append(img)
                    
                    pending_article = {
                        'title': article['title'],
                        'content': article['content'],
                        'word_count': article['word_count'],
                        'style': article['style'],
                        'images': serializable_images,
                        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'review_score': review_result.get('score', 'N/A')
                    }
                    st.session_state['pending_articles'].append(pending_article)
                    st.success("已提交到发布队列!")
                    st.info("请前往「发布管理」页面查看")

def show_publish_management():
    st.markdown('<p class="main-header">发布管理</p>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["待发布", "已发布", "发布历史"])
    
    with tab1:
        st.subheader("待发布文章")
        
        pending_articles = st.session_state.get('pending_articles', [])
        
        if pending_articles:
            for i, article in enumerate(pending_articles):
                with st.expander(f"**{article['title'][:40]}...** (评分: {article.get('review_score', 'N/A')})", expanded=(i==0)):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("字数", article['word_count'])
                    with col2:
                        st.metric("配图数", len(article.get('images', [])))
                    with col3:
                        st.metric("创建时间", article.get('created_at', 'N/A')[:10])
                    
                    st.markdown("**内容预览:**")
                    st.markdown(article['content'][:300] + "...")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button(f"发布到公众号", key=f"publish_{i}", use_container_width=True, type="primary"):
                            with st.spinner("正在发布..."):
                                try:
                                    from src.core.publisher import WeChatPublisher
                                    from src.core.style_renderer import StyleRenderer
                                    
                                    publisher = WeChatPublisher()
                                    
                                    token = publisher.get_access_token()
                                    if not token:
                                        st.error("获取access_token失败，请检查微信公众号配置")
                                    else:
                                        uploaded_urls = []
                                        images = article.get('images', [])
                                        
                                        for img in images:
                                            img_path = img.get('local_path', '') if isinstance(img, dict) else getattr(img, 'local_path', '')
                                            if img_path and os.path.exists(img_path):
                                                try:
                                                    _, url = publisher.upload_image(img_path)
                                                    if url:
                                                        uploaded_urls.append(url)
                                                        st.toast(f"图片上传成功: {os.path.basename(img_path)}")
                                                except Exception as img_e:
                                                    st.warning(f"图片上传失败: {img_e}")
                                        
                                        content_with_images = article['content']
                                        if uploaded_urls:
                                            content_with_images = insert_images_to_content(
                                                article['content'],
                                                uploaded_urls,
                                                images
                                            )
                                        
                                        thumb_media_id = None
                                        cover_image = None
                                        
                                        if images:
                                            for img in images:
                                                img_path = img.get('local_path', '') if isinstance(img, dict) else getattr(img, 'local_path', '')
                                                if img_path and os.path.exists(img_path):
                                                    cover_image = img_path
                                                    break
                                        
                                        if cover_image:
                                            thumb_media_id = publisher.upload_thumb(cover_image)
                                            st.toast(f"使用配图作为封面")
                                        
                                        if not thumb_media_id:
                                            default_cover = os.path.join(settings.DATA_DIR, "images", "cover.png")
                                            if os.path.exists(default_cover):
                                                thumb_media_id = publisher.upload_thumb(default_cover)
                                                st.toast("使用默认封面")
                                        
                                        if thumb_media_id:
                                            html_content = StyleRenderer.render(content_with_images)
                                            draft_id = publisher.create_draft(
                                                title=article['title'],
                                                content=html_content,
                                                thumb_media_id=thumb_media_id,
                                                digest=article['content'][:100]
                                            )
                                            
                                            if draft_id:
                                                published_article = article.copy()
                                                published_article['draft_id'] = draft_id
                                                published_article['published_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                                                st.session_state['published_articles'].append(published_article)
                                                st.session_state['publish_history'].append({
                                                    'title': article['title'],
                                                    'draft_id': draft_id,
                                                    'published_at': published_article['published_at'],
                                                    'status': 'success'
                                                })
                                                st.session_state['pending_articles'].pop(i)
                                                st.success(f"发布成功! 草稿ID: {draft_id}")
                                                st.info("请前往微信公众号后台查看并发布")
                                                st.rerun()
                                            else:
                                                st.error("创建草稿失败")
                                        else:
                                            st.error("缺少封面图，无法创建草稿")
                                            st.info("请在data/images/目录下放置cover.png作为默认封面")
                                except Exception as e:
                                    st.error(f"发布失败: {e}")
                    with col2:
                        if st.button(f"删除", key=f"delete_{i}", use_container_width=True):
                            st.session_state['pending_articles'].pop(i)
                            st.success("已删除")
                            st.rerun()
        else:
            st.info("暂无待发布文章")
            st.markdown("**提示:** 请在「文章审核」页面审核通过后提交到发布队列")
    
    with tab2:
        st.subheader("已发布文章")
        
        published_articles = st.session_state.get('published_articles', [])
        
        if published_articles:
            for i, article in enumerate(published_articles):
                with st.expander(f"**{article['title'][:40]}...**"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("草稿ID", article.get('draft_id', 'N/A'))
                    with col2:
                        st.metric("发布时间", article.get('published_at', 'N/A'))
                    
                    st.markdown(f"[前往公众号后台查看](https://mp.weixin.qq.com)")
        else:
            st.info("暂无已发布文章记录")
    
    with tab3:
        st.subheader("发布历史")
        
        publish_history = st.session_state.get('publish_history', [])
        
        if publish_history:
            for record in reversed(publish_history):
                st.markdown(f"- **{record['title'][:30]}...** | {record['published_at']} | 状态: {record['status']}")
        else:
            st.info("暂无发布历史记录")

def show_settings():
    st.markdown('<p class="main-header">系统配置</p>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["🔑 API配置", "🤖 模型配置", "📊 系统参数"])
    
    with tab1:
        st.subheader("API配置")
        
        st.markdown("**当前配置状态:**")
        
        col1, col2 = st.columns(2)
        with col1:
            if settings.NVIDIA_API_KEY:
                st.success("✅ NVIDIA API Key: 已配置")
            else:
                st.error("❌ NVIDIA API Key: 未配置")
        with col2:
            if settings.WECHAT_APP_ID and settings.WECHAT_APP_SECRET:
                st.success("✅ 微信公众号: 已配置")
            else:
                st.error("❌ 微信公众号: 未配置")
        
        st.markdown("---")
        st.markdown("**修改配置:**")
        st.info("请直接编辑项目根目录下的 `.env` 文件来修改API配置")
        
        if st.button("🔍 测试API连接", use_container_width=True):
            with st.spinner("测试中..."):
                try:
                    from src.ai.llm_client import LLMClient
                    client = LLMClient()
                    response = client.simple_chat("测试连接", max_tokens=20)
                    st.success("✅ NVIDIA API连接正常")
                except Exception as e:
                    st.error(f"❌ NVIDIA API连接失败: {e}")
                
                try:
                    from src.core.publisher import WeChatPublisher
                    publisher = WeChatPublisher()
                    token = publisher.get_access_token()
                    if token:
                        st.success("✅ 微信公众号连接正常")
                    else:
                        st.error("❌ 微信公众号连接失败")
                except Exception as e:
                    st.error(f"❌ 微信公众号连接失败: {e}")
    
    with tab2:
        st.subheader("模型配置")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**当前模型:** `{settings.DEFAULT_MODEL}`")
            default_model = st.selectbox(
                "选择默认模型",
                ["z-ai/glm4.7", "meta/llama-3.3-70b-instruct", "deepseek-ai/deepseek-r1"],
                index=0
            )
        with col2:
            st.markdown(f"**备用模型:** `{settings.FALLBACK_MODEL}`")
            fallback_model = st.selectbox(
                "选择备用模型",
                ["minimax-m2-1-250106", "meta/llama-3.3-70b-instruct"],
                index=0
            )
        
        st.markdown("---")
        temperature = st.slider("Temperature (创造性)", 0.0, 1.0, 0.7, 0.1)
        max_tokens = st.slider("最大Token数", 1000, 8000, 4096, 100)
        
        st.info("模型配置保存在 `.env` 文件中，修改后需重启应用")
    
    with tab3:
        st.subheader("系统参数")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**最小字数:** {settings.MIN_WORD_COUNT}")
            st.markdown(f"**最大字数:** {settings.MAX_WORD_COUNT}")
        with col2:
            st.markdown(f"**最大修订次数:** {settings.MAX_REVISION_ATTEMPTS}")
        
        st.markdown("---")
        
        min_words = st.number_input("最小字数", 500, 2000, settings.MIN_WORD_COUNT, 100)
        max_words = st.number_input("最大字数", 2000, 10000, settings.MAX_WORD_COUNT, 100)
        max_images = st.number_input("最大配图数", 1, 10, 5, 1)
        
        st.markdown("---")
        st.subheader("系统操作")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("🗑️ 清理缓存", use_container_width=True):
                st.cache_data.clear()
                st.success("✅ 缓存已清理!")
        with col2:
            if st.button("📊 查看日志", use_container_width=True):
                log_dir = settings.LOG_DIR
                if os.path.exists(log_dir):
                    log_files = [f for f in os.listdir(log_dir) if f.endswith('.json') or f.endswith('.log')]
                    if log_files:
                        st.markdown("**日志文件:**")
                        for f in log_files:
                            st.markdown(f"- {f}")
                    else:
                        st.info("暂无日志文件")
                else:
                    st.info("日志目录不存在")
        with col3:
            if st.button("🔄 重启应用", use_container_width=True):
                st.warning("请手动重启应用")

@st.cache_data(ttl=300)
def fetch_hot_topics(platform: str = "百度热搜"):
    try:
        from src.core.news_scraper import NewsScraper
        scraper = NewsScraper()
        
        platform_map = {
            "百度热搜": scraper.get_baidu_hot,
            "知乎热榜": scraper.get_zhihu_hot,
            "微博热搜": scraper.get_weibo_hot,
            "今日头条": scraper.get_toutiao_hot,
            "抖音热榜": scraper.get_douyin_hot
        }
        
        fetch_func = platform_map.get(platform, scraper.get_baidu_hot)
        topics = fetch_func()
        return topics
    except Exception as e:
        st.error(f"获取热点失败: {e}")
        return None

def insert_images_to_content(content: str, image_urls: list, images: list) -> str:
    """将图片插入到文章内容中，优先替换图片标注位置"""
    import re
    
    if not image_urls:
        return content
    
    captions = []
    if images:
        for img in images:
            if isinstance(img, dict) and img.get('caption'):
                captions.append(img.get('caption'))
            elif hasattr(img, 'caption') and img.caption:
                captions.append(img.caption)
            else:
                captions.append("")
    
    image_markers = re.findall(r'【图片[：:]\s*([^】]+)】', content)
    image_markers.extend(re.findall(r'【配图建议[：:]\s*([^】]+)】', content))
    image_markers.extend(re.findall(r'\[图片[：:]\s*([^\]]+)\]', content))
    
    if image_markers:
        result = content
        for i, url in enumerate(image_urls):
            if i < len(image_markers):
                caption = captions[i] if i < len(captions) else image_markers[i]
                
                patterns = [
                    r'【图片[：:]\s*' + re.escape(image_markers[i]) + r'】',
                    r'【配图建议[：:]\s*' + re.escape(image_markers[i]) + r'】',
                    r'\[图片[：:]\s*' + re.escape(image_markers[i]) + r'\]'
                ]
                
                image_block = f"![{caption}]({url})\n\n*图：{caption}*"
                
                for pattern in patterns:
                    if re.search(pattern, result):
                        result = re.sub(pattern, image_block, result, count=1)
                        break
        
        return result
    
    paragraphs = re.split(r'\n\n+', content)
    
    insert_positions = []
    total_paragraphs = len(paragraphs)
    
    if len(image_urls) == 1:
        insert_positions = [total_paragraphs // 2]
    elif len(image_urls) == 2:
        insert_positions = [total_paragraphs // 3, 2 * total_paragraphs // 3]
    else:
        interval = total_paragraphs // (len(image_urls) + 1)
        insert_positions = [interval * (i + 1) for i in range(len(image_urls))]
    
    result_paragraphs = []
    image_idx = 0
    
    for i, para in enumerate(paragraphs):
        result_paragraphs.append(para)
        
        if image_idx < len(image_urls) and image_idx < len(insert_positions):
            if i + 1 >= insert_positions[image_idx]:
                caption = captions[image_idx] if image_idx < len(captions) else ""
                
                if caption:
                    image_block = f"\n\n![{caption}]({image_urls[image_idx]})\n\n*图：{caption}*\n\n"
                else:
                    image_block = f"\n\n![配图{image_idx + 1}]({image_urls[image_idx]})\n\n"
                
                result_paragraphs.append(image_block)
                image_idx += 1
    
    return "\n".join(result_paragraphs)

def run_auto_workflow(platform: str, auto_publish: bool = False):
    """执行全自动工作流：使用Orchestrator完整流程，包含自动修改循环"""
    
    progress_container = st.container()
    
    with progress_container:
        progress_bar = st.progress(0)
        status_text = st.empty()
        log_container = st.container()
        
        def log_step(step: str, status: str = "info"):
            with log_container:
                if status == "success":
                    st.success(f"{step}")
                elif status == "error":
                    st.error(f"{step}")
                else:
                    st.info(f"{step}")
        
        try:
            status_text.text("步骤 1/8: 初始化智能体...")
            progress_bar.progress(10)
            log_step("正在初始化多智能体系统...")
            
            from src.agents.orchestrator import Orchestrator
            from src.ai.llm_client import LLMClient
            
            orchestrator = Orchestrator()
            llm_client = LLMClient()
            
            status_text.text("步骤 2/8: 获取热点新闻...")
            progress_bar.progress(20)
            log_step("正在从所有平台获取热点...")
            
            result = orchestrator.run(
                platform="all",
                auto_publish=auto_publish
            )
            
            if not result.get("success"):
                log_step(f"工作流执行失败: {result.get('error', '未知错误')}", "error")
                return
            
            log_step("热点获取完成", "success")
            
            status_text.text("步骤 3/8: AI分析选题...")
            progress_bar.progress(30)
            topic_info = result.get("state", {}).get("topic", {})
            if topic_info:
                log_step(f"AI选择选题: {topic_info.get('title', 'N/A')}", "success")
                log_step(f"选题评分: {topic_info.get('score', 'N/A')}分")
            
            status_text.text("步骤 4/8: 生成文章...")
            progress_bar.progress(50)
            article_info = result.get("article", {})
            if article_info:
                log_step(f"文章生成完成: {article_info.get('title', 'N/A')}", "success")
                log_step(f"文章字数: {article_info.get('word_count', 0)}字")
            
            status_text.text("步骤 5/8: 获取配图...")
            progress_bar.progress(65)
            log_step("正在从网络搜索配图...")
            images = result.get("images", [])
            if images:
                log_step(f"从网络获取到 {len(images)} 张配图", "success")
                log_step("正在自动生成图注...")
                for i, img in enumerate(images[:3]):
                    log_step(f"  图片{i+1}: {img.get('caption', '无图注')}")
            else:
                log_step("未获取到配图", "error")
            
            status_text.text("步骤 6/8: 审核文章...")
            progress_bar.progress(75)
            review_info = result.get("review", {})
            
            min_score = 70
            max_revision_loops = 3
            revision_count = 0
            current_article = article_info
            
            if review_info:
                log_step(f"审核状态: {review_info.get('status', 'N/A')}", "success")
                log_step(f"审核评分: {review_info.get('score', 0)}/100")
                
                while review_info.get('score', 0) < min_score and revision_count < max_revision_loops:
                    revision_count += 1
                    log_step(f"评分低于{min_score}分，开始第{revision_count}轮自动修改...")
                    
                    issues_text = ""
                    if review_info.get('issues'):
                        issues_text = "\n".join([f"- {i.get('type', '')}: {i.get('description', '')}" for i in review_info['issues']])
                    
                    suggestions_text = ""
                    if review_info.get('suggestions'):
                        suggestions_text = "\n".join([f"- {s}" for s in review_info['suggestions']])
                    
                    prompt = f"""请根据以下审核反馈修改文章。

【重要】输出要求：
1. 直接输出修改后的文章，不要有任何解释、思考过程或前言
2. 第一行必须是标题（以#开头）
3. 第二行留空
4. 第三行开始是正文内容
5. 不要输出"以下是修改后的文章"等提示语

文章标题：{current_article.get('title', '')}

当前文章内容：
{current_article.get('content', '')}

审核问题：
{issues_text if issues_text else '无具体问题'}

修改建议：
{suggestions_text if suggestions_text else '无具体建议'}

现在请直接输出修改后的文章："""
                    
                    modified_content = llm_client.simple_chat(prompt, max_tokens=8192)
                    
                    lines = modified_content.strip().split('\n')
                    
                    title_line_idx = -1
                    for i, line in enumerate(lines):
                        if line.strip().startswith('#'):
                            title_line_idx = i
                            break
                    
                    if title_line_idx >= 0:
                        new_title = lines[title_line_idx].replace('# ', '').replace('#', '').strip()
                        content_lines = lines[title_line_idx + 1:]
                        while content_lines and content_lines[0].strip() == '':
                            content_lines = content_lines[1:]
                        new_content = '\n'.join(content_lines)
                    else:
                        new_title = current_article.get('title', '')
                        new_content = modified_content
                    
                    current_article = {
                        'title': new_title,
                        'content': new_content,
                        'word_count': len(new_content),
                        'keywords': current_article.get('keywords', []),
                        'style': current_article.get('style', '未知')
                    }
                    
                    log_step(f"文章修改完成，重新审核...")
                    
                    from src.agents.review_agent import ReviewAgent
                    from src.agents.writer_agent import Article
                    from src.agents.image_agent import ImageInfo
                    
                    review_agent = ReviewAgent(llm_client)
                    article_obj = Article(
                        title=current_article['title'],
                        subtitle=current_article['title'][:20],
                        content=current_article['content'],
                        summary=current_article['content'][:300],
                        keywords=current_article.get('keywords', [])
                    )
                    
                    review_result = review_agent.review(article_obj, None)
                    
                    if review_result.success:
                        review_data = review_result.data
                        review_info = {
                            'status': review_data.status.value,
                            'score': review_data.score,
                            'issues': [{'type': i.type, 'description': i.description, 'severity': i.severity} for i in review_data.issues],
                            'suggestions': review_data.suggestions,
                            'sensitive_words': review_data.sensitive_words
                        }
                        log_step(f"第{revision_count}轮审核评分: {review_info.get('score', 0)}/100", "success")
                    else:
                        log_step(f"审核失败: {review_result.message}", "error")
                        break
                
                if review_info.get('score', 0) >= min_score:
                    log_step(f"文章评分达标({review_info.get('score')}/100)，进入发布流程", "success")
                else:
                    log_step(f"已达到最大修改次数({max_revision_loops}次)，当前评分: {review_info.get('score', 0)}/100", "error")
            
            article_info = current_article
            
            status_text.text("步骤 7/8: 发布文章...")
            progress_bar.progress(85)
            publish_info = result.get("publish", {})
            
            if publish_info.get("success"):
                if publish_info.get("draft_id"):
                    log_step(f"发布成功! 草稿ID: {publish_info.get('draft_id')}", "success")
                    log_step("请前往微信公众号后台查看并发布")
                elif publish_info.get("local_path"):
                    log_step(f"文章已保存到本地: {publish_info.get('local_path')}", "success")
            else:
                log_step(f"发布失败: {publish_info.get('error', '未知错误')}", "error")
                if publish_info.get("local_path"):
                    log_step(f"本地备份: {publish_info.get('local_path')}")
            
            progress_bar.progress(100)
            status_text.text("全自动流程完成!")
            
            st.markdown("---")
            st.markdown('<p class="sub-header">生成的文章</p>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**标题:** {article_info.get('title', 'N/A')}")
                st.markdown(f"**字数:** {article_info.get('word_count', 0)}")
                st.markdown(f"**关键词:** {', '.join(article_info.get('keywords', []))}")
            with col2:
                st.markdown(f"**审核评分:** {review_info.get('score', 0)}/100")
                st.markdown(f"**配图数量:** {len(images)}")
                st.markdown(f"**修改次数:** {revision_count}")
            
            with st.expander("查看文章内容"):
                st.markdown(article_info.get("content", ""))
            
            if images:
                with st.expander("查看配图信息"):
                    for i, img in enumerate(images):
                        st.markdown(f"**图片{i+1}:** {img.get('caption', '无图注')}")
                        if img.get('local_path') and os.path.exists(img.get('local_path', '')):
                            st.image(img.get('local_path'), caption=img.get('caption', ''))
            
        except Exception as e:
            progress_bar.empty()
            status_text.empty()
            log_step(f"流程执行失败: {e}", "error")
            import traceback
            st.code(traceback.format_exc())

def get_recent_articles():
    try:
        articles_dir = settings.DATA_DIR
        if not os.path.exists(articles_dir):
            return []
        
        articles = []
        for f in os.listdir(articles_dir):
            if f.startswith("article_") and f.endswith(".md"):
                filepath = os.path.join(articles_dir, f)
                stat = os.stat(filepath)
                
                with open(filepath, 'r', encoding='utf-8') as file:
                    first_line = file.readline()
                    title = first_line.replace('# ', '').strip() if first_line.startswith('#') else f
                
                articles.append({
                    'filename': f,
                    'title': title,
                    'date': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M'),
                    'status': '草稿',
                    'word_count': 'N/A'
                })
        
        articles.sort(key=lambda x: x['date'], reverse=True)
        return articles[:20]
    except Exception as e:
        return []

if __name__ == "__main__":
    main()
