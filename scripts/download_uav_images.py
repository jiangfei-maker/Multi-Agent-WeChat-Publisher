
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
from src.config.settings import settings

def download_image(url, save_path):
    """下载图片"""
    if os.path.exists(save_path):
        print(f"图片已存在: {save_path}")
        return save_path
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        proxies = None
        if settings.WECHAT_PROXY:
            proxies = {"http": settings.WECHAT_PROXY, "https": settings.WECHAT_PROXY}
        
        response = requests.get(url, headers=headers, timeout=30, proxies=proxies)
        response.raise_for_status()
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, 'wb') as f:
            f.write(response.content)
        print(f"下载成功: {save_path}")
        return save_path
    except Exception as e:
        print(f"下载失败: {e}")
        return None

def download_uav_images():
    """下载无人机相关图片"""
    output_dir = os.path.join(settings.DATA_DIR, "images")
    os.makedirs(output_dir, exist_ok=True)
    
    images = {
        "uav_cover.jpg": "https://images.unsplash.com/photo-1473968512647-3e447244af8f?w=1200&q=80",
        "uav_delivery.jpg": "https://images.unsplash.com/photo-1527977966376-1c8408f9f108?w=1200&q=80",
        "uav_logistics.jpg": "https://images.unsplash.com/photo-1521405924368-64c5b84bec60?w=1200&q=80",
        "uav_tech.jpg": "https://images.unsplash.com/photo-1508614589041-895b88991e3e?w=1200&q=80",
        "uav_future.jpg": "https://images.unsplash.com/photo-1485827404703-89b55fcc595e?w=1200&q=80",
    }
    
    downloaded = []
    for filename, url in images.items():
        save_path = os.path.join(output_dir, filename)
        result = download_image(url, save_path)
        if result:
            downloaded.append(result)
    
    return downloaded

if __name__ == "__main__":
    images = download_uav_images()
    print(f"\n共下载 {len(images)} 张图片")
    for img in images:
        print(f"  - {img}")
