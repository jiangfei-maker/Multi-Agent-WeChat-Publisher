
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试各个模块"""

import sys
import os

sys.path.insert(0, 'src')

print("="*60)
print("模块测试")
print("="*60)

# 测试1: settings
print("\n[1] 测试settings...")
try:
    from src.config.settings import settings
    print(f"  ✅ settings加载成功")
    print(f"     BASE_DIR: {settings.BASE_DIR}")
    print(f"     NVIDIA_API_KEY: {settings.NVIDIA_API_KEY[:20]}..." if settings.NVIDIA_API_KEY else "     NVIDIA_API_KEY: None")
except Exception as e:
    print(f"  ❌ 失败: {e}")

# 测试2: LLMClient
print("\n[2] 测试LLMClient...")
try:
    from src.ai.llm_client import LLMClient
    print("  ✅ LLMClient导入成功")
    try:
        client = LLMClient()
        print("  ✅ LLMClient初始化成功")
    except Exception as e:
        print(f"  ⚠️ 初始化失败: {e}")
except Exception as e:
    print(f"  ❌ 导入失败: {e}")

# 测试3: NewsScraper
print("\n[3] 测试NewsScraper...")
try:
    from src.core.news_scraper import NewsScraper
    print("  ✅ NewsScraper导入成功")
    scraper = NewsScraper()
    print("  ✅ NewsScraper初始化成功")
    try:
        hot = scraper.get_baidu_hot()
        print(f"  ✅ 百度热搜获取成功: {len(hot)}条")
        if hot:
            print(f"     示例: {hot[0]['title'][:30]}...")
    except Exception as e:
        print(f"  ⚠️ 热搜获取失败: {e}")
except Exception as e:
    print(f"  ❌ 导入失败: {e}")

# 测试4: WeChatPublisher
print("\n[4] 测试WeChatPublisher...")
try:
    from src.core.publisher import WeChatPublisher
    print("  ✅ WeChatPublisher导入成功")
    publisher = WeChatPublisher()
    print("  ✅ WeChatPublisher初始化成功")
except Exception as e:
    print(f"  ❌ 导入失败: {e}")

print("\n" + "="*60)
print("测试完成")
print("="*60)
