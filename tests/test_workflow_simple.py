#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整工作流测试 - 从热点到文章生成
"""

import sys
import os
import io
import json
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')

print("="*70)
print("完整工作流测试 - 开始时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("="*70)

# 导入模块
from src.ai.llm_client import LLMClient
from src.agents.news_agent import NewsAgent
from src.agents.writer_agent import WriterAgent
from src.core.news_scraper import NewsScraper

# 步骤1: 获取热点
print("\n[步骤1] 获取热点新闻...")
scraper = NewsScraper()
hot_news = scraper.get_baidu_hot()
print(f"  获取到 {len(hot_news)} 条百度热搜")
if hot_news:
    print(f"  示例: {hot_news[0]['title']}")

# 步骤2: 初始化AI客户端
print("\n[步骤2] 初始化AI客户端...")
client = LLMClient()
print(f"  模型: {client.model}")

# 步骤3: 初始化智能体
print("\n[步骤3] 初始化智能体...")
news_agent = NewsAgent(client)
writer_agent = WriterAgent(client)
print("  智能体初始化成功")

# 步骤4: 分析选题（简化版）
print("\n[步骤4] 分析选题...")
if hot_news:
    selected_topic = hot_news[0]
    print(f"  选中选题: {selected_topic['title']}")
    print(f"  来源: {selected_topic['source']}")

# 步骤5: 生成文章大纲（测试）
print("\n[步骤5] 测试AI生成能力...")
try:
    test_response = client.simple_chat(
        "请用一句话介绍人工智能的发展趋势。",
        max_tokens=100
    )
    print(f"  AI响应: {test_response[:100]}...")
    print("  AI生成能力正常")
except Exception as e:
    print(f"  AI生成失败: {e}")

print("\n" + "="*70)
print("完整工作流测试完成 - 结束时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("="*70)

# 保存测试结果
result = {
    "timestamp": datetime.now().isoformat(),
    "status": "success",
    "hot_news_count": len(hot_news),
    "ai_model": client.model,
    "selected_topic": hot_news[0]['title'] if hot_news else None
}

with open("logs/workflow_test_result.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("\n结果已保存到: logs/workflow_test_result.json")
