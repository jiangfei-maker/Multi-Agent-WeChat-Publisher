#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试脚本 - 验证多智能体系统各模块

使用本地 Ollama 模型进行测试
"""

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_llm_client():
    """测试 LLM 客户端"""
    print("\n" + "="*60)
    print("测试 1: LLM 客户端连接")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    
    try:
        client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
        print(f"✅ 后端: {client.get_backend()}")
        print(f"✅ 模型: {client.model}")
        
        print("\n发送测试消息...")
        response = client.simple_chat("你好，请用一句话介绍你自己。")
        print(f"✅ 响应: {response[:200]}...")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_news_scraper():
    """测试新闻爬取"""
    print("\n" + "="*60)
    print("测试 2: 新闻爬取")
    print("="*60)
    
    from src.core.news_scraper import NewsScraper
    
    try:
        scraper = NewsScraper()
        
        print("爬取百度热搜...")
        baidu_news = scraper.get_baidu_hot()
        print(f"✅ 百度热搜: {len(baidu_news)} 条")
        if baidu_news:
            print(f"   示例: {baidu_news[0]['title'][:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_web_searcher():
    """测试网络搜索"""
    print("\n" + "="*60)
    print("测试 3: 网络搜索")
    print("="*60)
    
    from src.utils.web_searcher import WebSearcher
    
    try:
        searcher = WebSearcher()
        
        print("搜索: AI人工智能...")
        results = searcher.search_baidu("AI人工智能", max_results=3)
        print(f"✅ 搜索结果: {len(results)} 条")
        
        if results:
            print(f"   第一条: {results[0].title[:50]}...")
            
            print("\n尝试获取文章内容...")
            content = searcher.fetch_article_content(results[0].url)
            if content:
                print(f"✅ 文章内容: {len(content)} 字符")
                print(f"   预览: {content[:100]}...")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_news_agent():
    """测试资讯搜集智能体"""
    print("\n" + "="*60)
    print("测试 4: 资讯搜集智能体")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.news_agent import NewsAgent
    
    try:
        client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
        agent = NewsAgent(client)
        
        print("收集并分析热点...")
        result = agent.run(platform="baidu", keyword_filter=True)
        
        if result.success:
            print(f"✅ 成功: {result.message}")
            topics = result.data.get("topics", [])
            if topics:
                print(f"   最佳选题: {topics[0].title}")
                print(f"   评分: {topics[0].score}")
        else:
            print(f"⚠️ 部分成功: {result.message}")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_full_workflow():
    """测试完整工作流（简化版）"""
    print("\n" + "="*60)
    print("测试 5: 完整工作流（简化版）")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.news_agent import NewsAgent
    from src.agents.writer_agent import WriterAgent
    
    try:
        client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
        
        print("步骤1: 收集热点...")
        news_agent = NewsAgent(client)
        news_result = news_agent.run(platform="baidu", keyword_filter=True)
        
        if not news_result.success:
            print(f"❌ 热点收集失败: {news_result.message}")
            return False
        
        topics = news_result.data.get("topics", [])
        if not topics:
            print("❌ 没有找到选题")
            return False
        
        topic = topics[0]
        print(f"✅ 选中选题: {topic.title}")
        
        print("\n步骤2: 搜集资料...")
        materials = news_agent.research_topic(topic)
        print(f"✅ 资料搜集完成")
        print(f"   核心要点: {len(materials.key_points)} 个")
        if materials.articles:
            print(f"   相关文章: {len(materials.articles)} 篇")
        
        print("\n步骤3: 生成大纲...")
        writer_agent = WriterAgent(client)
        outline = writer_agent._generate_outline(topic, materials)
        print(f"✅ 大纲生成完成")
        print(f"   标题: {outline.title}")
        print(f"   章节数: {len(outline.sections)}")
        
        print("\n步骤4: 撰写文章（可能需要较长时间）...")
        print("   提示: 1.5B模型可能生成较慢，请耐心等待...")
        
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("""
╔══════════════════════════════════════════════════════════════════╗
║        多智能体系统测试 - 使用 Ollama 本地模型                    ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    results = {}
    
    results["LLM客户端"] = test_llm_client()
    results["新闻爬取"] = test_news_scraper()
    results["网络搜索"] = test_web_searcher()
    
    print("\n⚠️ 以下测试需要调用AI模型，可能较慢...")
    results["资讯搜集智能体"] = test_news_agent()
    results["完整工作流"] = test_full_workflow()
    
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    for name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {name}: {status}")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    print(f"\n总计: {passed}/{total} 通过")

if __name__ == "__main__":
    main()
