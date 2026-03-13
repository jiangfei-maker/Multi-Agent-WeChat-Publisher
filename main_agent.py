#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
多智能体全自动公众号发布系统 - 主入口

使用方法:
    python main_agent.py                    # 默认运行
    python main_agent.py --platform baidu   # 指定平台
    python main_agent.py --model glm-4-7-flash  # 指定模型
    python main_agent.py --dry-run          # 仅生成文章，不发布
"""

import sys
import os
import argparse
import logging
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.agents.orchestrator import Orchestrator
from src.config.settings import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(
            os.path.join(settings.LOG_DIR, f"agent_{datetime.now().strftime('%Y%m%d')}.log"),
            encoding='utf-8'
        )
    ]
)
logger = logging.getLogger(__name__)

def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════════════╗
║        多智能体全自动公众号发布系统 v1.0                         ║
║        Multi-Agent WeChat Publisher                              ║
╠══════════════════════════════════════════════════════════════════╣
║  智能体: 资讯搜集 → 内容创作 → 图片处理 → 智能审核 → 自动发布    ║
║  AI模型: NVIDIA NIM (GLM-4.7 / MiniMax M2.1)                     ║
╚══════════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_environment():
    errors = []
    
    if not settings.NVIDIA_API_KEY or settings.NVIDIA_API_KEY == "nvapi-your-api-key-here":
        errors.append("NVIDIA_API_KEY 未配置，请访问 https://build.nvidia.com 获取API Key")
    
    if not settings.WECHAT_APP_ID:
        errors.append("WECHAT_APP_ID 未配置")
    
    if not settings.WECHAT_APP_SECRET:
        errors.append("WECHAT_APP_SECRET 未配置")
    
    return errors

def main():
    parser = argparse.ArgumentParser(description='多智能体全自动公众号发布系统')
    parser.add_argument(
        '--platform', 
        choices=['all', 'baidu', 'zhihu', 'weibo'],
        default='all',
        help='新闻来源平台 (default: all)'
    )
    parser.add_argument(
        '--model',
        default='z-ai/glm4.7',
        help='AI模型 (default: z-ai/glm4.7)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='仅生成文章，不发布到公众号'
    )
    parser.add_argument(
        '--api-key',
        default=None,
        help='NVIDIA API Key (优先级高于环境变量)'
    )
    
    args = parser.parse_args()
    
    print_banner()
    
    env_errors = check_environment()
    if env_errors and not args.dry_run:
        print("\n❌ 环境配置错误:")
        for error in env_errors:
            print(f"   - {error}")
        print("\n请检查 .env 文件配置后重试。")
        print("提示: 使用 --dry-run 可以在未配置微信的情况下测试文章生成。")
        sys.exit(1)
    
    print(f"\n[运行配置]")
    print(f"   - 新闻平台: {args.platform}")
    print(f"   - AI模型: {args.model}")
    print(f"   - 发布模式: {'仅生成' if args.dry_run else '发布到公众号'}")
    print()
    
    try:
        orchestrator = Orchestrator(
            api_key=args.api_key,
            model=args.model
        )
        
        result = orchestrator.run(
            platform=args.platform,
            auto_publish=not args.dry_run
        )
        
        print("\n" + "="*60)
        if result.get("success"):
            print("[OK] 工作流执行成功!")
            print("="*60)
            
            article = result.get("article", {})
            print(f"\n[文章信息]")
            print(f"   标题: {article.get('title', 'N/A')}")
            print(f"   字数: {article.get('word_count', 0)}")
            print(f"   关键词: {', '.join(article.get('keywords', []))}")
            
            review = result.get("review", {})
            print(f"\n[审核结果]")
            print(f"   状态: {review.get('status', 'N/A')}")
            print(f"   评分: {review.get('score', 0)}/100")
            
            publish = result.get("publish", {})
            if publish.get("success"):
                if publish.get("draft_id"):
                    print(f"\n[发布结果]")
                    print(f"   草稿ID: {publish.get('draft_id')}")
                    print(f"   消息: {publish.get('message')}")
                    print("\n   请前往微信公众号后台 -> 草稿箱 查看并发布。")
                elif publish.get("local_path"):
                    print(f"\n[本地文件]")
                    print(f"   路径: {publish.get('local_path')}")
            else:
                print(f"\n[FAIL] 发布失败: {publish.get('error', '未知错误')}")
                if publish.get("local_path"):
                    print(f"   本地备份: {publish.get('local_path')}")
        else:
            print("[FAIL] 工作流执行失败!")
            print("="*60)
            print(f"错误: {result.get('error', '未知错误')}")
            
            state = result.get("state", {})
            if state.get("errors"):
                print("\n错误详情:")
                for err in state["errors"]:
                    print(f"   - {err}")
        
        print("\n" + "="*60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断执行")
        sys.exit(0)
    except Exception as e:
        logger.exception("程序执行异常")
        print(f"\n❌ 程序执行异常: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
