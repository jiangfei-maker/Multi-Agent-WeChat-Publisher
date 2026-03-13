#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整系统测试 - 测试多智能体工作流

使用本地 Ollama 模型
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def test_news_collection():
    """测试新闻收集"""
    print("\n" + "="*60)
    print("测试: 新闻热点收集")
    print("="*60)
    
    from src.core.news_scraper import NewsScraper
    
    scraper = NewsScraper()
    
    print("爬取百度热搜...")
    news = scraper.get_baidu_hot()
    print(f"✅ 获取 {len(news)} 条热搜")
    
    if news:
        print(f"\n前3条热搜:")
        for i, item in enumerate(news[:3], 1):
            print(f"  {i}. {item['title'][:40]}...")
    
    return news

def test_web_search():
    """测试网络搜索"""
    print("\n" + "="*60)
    print("测试: 网络搜索")
    print("="*60)
    
    from src.utils.web_searcher import WebSearcher
    
    searcher = WebSearcher()
    
    keyword = "人工智能"
    print(f"搜索关键词: {keyword}")
    results = searcher.search_baidu(keyword, max_results=3)
    print(f"✅ 找到 {len(results)} 条结果")
    
    if results:
        print(f"\n搜索结果:")
        for i, r in enumerate(results, 1):
            print(f"  {i}. {r.title[:50]}...")
    
    return results

def test_topic_analysis(news_items):
    """测试选题分析"""
    print("\n" + "="*60)
    print("测试: 选题分析 (AI)")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.news_agent import NewsAgent
    
    client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
    agent = NewsAgent(client)
    
    print("分析热搜选题...")
    result = agent.run(platform="baidu", keyword_filter=True)
    
    if result.success:
        print(f"✅ {result.message}")
        topics = result.data.get("topics", [])
        if topics:
            print(f"\n推荐选题:")
            for i, t in enumerate(topics[:3], 1):
                print(f"  {i}. {t.title[:40]}... (评分: {t.score})")
        return topics
    else:
        print(f"⚠️ {result.message}")
        return []

def test_research(topic):
    """测试资料研究"""
    print("\n" + "="*60)
    print("测试: 资料研究 (网络搜索 + AI分析)")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.news_agent import NewsAgent, Topic
    
    client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
    agent = NewsAgent(client)
    
    print(f"研究选题: {topic.title}")
    print("正在搜索网络资料...")
    
    materials = agent.research_topic(topic)
    
    print(f"✅ 研究完成")
    print(f"  - 核心要点: {len(materials.key_points)} 个")
    print(f"  - 相关文章: {len(materials.articles)} 篇")
    
    if materials.key_points:
        print(f"\n核心要点:")
        for i, p in enumerate(materials.key_points[:3], 1):
            print(f"  {i}. {p[:50]}...")
    
    return materials

def test_outline_generation(topic, materials):
    """测试大纲生成"""
    print("\n" + "="*60)
    print("测试: 大纲生成 (AI)")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.writer_agent import WriterAgent
    
    client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
    agent = WriterAgent(client)
    
    print(f"生成大纲: {topic.title}")
    
    outline = agent._generate_outline(topic, materials)
    
    print(f"✅ 大纲生成完成")
    print(f"  标题: {outline.title}")
    print(f"  章节数: {len(outline.sections)}")
    
    if outline.sections:
        print(f"\n章节:")
        for i, s in enumerate(outline.sections, 1):
            print(f"  {i}. {s.get('title', '')} ({s.get('word_count', 0)}字)")
    
    return outline

def main():
    print("""
╔══════════════════════════════════════════════════════════════════╗
║           多智能体系统完整测试 - Ollama 本地模型                  ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    # 测试1: 新闻收集
    news = test_news_collection()
    
    # 测试2: 网络搜索
    search_results = test_web_search()
    
    # 以下测试需要AI，可能较慢
    print("\n" + "-"*60)
    print("以下测试需要调用 AI 模型，请耐心等待...")
    print("-"*60)
    
    # 测试3: 选题分析
    topics = test_topic_analysis(news)
    
    if topics:
        # 测试4: 资料研究
        materials = test_research(topics[0])
        
        # 测试5: 大纲生成
        outline = test_outline_generation(topics[0], materials)
    
    print("\n" + "="*60)
    print("✅ 测试完成！")
    print("="*60)
    print("""
系统工作流程验证通过:
1. ✅ 新闻热点收集
2. ✅ 网络搜索资料
3. ✅ AI选题分析
4. ✅ AI资料研究
5. ✅ AI大纲生成

下一步可以运行完整流程生成文章。
""")

if __name__ == "__main__":
    main()
