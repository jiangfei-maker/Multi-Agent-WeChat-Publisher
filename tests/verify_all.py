#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
项目功能验证脚本
验证所有核心功能是否正常工作
"""

import sys
import os
import io
import json
import time
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')

RESULTS = []

def log_result(name, success, message=""):
    RESULTS.append({"name": name, "success": success, "message": message})
    status = "[OK]" if success else "[FAIL]"
    print(f"{status} {name}")
    if message:
        print(f"    {message}")

print("="*70)
print("项目功能验证 - 开始时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("="*70)

# ========== 测试1: 配置模块 ==========
print("\n" + "="*70)
print("测试1: 配置模块")
print("="*70)

try:
    from src.config.settings import settings
    log_result("配置模块导入", True)
    print(f"    BASE_DIR: {settings.BASE_DIR}")
    print(f"    NVIDIA_API_KEY: {'已配置' if settings.NVIDIA_API_KEY else '未配置'}")
    print(f"    WECHAT_APP_ID: {'已配置' if settings.WECHAT_APP_ID else '未配置'}")
except Exception as e:
    log_result("配置模块导入", False, str(e))

# ========== 测试2: NVIDIA API连接 ==========
print("\n" + "="*70)
print("测试2: NVIDIA API连接")
print("="*70)

try:
    from src.ai.llm_client import LLMClient
    log_result("LLMClient导入", True)
    
    client = LLMClient()
    log_result("LLMClient初始化", True, f"模型: {client.model}")
    
    print("    正在测试API调用...")
    response = client.simple_chat("请回复: 测试成功", max_tokens=50)
    log_result("NVIDIA API调用", True, f"响应: {response[:50]}...")
except Exception as e:
    log_result("NVIDIA API测试", False, str(e))

# ========== 测试3: 新闻爬取 ==========
print("\n" + "="*70)
print("测试3: 新闻爬取")
print("="*70)

try:
    from src.core.news_scraper import NewsScraper
    log_result("NewsScraper导入", True)
    
    scraper = NewsScraper()
    log_result("NewsScraper初始化", True)
    
    print("    正在获取百度热搜...")
    baidu = scraper.get_baidu_hot()
    log_result("百度热搜", len(baidu) > 0, f"获取{len(baidu)}条")
    if baidu:
        print(f"    示例: {baidu[0]['title']}")
    
    print("    正在获取知乎热榜...")
    zhihu = scraper.get_zhihu_hot()
    log_result("知乎热榜", len(zhihu) > 0, f"获取{len(zhihu)}条")
    
    print("    正在获取微博热搜...")
    weibo = scraper.get_weibo_hot()
    log_result("微博热搜", len(weibo) > 0, f"获取{len(weibo)}条")
    
except Exception as e:
    log_result("新闻爬取测试", False, str(e))

# ========== 测试4: 智能体模块 ==========
print("\n" + "="*70)
print("测试4: 智能体模块")
print("="*70)

try:
    from src.agents.base_agent import AgentResult
    from src.agents.news_agent import NewsAgent
    from src.agents.writer_agent import WriterAgent
    from src.agents.image_agent import ImageAgent
    from src.agents.review_agent import ReviewAgent
    from src.agents.orchestrator import Orchestrator
    log_result("智能体模块导入", True)
except Exception as e:
    log_result("智能体模块导入", False, str(e))

# ========== 测试5: 微信公众号发布 ==========
print("\n" + "="*70)
print("测试5: 微信公众号发布")
print("="*70)

try:
    from src.core.publisher import WeChatPublisher
    log_result("WeChatPublisher导入", True)
    
    publisher = WeChatPublisher()
    log_result("WeChatPublisher初始化", True)
    
    print("    正在获取access_token...")
    token = publisher.get_access_token()
    if token:
        log_result("获取access_token", True, f"Token: {token[:20]}...")
    else:
        log_result("获取access_token", False, "返回空token")
except Exception as e:
    log_result("微信公众号测试", False, str(e))

# ========== 测试6: 样式渲染 ==========
print("\n" + "="*70)
print("测试6: 样式渲染")
print("="*70)

try:
    from src.core.style_renderer import StyleRenderer
    log_result("StyleRenderer导入", True)
    
    test_content = "# 测试标题\n\n这是一段测试内容。\n\n## 二级标题\n\n更多内容..."
    html = StyleRenderer.render(test_content)
    log_result("样式渲染", len(html) > 0, f"生成{len(html)}字符HTML")
except Exception as e:
    log_result("样式渲染测试", False, str(e))

# ========== 测试7: 图片处理 ==========
print("\n" + "="*70)
print("测试7: 图片处理模块")
print("="*70)

try:
    from src.utils.image_crawler import ImageCrawler
    from src.utils.image_downloader import ImageDownloader
    log_result("图片处理模块导入", True)
except Exception as e:
    log_result("图片处理模块导入", False, str(e))

# ========== 测试8: 目录结构 ==========
print("\n" + "="*70)
print("测试8: 目录结构检查")
print("="*70)

required_dirs = [
    settings.DATA_DIR,
    settings.CHART_DIR,
    settings.IMAGE_DIR,
    settings.LOG_DIR
]

for dir_path in required_dirs:
    if os.path.exists(dir_path):
        log_result(f"目录检查: {os.path.basename(dir_path)}", True)
    else:
        print(f"    创建目录: {dir_path}")
        os.makedirs(dir_path, exist_ok=True)
        log_result(f"目录检查: {os.path.basename(dir_path)}", True, "已创建")

# ========== 汇总结果 ==========
print("\n" + "="*70)
print("验证结果汇总")
print("="*70)

total = len(RESULTS)
passed = sum(1 for r in RESULTS if r["success"])
failed = total - passed

print(f"\n总计: {passed}/{total} 通过")

if failed > 0:
    print(f"\n失败项目:")
    for r in RESULTS:
        if not r["success"]:
            print(f"  - {r['name']}: {r['message']}")

print("\n" + "="*70)
print("验证完成 - 结束时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("="*70)

# 保存结果到文件
result_file = os.path.join(settings.LOG_DIR, "verification_result.json")
with open(result_file, "w", encoding="utf-8") as f:
    json.dump({
        "timestamp": datetime.now().isoformat(),
        "total": total,
        "passed": passed,
        "failed": failed,
        "results": RESULTS
    }, f, ensure_ascii=False, indent=2)
print(f"\n结果已保存到: {result_file}")
