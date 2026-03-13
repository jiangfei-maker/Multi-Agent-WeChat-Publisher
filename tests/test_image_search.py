#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
图片搜索功能测试 - 验证图片内容与关键词匹配
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import logging
import time
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    print("="*70)
    print("图片搜索功能测试")
    print("="*70)
    print("\n此测试将搜索多个关键词的图片，请检查下载的图片是否与关键词匹配")
    print("-"*70)
    
    from src.utils.image_crawler import ImageCrawler
    
    crawler = ImageCrawler()
    
    test_keywords = [
        "AI人工智能机器人",
        "DeepSeek大模型",
        "神经网络深度学习",
        "科技芯片半导体",
        "程序员写代码"
    ]
    
    test_dir = os.path.join("data", "image_test", datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(test_dir, exist_ok=True)
    
    print(f"\n图片将保存到: {test_dir}")
    print("-"*70)
    
    all_results = {}
    
    for keyword in test_keywords:
        print(f"\n{'='*70}")
        print(f"测试关键词: {keyword}")
        print("="*70)
        
        keyword_dir = os.path.join(test_dir, keyword.replace("/", "_"))
        os.makedirs(keyword_dir, exist_ok=True)
        
        print(f"\n[步骤1] 搜索图片...")
        urls = crawler.search_images(keyword, max_images=3)
        
        print(f"\n[结果] 找到 {len(urls)} 张图片URL:")
        for i, url in enumerate(urls, 1):
            print(f"  {i}. {url[:100]}...")
        
        print(f"\n[步骤2] 下载图片...")
        downloaded = []
        
        for i, url in enumerate(urls):
            if len(downloaded) >= 3:
                break
            
            ext = '.jpg'
            if '.png' in url.lower():
                ext = '.png'
            elif '.webp' in url.lower():
                ext = '.webp'
            
            save_path = os.path.join(keyword_dir, f"{keyword.replace('/', '_')}_{i+1}{ext}")
            
            print(f"\n  下载第 {i+1} 张图片...")
            print(f"  URL: {url[:80]}...")
            
            if crawler.download_image(url, save_path):
                downloaded.append(save_path)
                print(f"  [OK] 保存到: {save_path}")
                
                file_size = os.path.getsize(save_path)
                print(f"  [OK] 文件大小: {file_size / 1024:.1f} KB")
            else:
                print(f"  [FAIL] 下载失败")
            
            time.sleep(0.5)
        
        all_results[keyword] = {
            "urls": urls,
            "downloaded": downloaded
        }
        
        print(f"\n[完成] 关键词 '{keyword}' 下载了 {len(downloaded)} 张图片")
        print(f"图片保存在: {keyword_dir}")
    
    print("\n" + "="*70)
    print("测试完成！")
    print("="*70)
    
    print("\n测试结果汇总:")
    print("-"*70)
    
    total_downloaded = 0
    for keyword, result in all_results.items():
        count = len(result["downloaded"])
        total_downloaded += count
        status = "[OK]" if count > 0 else "[FAIL]"
        print(f"  {status} {keyword}: {count} 张图片")
    
    print("-"*70)
    print(f"总计下载: {total_downloaded} 张图片")
    print(f"保存目录: {test_dir}")
    
    print("\n" + "="*70)
    print("请手动检查以下目录中的图片是否与关键词匹配:")
    print(f"  {os.path.abspath(test_dir)}")
    print("="*70)
    
    print("\n检查要点:")
    print("  1. 图片内容是否与搜索关键词相关")
    print("  2. 图片是否清晰可用")
    print("  3. 图片是否适合用于公众号文章配图")
    
    print("\n如果图片与关键词不匹配，请告知我，我会进一步优化搜索算法。")

if __name__ == "__main__":
    main()
