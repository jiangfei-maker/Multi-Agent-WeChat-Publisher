#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整端到端测试 - 从热点到发布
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
    print("完整端到端测试")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    from src.agents.news_agent import NewsAgent
    from src.agents.writer_agent import WriterAgent
    from src.agents.image_agent import ImageAgent
    from src.core.publisher import WeChatPublisher
    from src.core.style_renderer import StyleRenderer
    from src.agents.orchestrator import Orchestrator
    
    # 初始化
    print("\n[步骤1] 初始化组件...")
    client = LLMClient()
    publisher = WeChatPublisher()
    news_agent = NewsAgent(client)
    writer_agent = WriterAgent(client)
    image_agent = ImageAgent(client)
    orch = Orchestrator()
    
    # 获取热点
    print("\n[步骤2] 获取热点新闻...")
    news_result = news_agent.execute()
    
    if not news_result.success:
        print(f"[FAIL] 获取热点失败: {news_result.message}")
        return
    
    topics = news_result.data.get("topics", [])
    print(f"[OK] 获取到 {len(topics)} 个热点")
    
    if not topics:
        print("[FAIL] 没有获取到热点")
        return
    
    # 选择第一个热点
    topic = topics[0]
    print(f"\n选择热点: {topic.title}")
    
    # 研究选题
    print("\n[步骤3] 研究选题...")
    materials = news_agent.research_topic(topic)
    print(f"[OK] 核心要点: {len(materials.key_points)} 个")
    print(f"[OK] 相关文章: {len(materials.articles)} 篇")
    
    # 撰写文章
    print("\n[步骤4] 撰写文章...")
    write_result = writer_agent.execute(topic=topic, materials=materials)
    
    if not write_result.success:
        print(f"[FAIL] 文章撰写失败: {write_result.message}")
        return
    
    article = write_result.data.get("article")
    print(f"[OK] 文章撰写完成: {article.title}")
    print(f"[OK] 字数: {article.word_count}")
    
    # 处理图片
    print("\n[步骤5] 处理图片...")
    image_result = image_agent.execute(article=article, max_images=3, materials=materials)
    
    images = []
    cover = None
    
    if image_result.success:
        images = image_result.data.get("images", [])
        cover = image_result.data.get("cover")
        print(f"[OK] 获取到 {len(images)} 张配图")
        
        for i, img in enumerate(images, 1):
            print(f"  {i}. {os.path.basename(img.local_path)} - {img.caption}")
    else:
        print(f"[WARN] 图片处理失败: {image_result.message}")
    
    # 发布
    print("\n[步骤6] 发布到公众号...")
    
    # 获取access_token
    access_token = publisher.get_access_token()
    if not access_token:
        print("[FAIL] 获取access_token失败")
        return
    
    print(f"[OK] access_token获取成功")
    
    # 上传图片到微信
    print("\n[步骤7] 上传图片到微信...")
    uploaded_urls = []
    for img in images:
        if img.local_path and os.path.exists(img.local_path):
            _, url = publisher.upload_image(img.local_path)
            if url:
                uploaded_urls.append(url)
                print(f"  [OK] 上传成功: {os.path.basename(img.local_path)}")
                print(f"       URL: {url[:50]}...")
    
    print(f"\n[OK] 共上传 {len(uploaded_urls)} 张图片")
    
    # 上传封面
    print("\n[步骤8] 上传封面...")
    thumb_media_id = None
    
    if cover and cover.local_path and os.path.exists(cover.local_path):
        thumb_media_id = publisher.upload_thumb(cover.local_path)
        print(f"[OK] 封面上传成功: {thumb_media_id[:30]}...")
    else:
        # 使用默认封面
        default_cover = os.path.join("data", "images", "cover.png")
        if os.path.exists(default_cover):
            thumb_media_id = publisher.upload_thumb(default_cover)
            print(f"[OK] 使用默认封面: {thumb_media_id[:30]}...")
    
    # 插入图片到文章
    print("\n[步骤9] 插入图片到文章...")
    content_with_images = orch._insert_images(article.content, uploaded_urls, images)
    
    # 保存带图片的文章
    test_path = os.path.join("data", "final_article.md")
    with open(test_path, "w", encoding="utf-8") as f:
        f.write(f"# {article.title}\n\n")
        f.write(f"> {article.summary}\n\n")
        f.write(content_with_images)
    
    print(f"[OK] 文章已保存: {test_path}")
    
    # 渲染HTML
    print("\n[步骤10] 渲染HTML...")
    html_content = StyleRenderer.render(content_with_images)
    
    html_path = os.path.join("data", "final_article.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"[OK] HTML已保存: {html_path}")
    
    # 创建草稿
    print("\n[步骤11] 创建草稿...")
    if thumb_media_id:
        draft_id = publisher.create_draft(
            title=article.title,
            content=html_content,
            thumb_media_id=thumb_media_id,
            digest=article.summary
        )
        
        if draft_id:
            print(f"[OK] 草稿创建成功!")
            print(f"     媒体ID: {draft_id}")
            print("\n请前往微信公众号后台查看草稿!")
        else:
            print("[FAIL] 草稿创建失败")
    else:
        print("[FAIL] 没有封面图，无法创建草稿")
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)

if __name__ == "__main__":
    main()
