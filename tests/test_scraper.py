
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试新闻爬虫"""

import sys
import os

sys.path.insert(0, 'src')

print("="*60)
print("新闻爬虫测试")
print("="*60)

from src.core.news_scraper import NewsScraper

scraper = NewsScraper()

print("\n[1] 测试百度热搜...")
try:
    baidu = scraper.get_baidu_hot()
    print(f"  ✅ 成功获取 {len(baidu)} 条百度热搜")
    if baidu:
        for i, item in enumerate(baidu[:3], 1):
            print(f"     {i}. {item['title']}")
except Exception as e:
    print(f"  ❌ 失败: {e}")

print("\n[2] 测试知乎热榜...")
try:
    zhihu = scraper.get_zhihu_hot()
    print(f"  ✅ 成功获取 {len(zhihu)} 条知乎热榜")
    if zhihu:
        for i, item in enumerate(zhihu[:3], 1):
            print(f"     {i}. {item['title']}")
except Exception as e:
    print(f"  ❌ 失败: {e}")

print("\n[3] 测试微博热搜...")
try:
    weibo = scraper.get_weibo_hot()
    print(f"  ✅ 成功获取 {len(weibo)} 条微博热搜")
    if weibo:
        for i, item in enumerate(weibo[:3], 1):
            print(f"     {i}. {item['title']}")
except Exception as e:
    print(f"  ❌ 失败: {e}")

print("\n" + "="*60)
print("测试完成")
print("="*60)
