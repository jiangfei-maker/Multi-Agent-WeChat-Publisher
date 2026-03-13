#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Pixabay图片搜索功能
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
    print("Pixabay图片搜索功能测试")
    print("="*60)
    
    from src.agents.image_agent import ImageAgent
    from src.ai.llm_client import LLMClient
    
    # 初始化
    print("\n[步骤1] 初始化...")
    client = LLMClient()
    image_agent = ImageAgent(client)
    print("[OK] 初始化完成")
    
    # 测试搜索
    print("\n[步骤2] 搜索图片...")
    keywords = ["AI人工智能", "DeepSeek大模型", "科技"]
    
    all_images = []
    for keyword in keywords:
        print(f"\n搜索关键词: {keyword}")
        images = image_agent._search_images_pixabay(keyword, max_images=3)
        print(f"找到 {len(images)} 张图片")
        all_images.extend(images)
        
        if images:
            print(f"图片URL示例:")
            for i, img in enumerate(images[:2], 1):
                print(f"  {i}. {img.url[:80]}...")
    
    # 下载图片
    print(f"\n[步骤3] 下载图片...")
    downloaded = []
    for i, img in enumerate(all_images[:5]):
        print(f"下载图片 {i+1}: {img.url[:60]}...")
        local_path = image_agent._download_image(img.url, f"test_{i+1}")
        if local_path:
            img.local_path = local_path
            downloaded.append(img)
            print(f"[OK] 保存到: {local_path}")
        else:
            print(f"[FAIL] 下载失败")
    
    print(f"\n[OK] 成功下载 {len(downloaded)} 张图片")
    
    for i, img in enumerate(downloaded, 1):
        print(f"  {i}. {os.path.basename(img.local_path)}")

if __name__ == "__main__":
    main()
