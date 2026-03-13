#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试图片生成功能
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
    print("图片生成功能测试")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.writer_agent import Article
    from src.agents.image_agent import ImageAgent
    
    # 初始化
    print("\n[步骤1] 初始化 AI 客户端...")
    client = LLMClient()
    print(f"[OK] 模型: {client.get_model()}")
    
    # 创建测试文章
    test_article = Article(
        title="DeepSeek 惊现1M Token神级更新",
        subtitle="技术突破与用户反馈",
        summary="DeepSeek 2月11日更新支持1M Token上下文，却因文风变化遭用户吐槽",
        content="DeepSeek 在2月11日进行了重要更新，将上下文窗口提升至1M Token。这次更新在技术层面是一个重大突破，能够处理更长的文本内容。然而，用户反馈显示新版本的文风发生了变化，变得更加正式和说教，这引起了一些用户的不满。技术团队可能正在为即将发布的V4版本进行测试，这次更新是为了验证长文本处理能力。",
        keywords=["DeepSeek", "AI", "大模型", "技术更新", "长文本"],
        word_count=200
    )
    
    print(f"\n测试文章: {test_article.title}")
    print(f"关键词: {', '.join(test_article.keywords)}")
    
    # 图片生成
    print("\n[步骤2] 开始生成配图...")
    print("[!] 此步骤可能需要较长时间，请耐心等待...")
    
    image_agent = ImageAgent(client)
    result = image_agent.run(test_article, max_images=5)
    
    if result.success:
        images = result.data.get("images", [])
        cover = result.data.get("cover")
        keywords = result.data.get("keywords", [])
        
        print(f"\n[OK] 图片生成完成!")
        print(f"  - 配图数量: {len(images)}")
        print(f"  - 提取关键词: {', '.join(keywords)}")
        
        if images:
            print(f"\n配图列表:")
            for i, img in enumerate(images, 1):
                print(f"  {i}. {img.local_path}")
                print(f"     来源: {img.source}")
                print(f"     说明: {img.caption}")
        
        if cover:
            print(f"\n封面图:")
            print(f"  路径: {cover.local_path}")
            print(f"  说明: {cover.caption}")
        
        print("\n" + "="*60)
        print("[OK] 图片生成测试完成！")
        print("="*60)
    else:
        print(f"\n[FAIL] 图片生成失败: {result.message}")
        if result.error:
            print(f"错误详情: {result.error}")

if __name__ == "__main__":
    main()
