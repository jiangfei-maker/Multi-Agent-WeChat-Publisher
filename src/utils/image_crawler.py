#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
图片爬虫模块 - 从网络搜索并下载图片
"""

import requests
import os
import re
import logging
from urllib.parse import quote_plus, urljoin
from typing import List, Tuple
import time

logger = logging.getLogger(__name__)


class ImageCrawler:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def search_images(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        搜索图片并返回图片URL列表
        优先使用百度图片搜索（对中文支持最好）
        """
        images = []
        
        images.extend(self._search_from_baidu_images(keyword, max_images))
        
        if len(images) < max_images:
            images.extend(self._search_from_bing_images(keyword, max_images - len(images)))
        
        if len(images) < max_images:
            images.extend(self._search_from_sogou(keyword, max_images - len(images)))
        
        return images[:max_images]
    
    def _search_from_baidu_images(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从百度图片搜索获取图片URL
        百度图片对中文关键词支持最好
        """
        images = []
        
        try:
            encoded_keyword = quote_plus(keyword)
            
            pn = 0
            while len(images) < max_images:
                search_url = f"https://image.baidu.com/search/acjson?tn=resultjson_com&word={encoded_keyword}&pn={pn}&rn=30"
                
                headers = {
                    **self.headers,
                    "Referer": f"https://image.baidu.com/search/index?tn=baiduimage&word={encoded_keyword}",
                }
                
                response = self.session.get(search_url, headers=headers, timeout=15)
                
                if response.status_code != 200:
                    logger.warning(f"百度图片API返回错误: {response.status_code}")
                    break
                
                try:
                    data = response.json()
                    items = data.get("data", [])
                    
                    if not items:
                        logger.info(f"百度图片API返回空数据")
                        break
                    
                    for item in items:
                        if len(images) >= max_images:
                            break
                        
                        if not isinstance(item, dict):
                            continue
                        
                        url = item.get("hoverURL") or item.get("middleURL") or item.get("objURL") or item.get("thumbURL")
                        
                        if url and url.startswith("http"):
                            if url not in images and self._is_valid_image_url(url):
                                images.append(url)
                                logger.info(f"百度找到图片: {url[:80]}...")
                    
                    pn += 30
                    
                    if len(images) >= max_images:
                        break
                        
                except Exception as e:
                    logger.warning(f"解析百度图片JSON失败: {e}")
                    break
            
            logger.info(f"百度搜索到 {len(images)} 张图片 (关键词: {keyword})")
            
        except Exception as e:
            logger.error(f"百度图片搜索失败: {e}")
        
        return images
    
    def _search_from_bing_images(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从Bing图片搜索获取图片URL
        """
        images = []
        
        try:
            encoded_keyword = quote_plus(keyword)
            search_url = f"https://www.bing.com/images/search?q={encoded_keyword}&first=1&count=35&FORM=HDRSC2"
            
            headers = {
                **self.headers,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
                "Accept-Encoding": "gzip, deflate, br",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
            }
            
            response = self.session.get(search_url, headers=headers, timeout=15)
            response.raise_for_status()
            
            patterns = [
                r'murl":"(https?://[^"]+)"',
                r'"contentUrl":"(https?://[^"]+)"',
                r'data-murl="(https?://[^"]+)"',
                r'"turl":"(https?://[^"]+)"',
                r'"imgurl":"(https?://[^"]+)"',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, response.text)
                
                for url in matches:
                    if len(images) >= max_images:
                        break
                    
                    url = url.replace("\\u002f", "/").replace("\\u003a", ":")
                    url = url.replace("\\u003f", "?").replace("\\u003d", "=").replace("\\u0026", "&")
                    url = url.replace("\\/", "/")
                    
                    if url.startswith("http") and url not in images:
                        if self._is_valid_image_url(url):
                            images.append(url)
                            logger.info(f"Bing找到图片: {url[:80]}...")
                
                if len(images) >= max_images:
                    break
            
            logger.info(f"Bing搜索到 {len(images)} 张图片 (关键词: {keyword})")
            
        except Exception as e:
            logger.error(f"Bing图片搜索失败: {e}")
        
        return images
    
    def _search_from_unsplash_api(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从Unsplash搜索页面爬取图片URL
        """
        images = []
        
        try:
            encoded_keyword = quote_plus(keyword)
            search_url = f"https://unsplash.com/s/photos/{encoded_keyword}"
            
            response = self.session.get(search_url, timeout=15)
            response.raise_for_status()
            
            patterns = [
                r'"urls":\s*\{[^}]*"regular":\s*"([^"]+)"',
                r'"urls":\s*\{[^}]*"small":\s*"([^"]+)"',
                r'"download"\s*:\s*"([^"]+)"',
                r'srcset="([^"]+)"',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, response.text)
                
                for url in matches:
                    if len(images) >= max_images:
                        break
                    
                    url = url.replace("\\u002f", "/")
                    
                    if url.startswith("http") and url not in images:
                        if any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp', 'images']):
                            images.append(url)
                            logger.info(f"Unsplash找到图片: {url[:80]}...")
                
                if len(images) >= max_images:
                    break
            
            logger.info(f"Unsplash搜索到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"Unsplash图片搜索失败: {e}")
        
        return images
    
    def _search_from_unsplash(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从Unsplash获取图片URL
        """
        images = []
        
        try:
            for i in range(max_images):
                try:
                    width = 1600
                    height = 900
                    random_num = int(time.time() * 1000) + i
                    
                    search_url = f"https://picsum.photos/{width}/{height}?random={random_num}"
                    
                    response = self.session.get(search_url, timeout=15, allow_redirects=True)
                    
                    if response.status_code == 200 and response.url:
                        images.append(response.url)
                        logger.info(f"Picsum找到图片: {response.url[:80]}...")
                        time.sleep(0.3)
                except Exception as e:
                    logger.warning(f"Picsum单张图片获取失败: {e}")
                    continue
            
            logger.info(f"Picsum搜索到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"Picsum图片搜索失败: {e}")
        
        return images
    
    def _search_from_pexels(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从Pexels获取图片URL
        """
        images = []
        
        try:
            search_url = f"https://images.pexels.com/photos/1000/1000?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=1"
            
            for i in range(max_images):
                try:
                    response = self.session.get(search_url, timeout=15, allow_redirects=True)
                    
                    if response.status_code == 200 and response.url:
                        images.append(response.url)
                        logger.info(f"Pexels找到图片: {response.url[:80]}...")
                        time.sleep(0.5)
                except Exception as e:
                    logger.warning(f"Pexels单张图片获取失败: {e}")
                    continue
            
            logger.info(f"Pexels搜索到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"Pexels图片搜索失败: {e}")
        
        return images
    
    def _search_from_bing(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从Bing图片搜索获取图片URL
        """
        images = []
        
        try:
            search_url = f"https://www.bing.com/images/search?q={quote_plus(keyword)}&first=1&count=35"
            
            response = self.session.get(search_url, timeout=15)
            response.raise_for_status()
            
            pattern = r'murl":"(https?://[^"]+)"'
            matches = re.findall(pattern, response.text)
            
            for url in matches[:max_images]:
                url = url.replace("\\u002f", "/").replace("\\u003a", ":")
                url = url.replace("\\u003f", "?").replace("\\u003d", "=").replace("\\u0026", "&")
                
                if self._is_valid_image_url(url):
                    images.append(url)
                    logger.info(f"Bing找到图片: {url[:80]}...")
            
            logger.info(f"Bing搜索到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"Bing图片搜索失败: {e}")
        
        return images
    
    def _search_from_sogou(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从搜狗图片搜索获取图片URL
        """
        images = []
        
        try:
            search_url = f"https://pic.sogou.com/pics?query={quote_plus(keyword)}"
            
            response = self.session.get(search_url, timeout=15)
            response.raise_for_status()
            
            pattern = r'"thumbUrl":"(https?://[^"]+)"'
            matches = re.findall(pattern, response.text)
            
            for url in matches[:max_images]:
                url = url.replace("\\/", "/")
                
                if self._is_valid_image_url(url):
                    images.append(url)
                    logger.info(f"搜狗找到图片: {url[:80]}...")
            
            logger.info(f"搜狗搜索到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"搜狗图片搜索失败: {e}")
        
        return images
    
    def _search_from_picsum(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从Picsum获取随机高质量图片URL（作为最后的备选）
        """
        images = []
        
        try:
            for i in range(max_images):
                try:
                    width = 1600
                    height = 900
                    random_num = int(time.time() * 1000) + i
                    
                    image_url = f"https://picsum.photos/{width}/{height}?random={random_num}"
                    images.append(image_url)
                    logger.info(f"Picsum找到图片: {image_url}")
                    time.sleep(0.1)
                except Exception as e:
                    logger.warning(f"Picsum单张图片获取失败: {e}")
                    continue
            
            logger.info(f"Picsum搜索到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"Picsum图片搜索失败: {e}")
        
        return images
    
    def _search_from_baidu(self, keyword: str, max_images: int = 5) -> List[str]:
        """
        从百度图片搜索获取图片URL
        """
        images = []
        
        try:
            search_url = f"https://image.baidu.com/search/index?tn=baiduimage&word={quote_plus(keyword)}"
            
            response = self.session.get(search_url, timeout=15)
            response.raise_for_status()
            
            patterns = [
                r'"hoverURL":"([^"]+)"',
                r'"thumbURL":"([^"]+)"',
                r'"middleURL":"([^"]+)"',
                r'"objURL":"([^"]+)"',
                r'data-imgurl="([^"]+)"',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, response.text)
                
                for url in matches:
                    if len(images) >= max_images:
                        break
                    
                    url = url.replace("\\/", "/")
                    
                    if url.startswith("http"):
                        images.append(url)
                        logger.info(f"百度找到图片: {url[:80]}...")
                
                if len(images) >= max_images:
                    break
            
            logger.info(f"百度搜索到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"百度图片搜索失败: {e}")
        
        return images
    
    def extract_images_from_url(self, url: str, max_images: int = 5) -> List[str]:
        """
        从网页中提取图片URL
        """
        images = []
        
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            patterns = [
                r'<img[^>]+src=["\']([^"\']+)["\']',
                r'<img[^>]+data-src=["\']([^"\']+)["\']',
                r'"imageUrl":"([^"]+)"',
                r'"img_url":"([^"]+)"',
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, response.text)
                
                for img_url in matches:
                    if len(images) >= max_images:
                        break
                    
                    if img_url.startswith("//"):
                        img_url = "https:" + img_url
                    elif not img_url.startswith("http"):
                        img_url = urljoin(url, img_url)
                    
                    if self._is_valid_image_url(img_url):
                        images.append(img_url)
                        logger.info(f"从网页提取图片: {img_url[:80]}...")
                
                if len(images) >= max_images:
                    break
            
            logger.info(f"从网页提取到 {len(images)} 张图片")
            
        except Exception as e:
            logger.error(f"从网页提取图片失败: {e}")
        
        return images
    
    def _is_valid_image_url(self, url: str) -> bool:
        """
        检查是否是有效的图片URL
        """
        if not url or not url.startswith("http"):
            return False
        
        valid_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.gif']
        url_lower = url.lower()
        
        for ext in valid_extensions:
            if ext in url_lower:
                return True
        
        if 'image' in url_lower or 'img' in url_lower or 'pic' in url_lower or 'photo' in url_lower:
            return True
        
        return False
    
    def download_image(self, url: str, save_path: str, max_retries: int = 3) -> bool:
        """
        下载图片到本地
        """
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=30, stream=True)
                response.raise_for_status()
                
                content_type = response.headers.get('Content-Type', '')
                if 'image' not in content_type and not any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']):
                    logger.warning(f"非图片类型: {content_type}")
                    return False
                
                os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
                
                with open(save_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                
                logger.info(f"图片下载成功: {save_path}")
                return True
                
            except Exception as e:
                logger.warning(f"下载失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(1)
        
        logger.error(f"图片下载失败: {url}")
        return False
    
    def search_and_download(self, keyword: str, save_dir: str, max_images: int = 5) -> List[str]:
        """
        搜索并下载图片，返回本地路径列表
        """
        os.makedirs(save_dir, exist_ok=True)
        
        image_urls = self.search_images(keyword, max_images * 2)
        
        downloaded = []
        for i, url in enumerate(image_urls):
            if len(downloaded) >= max_images:
                break
            
            ext = '.jpg'
            if '.png' in url.lower():
                ext = '.png'
            elif '.webp' in url.lower():
                ext = '.webp'
            
            save_path = os.path.join(save_dir, f"img_{len(downloaded) + 1}{ext}")
            
            if self.download_image(url, save_path):
                downloaded.append(save_path)
        
        logger.info(f"成功下载 {len(downloaded)} 张图片")
        return downloaded


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    crawler = ImageCrawler()
    
    print("="*60)
    print("图片爬虫测试")
    print("="*60)
    
    keywords = ["AI人工智能", "科技", "DeepSeek"]
    
    for keyword in keywords:
        print(f"\n搜索关键词: {keyword}")
        urls = crawler.search_images(keyword, max_images=3)
        print(f"找到 {len(urls)} 张图片")
        
        for i, url in enumerate(urls, 1):
            print(f"  {i}. {url[:80]}...")
    
    print("\n测试下载功能...")
    downloaded = crawler.search_and_download("AI人工智能", "data/images/test", max_images=2)
    print(f"下载完成: {downloaded}")
