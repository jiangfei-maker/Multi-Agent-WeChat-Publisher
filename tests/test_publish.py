#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试发布功能 - 验证图片插入和发布到公众号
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
    print("测试发布功能")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.image_agent import ImageAgent, ImageInfo
    from src.core.publisher import WeChatPublisher
    from src.core.style_renderer import StyleRenderer
    from src.agents.orchestrator import Orchestrator
    
    # 初始化
    print("\n[步骤1] 初始化组件...")
    client = LLMClient()
    publisher = WeChatPublisher()
    orch = Orchestrator()
    
    # 测试文章内容
    test_content = """# DeepSeek变"傻"了？揭秘RLVR背后的技术博弈与AI进化阵痛

针对DeepSeek更新后"变冷变傻"的用户反馈，本文深入剖析其背后的技术动因。

### 引言：当DeepSeek开始变得"机械刻板"

近期，不少敏锐的用户察觉到DeepSeek似乎"变了"。曾经那个思维跳跃、偶尔还会幽默互动的AI，如今回答变得愈发机械。

### 技术解构：RLVR如何重塑模型

用户感知的"变傻"，背后是2025年最大的技术突破——基于可验证奖励的强化学习（RLVR）。

传统的基于人类反馈的强化学习（RLHF），核心在于调整模型的语气和风格。而RLVR则彻底改变了游戏规则：它让模型在数学、代码等具有客观答案的领域进行大规模试错。

### 格局重塑：中国开源的崛起

这场技术博弈，正在重塑全球AI的版图。在开源权重模型领域，中国公司已占据主导地位。

### 结语

DeepSeek此次遭遇的"降智"风波，折射出AI发展中的一个经典难题：如何在追求"大容量"与"强逻辑"的同时，保留"小而美"的情感交互？
"""
    
    # 测试图片
    print("\n[步骤2] 准备测试图片...")
    test_images = [
        ImageInfo(
            url="https://picsum.photos/800/400?random=1",
            local_path="data/images/img_1.jpg",
            caption="AI模型训练示意图",
            source="Web"
        ),
        ImageInfo(
            url="https://picsum.photos/800/400?random=2",
            local_path="data/images/img_2.jpg",
            caption="深度学习神经网络架构",
            source="Web"
        )
    ]
    
    print(f"[OK] 准备了 {len(test_images)} 张测试图片")
    
    # 测试图片插入
    print("\n[步骤3] 测试图片插入功能...")
    image_urls = [img.url for img in test_images]
    content_with_images = orch._insert_images(test_content, image_urls, test_images)
    
    print("[OK] 图片插入完成")
    
    # 保存测试文章
    test_path = os.path.join("data", "test_publish_article.md")
    with open(test_path, "w", encoding="utf-8") as f:
        f.write(content_with_images)
    
    print(f"[OK] 测试文章已保存: {test_path}")
    
    # 渲染HTML
    print("\n[步骤4] 渲染HTML...")
    html_content = StyleRenderer.render(content_with_images)
    
    html_path = os.path.join("data", "test_publish_article.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"[OK] HTML已保存: {html_path}")
    
    # 测试发布
    print("\n[步骤5] 测试发布到公众号...")
    
    # 检查是否有可用的图片
    cover_path = None
    if os.path.exists("data/images/img_1.jpg"):
        cover_path = "data/images/img_1.jpg"
        print(f"[OK] 使用封面图片: {cover_path}")
    else:
        print("[WARN] 没有找到封面图片，将使用默认封面")
    
    # 获取access_token
    print("\n[步骤6] 获取access_token...")
    access_token = publisher.get_access_token()
    
    if access_token:
        print(f"[OK] access_token获取成功: {access_token[:20]}...")
        
        # 上传封面图片
        print("\n[步骤7] 上传封面图片...")
        if cover_path:
            media_id = publisher.upload_thumb(cover_path)
            if media_id:
                print(f"[OK] 封面图片上传成功: {media_id}")
            else:
                print("[WARN] 封面图片上传失败")
                media_id = None
        else:
            media_id = None
        
        # 发布草稿
        print("\n[步骤8] 发布草稿...")
        result = publisher.create_draft(
            title="测试文章：DeepSeek变傻了？",
            content=html_content,
            thumb_media_id=media_id,
            digest="这是一篇测试文章，验证发布功能是否正常"
        )
        
        if result:
            print(f"[OK] 发布成功！媒体ID: {result}")
        else:
            print(f"[FAIL] 发布失败")
    else:
        print("[FAIL] access_token获取失败")
        print("请检查.env文件中的微信公众号配置")
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)

if __name__ == "__main__":
    main()
