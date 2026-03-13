#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整工作流测试 - 使用 NVIDIA GLM4.7
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    print("="*60)
    print("完整工作流测试 - NVIDIA GLM4.7")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.news_agent import NewsAgent, Topic
    from src.agents.writer_agent import WriterAgent
    
    # 初始化
    print("\n[步骤1] 初始化 AI 客户端...")
    client = LLMClient()
    print(f"[OK] 模型: {client.get_model()}")
    
    # 创建测试选题
    test_topic = Topic(
        title="DeepSeek开源大模型引发AI行业变革",
        score=9.0,
        reason="科技热点，影响广泛",
        angle="技术突破、行业影响、开源生态",
        source="测试选题"
    )
    
    print(f"\n测试选题: {test_topic.title}")
    
    # 资料研究
    print("\n[步骤2] 搜集网络资料...")
    news_agent = NewsAgent(client)
    materials = news_agent.research_topic(test_topic)
    
    print(f"[OK] 核心要点: {len(materials.key_points)} 个")
    print(f"[OK] 相关文章: {len(materials.articles)} 篇")
    
    if materials.key_points:
        print("\n核心要点:")
        for i, p in enumerate(materials.key_points[:3], 1):
            print(f"  {i}. {p[:50]}...")
    
    # 生成大纲
    print("\n[步骤3] 生成文章大纲...")
    writer_agent = WriterAgent(client)
    outline = writer_agent._generate_outline(test_topic, materials)
    
    print(f"[OK] 标题: {outline.title}")
    print(f"[OK] 章节数: {len(outline.sections)}")
    
    print("\n章节结构:")
    for i, s in enumerate(outline.sections, 1):
        print(f"  {i}. {s.get('title', '')}")
    
    print("\n" + "="*60)
    print("[OK] 工作流测试完成！")
    print("="*60)
    print("""
系统已准备就绪，可以运行:
  python main_agent.py
""")

if __name__ == "__main__":
    main()
