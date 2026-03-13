#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试改进后的图片搜索和图注生成
"""

import os
import sys
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.ai.llm_client import LLMClient
from src.agents.image_agent import ImageAgent
from src.agents.writer_agent import Article

def test_image_search_improvement():
    print("="*70)
    print("测试改进后的图片搜索和图注生成")
    print("="*70)
    
    print("\n[步骤1] 初始化组件...")
    llm_client = LLMClient()
    image_agent = ImageAgent(llm_client)
    
    print("\n[步骤2] 创建测试文章...")
    test_article = Article(
        title="杭州大哥靠AI月入200万：揭秘一人公司背后的超级杠杆",
        summary="杭州创业者武大哥利用AI智能体组建虚拟团队，实现月入200万。本文深度解析其背后的多智能体协同模式，探讨AI如何将技术杠杆推向认知领域，揭示一人公司的构建方法论。",
        content="",
        keywords=["AI智能体", "一人公司", "多智能体", "科技创业"],
        source="Test"
    )
    
    print(f"  标题: {test_article.title}")
    print(f"  关键词: {', '.join(test_article.keywords)}")
    
    print("\n[步骤3] 测试搜索关键词生成...")
    search_queries = image_agent._extract_search_queries(test_article)
    print(f"  生成的搜索关键词:")
    for i, query in enumerate(search_queries, 1):
        print(f"    {i}. {query}")
    
    print("\n[步骤4] 搜索并下载图片...")
    result = image_agent.search_and_download(test_article, max_images=3)
    
    if not result.success:
        print(f"  [FAIL] 图片处理失败: {result.error}")
        return False
    
    print(f"\n[成功] 获取到 {len(result.data['images'])} 张图片")
    
    images = result.data['images']
    print(f"\n[步骤5] 检查图片和图注...")
    for i, img in enumerate(images, 1):
        print(f"\n  图片 {i}:")
        print(f"    URL: {img.url[:80]}..." if len(img.url) > 80 else f"    URL: {img.url}")
        print(f"    本地路径: {img.local_path}")
        print(f"    图注: {img.caption}")
        print(f"    来源: {img.source}")
        
        if os.path.exists(img.local_path):
            size = os.path.getsize(img.local_path)
            print(f"    文件大小: {size / 1024:.1f} KB")
        else:
            print(f"    [WARNING] 文件不存在!")
    
    print("\n" + "="*70)
    print("测试完成！")
    print("="*70)
    print("\n请检查以下内容:")
    print("1. 搜索关键词是否与文章内容相关")
    print("2. 图片内容是否与搜索关键词匹配")
    print("3. 图注是否与文章和图片相关")
    
    return True

if __name__ == "__main__":
    success = test_image_search_improvement()
    sys.exit(0 if success else 1)
