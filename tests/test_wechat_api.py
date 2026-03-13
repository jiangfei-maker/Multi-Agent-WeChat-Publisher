#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试微信公众号API连接和草稿创建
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
    print("微信公众号API测试")
    print("="*60)
    
    from src.core.publisher import WeChatPublisher
    from src.core.style_renderer import StyleRenderer
    from src.config.settings import settings
    
    print(f"\n配置信息:")
    print(f"  APP_ID: {settings.WECHAT_APP_ID[:10]}...")
    print(f"  APP_SECRET: {settings.WECHAT_APP_SECRET[:10]}...")
    
    try:
        publisher = WeChatPublisher()
        
        print("\n[步骤1] 获取 Access Token...")
        token = publisher.get_access_token()
        print(f"[OK] Token: {token[:20]}...")
        
        print("\n[步骤2] 上传默认封面图...")
        default_cover = os.path.join("data", "images", "cover.png")
        if os.path.exists(default_cover):
            thumb_media_id = publisher.upload_thumb(default_cover)
            print(f"[OK] 封面图上传成功: {thumb_media_id}")
        else:
            print(f"[FAIL] 未找到默认封面图: {default_cover}")
            return
        
        print("\n[步骤3] 创建测试草稿...")
        
        test_title = "测试文章 - 多智能体系统"
        test_content = """
# 测试文章

这是一篇测试文章，用于验证微信公众号API连接。

## 测试内容

- 测试点1: API连接
- 测试点2: 草稿创建
- 测试点3: HTML渲染

---
*生成时间: 2026-02-13*
"""
        
        html_content = StyleRenderer.render(test_content)
        
        draft_id = publisher.create_draft(
            title=test_title,
            content=html_content,
            thumb_media_id=thumb_media_id,
            digest="这是一篇测试文章"
        )
        
        print(f"[OK] 草稿创建成功!")
        print(f"  草稿ID: {draft_id}")
        print(f"\n请前往微信公众号后台 -> 草稿箱 查看测试文章。")
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        print(f"\n请检查:")
        print(f"  1. .env 文件中的 WECHAT_APP_ID 和 WECHAT_APP_SECRET 是否正确")
        print(f"  2. 微信公众号是否已开通草稿箱功能")
        print(f"  3. 网络连接是否正常")

if __name__ == "__main__":
    main()
