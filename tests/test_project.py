
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, 'src')

print("="*60)
print("开始测试项目")
print("="*60)

# 测试1: 导入settings
print("\n[测试1] 导入配置...")
try:
    from src.config.settings import settings
    print("  OK 成功")
    print("  - BASE_DIR:", settings.BASE_DIR)
except Exception as e:
    print("  FAIL 失败:", e)
    import traceback
    traceback.print_exc()

# 测试2: 导入news_scraper
print("\n[测试2] 导入新闻爬虫...")
try:
    from src.core.news_scraper import NewsScraper
    print("  OK 成功")
    scraper = NewsScraper()
    print("  OK 初始化成功")
except Exception as e:
    print("  FAIL 失败:", e)
    import traceback
    traceback.print_exc()

# 测试3: 获取百度热搜
print("\n[测试3] 获取百度热搜...")
try:
    hot = scraper.get_baidu_hot()
    print("  OK 成功获取", len(hot), "条")
    if hot:
        print("  示例:", hot[0]['title'])
except Exception as e:
    print("  FAIL 失败:", e)
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("测试结束")
print("="*60)
