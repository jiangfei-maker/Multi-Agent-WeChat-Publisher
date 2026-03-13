
import requests
import os
import logging
from src.config.settings import settings

logger = logging.getLogger(__name__)

class ImageDownloader:
    @staticmethod
    def download(url, save_path):
        """从 URL 下载图片并保存到本地"""
        if os.path.exists(save_path):
            logger.info(f"图片已存在，跳过下载: {save_path}")
            return save_path

        try:
            logger.info(f"正在从网络下载图片: {url}")
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            proxies = None
            if settings.WECHAT_PROXY:
                proxies = {
                    "http": settings.WECHAT_PROXY,
                    "https": settings.WECHAT_PROXY
                }
            
            response = requests.get(url, headers=headers, timeout=30, proxies=proxies)
            response.raise_for_status()
            
            # 确保目录存在
            os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
                
            logger.info(f"图片已保存至: {save_path}")
            return save_path
        except Exception as e:
            logger.error(f"下载图片失败: {e}")
            return None
