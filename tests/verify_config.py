
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""验证项目配置"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("=" * 60)
print("项目配置验证")
print("=" * 60)

# 1. 检查settings
print("\n[1/5] 检查配置模块...")
try:
    from src.config.settings import settings
    print("  ✅ settings 模块导入成功")
    print(f"  - BASE_DIR: {settings.BASE_DIR}")
    print(f"  - DATA_DIR: {settings.DATA_DIR}")
    print(f"  - NVIDIA_API_KEY 已配置: {bool(settings.NVIDIA_API_KEY)}")
    print(f"  - WECHAT_APP_ID 已配置: {bool(settings.WECHAT_APP_ID)}")
except Exception as e:
    print(f"  ❌ 失败: {e}")
    sys.exit(1)

# 2. 检查目录
print("\n[2/5] 检查必要目录...")
dirs_to_check = [
    settings.DATA_DIR,
    settings.CHART_DIR,
    settings.IMAGE_DIR,
    settings.LOG_DIR,
]

for dir_path in dirs_to_check:
    if os.path.exists(dir_path):
        print(f"  ✅ {dir_path} 存在")
    else:
        print(f"  ⚠️ {dir_path} 不存在，正在创建...")
        os.makedirs(dir_path, exist_ok=True)
        print(f"  ✅ {dir_path} 已创建")

# 3. 检查AI模块
print("\n[3/5] 检查AI模块...")
try:
    from src.ai.llm_client import LLMClient
    print("  ✅ LLMClient 模块导入成功")
except Exception as e:
    print(f"  ❌ 失败: {e}")
    sys.exit(1)

# 4. 检查智能体模块
print("\n[4/5] 检查智能体模块...")
try:
    from src.agents.base_agent import AgentResult
    from src.agents.news_agent import NewsAgent
    from src.agents.writer_agent import WriterAgent
    from src.agents.image_agent import ImageAgent
    from src.agents.review_agent import ReviewAgent
    from src.agents.orchestrator import Orchestrator
    print("  ✅ 所有智能体模块导入成功")
except Exception as e:
    print(f"  ❌ 失败: {e}")
    sys.exit(1)

# 5. 检查核心模块
print("\n[5/5] 检查核心模块...")
try:
    from src.core.news_scraper import NewsScraper
    from src.core.publisher import WeChatPublisher
    from src.core.style_renderer import StyleRenderer
    print("  ✅ 所有核心模块导入成功")
except Exception as e:
    print(f"  ❌ 失败: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ 所有验证通过！")
print("=" * 60)
