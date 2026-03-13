#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试图片爬虫集成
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
    print("图片爬虫集成测试")
    print("="*60)
    
    from src.agents.image_agent import ImageAgent
    from src.agents.writer_agent import Article
    from src.ai.llm_client import LLMClient
    
    # 初始化
    print("\n[步骤1] 初始化...")
    client = LLMClient()
    image_agent = ImageAgent(client)
    print("[OK] 初始化完成")
    
    # 创建测试文章
    test_article = Article(
        title="DeepSeek 1M Token更新",
        subtitle="技术突破与用户反馈",
        summary="DeepSeek 2月11日更新支持1M Token上下文",
        content="DeepSeek 在2月11日进行了重要更新，将上下文窗口提升至1M Token。",
        keywords=["DeepSeek", "AI", "大模型", "技术更新"],
        word_count=100
    )
    
    print(f"\n测试文章: {test_article.title}")
    print(f"关键词: {', '.join(test_article.keywords)}")
    
    # 测试图片搜索和下载
    print("\n[步骤2] 搜索并下载图片...")
    result = image_agent.search_and_download(test_article, max_images=5)
    
    if result.success:
        images = result.data.get("images", [])
        cover = result.data.get("cover")
        
        print(f"\n[OK] 成功获取 {len(images)} 张图片")
        
        for i, img in enumerate(images, 1):
            print(f"  {i}. {os.path.basename(img.local_path)}")
            print(f"     来源: {img.source}")
            print(f"     URL: {img.url[:60]}...")
        
        if cover:
            print(f"\n封面图: {os.path.basename(cover.local_path)}")
    else:
        print(f"[FAIL] 图片处理失败: {result.message}")

if __name__ == "__main__":
    main()
