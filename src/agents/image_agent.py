import os
import logging
import requests
import re
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from urllib.parse import quote_plus

from src.agents.base_agent import BaseAgent, AgentResult
from src.agents.writer_agent import Article
from src.ai.llm_client import LLMClient
from src.ai.prompts import PromptTemplates
from src.config.settings import settings
from src.utils.image_crawler import ImageCrawler

logger = logging.getLogger(__name__)

@dataclass
class ImageInfo:
    url: str
    local_path: str = ""
    caption: str = ""
    source: str = ""
    width: int = 0
    height: int = 0

class ImageAgent(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__("ImageAgent", llm_client)
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        self.image_dir = os.path.join(settings.DATA_DIR, "images")
        os.makedirs(self.image_dir, exist_ok=True)
        self.crawler = ImageCrawler()
        
    def execute(self, article: Article, max_images: int = 5, materials=None) -> AgentResult:
        return self.search_and_download(article, max_images, materials)
    
    def search_and_download(self, article: Article, max_images: int = 5, materials=None) -> AgentResult:
        try:
            logger.info("开始处理文章配图...")
            
            search_queries = self._extract_search_queries(article)
            logger.info(f"生成 {len(search_queries)} 个搜索关键词组合")
            
            downloaded = []
            
            if materials:
                article_images = self._extract_images_from_articles(materials, max_images=3)
                logger.info(f"从新闻文章提取 {len(article_images)} 张图片")
                
                for i, img in enumerate(article_images):
                    if len(downloaded) >= max_images:
                        break
                    local_path = self._download_image(img.url, f"img_{len(downloaded) + 1}")
                    if local_path:
                        img.local_path = local_path
                        downloaded.append(img)
            
            if len(downloaded) < max_images:
                for i, query in enumerate(search_queries[:max_images]):
                    if len(downloaded) >= max_images:
                        break
                    
                    keyword_images = self.crawler.search_images(query, max_images=2)
                    logger.info(f"从网络搜索到 {len(keyword_images)} 张图片 (关键词: {query})")
                    
                    for url in keyword_images:
                        if len(downloaded) >= max_images:
                            break
                        
                        local_path = self._download_image(url, f"img_{len(downloaded) + 1}")
                        if local_path:
                            downloaded.append(ImageInfo(
                                url=url,
                                local_path=local_path,
                                caption=query,
                                source="Web"
                            ))
            
            if not downloaded:
                logger.info("网络图片下载失败，使用本地图片库")
                downloaded = self._select_local_images(article, max_images)
            
            downloaded = self._generate_captions_per_image(article, downloaded)
            
            cover = self._select_or_create_cover(downloaded, article)
            
            return AgentResult(
                success=True,
                data={
                    "images": downloaded,
                    "cover": cover,
                    "keywords": search_queries
                },
                message=f"成功获取 {len(downloaded)} 张配图"
            )
            
        except Exception as e:
            logger.error(f"图片处理失败: {e}")
            return AgentResult(
                success=False,
                data=None,
                message="图片处理失败",
                error=str(e)
            )
    
    def _extract_search_queries(self, article: Article) -> List[str]:
        """
        提取多个搜索关键词组合，确保图片与文章高度相关
        优先从文章中的图片标注提取，其次根据段落内容生成
        """
        queries = []
        
        image_markers = re.findall(r'【图片[：:]\s*([^】]+)】', article.content)
        image_markers.extend(re.findall(r'【配图建议[：:]\s*([^】]+)】', article.content))
        image_markers.extend(re.findall(r'\[图片[：:]\s*([^\]]+)\]', article.content))
        
        if image_markers:
            logger.info(f"从文章中提取到 {len(image_markers)} 个图片标注")
            for marker in image_markers:
                clean_marker = marker.strip()
                if clean_marker and len(clean_marker) >= 3:
                    queries.append(clean_marker)
            
            if queries:
                logger.info(f"使用文章标注作为搜索关键词: {queries}")
                return queries[:5]
        
        try:
            content_paragraphs = [p.strip() for p in article.content.split('\n\n') if p.strip() and len(p.strip()) > 50]
            
            prompt = f"""请根据以下文章内容，为每个主要段落生成合适的图片搜索关键词。

文章标题：{article.title}
文章摘要：{article.summary[:300]}
文章关键词：{', '.join(article.keywords)}

文章主要段落（前5段）：
{chr(10).join([f'{i+1}. {p[:150]}...' for i, p in enumerate(content_paragraphs[:5])])}

要求：
1. 为每个段落生成1个图片搜索关键词
2. 关键词要具体、明确，能找到与该段落内容相关的图片
3. 关键词组合长度控制在5-15字
4. 避免过于宽泛的关键词（如"科技"、"新闻"等）
5. 关键词应包含：场景、人物、物品、概念等具体元素
6. 返回JSON格式：{{"queries": ["关键词1", "关键词2", ...]}}

请生成搜索关键词："""

            result = self.llm_client.analyze_json(prompt)
            queries = result.get("queries", [])
            
            if not queries:
                queries = self._generate_fallback_queries(article)
            
            queries = [q for q in queries if len(q) >= 3 and len(q) <= 20]
            
            if not queries:
                queries = self._generate_fallback_queries(article)
            
            logger.info(f"生成的搜索关键词: {queries}")
            
        except Exception as e:
            logger.error(f"搜索关键词生成失败: {e}")
            queries = self._generate_fallback_queries(article)
        
        return queries[:5]
    
    def _generate_fallback_queries(self, article: Article) -> List[str]:
        """
        生成备用搜索关键词
        """
        queries = []
        
        if article.keywords:
            for keyword in article.keywords[:2]:
                queries.append(f"{keyword} 科技")
                queries.append(f"{keyword} 应用")
        
        queries.append(article.title[:12])
        
        if not queries:
            queries = ["人工智能 应用", "科技创业", "商业分析"]
        
        return queries[:5]
    
    def _generate_captions_per_image(self, article: Article, images: List[ImageInfo]) -> List[ImageInfo]:
        """
        使用文章中的图片标注作为图注，不再调用AI生成
        """
        if not images:
            return images
        
        image_markers = re.findall(r'【图片[：:]\s*([^】]+)】', article.content)
        image_markers.extend(re.findall(r'【配图建议[：:]\s*([^】]+)】', article.content))
        image_markers.extend(re.findall(r'\[图片[：:]\s*([^\]]+)\]', article.content))
        
        for i, img in enumerate(images):
            if i < len(image_markers):
                img.caption = image_markers[i].strip()
                logger.info(f"图片{i+1}使用文章标注作为图注: {img.caption}")
            elif img.caption:
                logger.info(f"图片{i+1}使用搜索关键词作为图注: {img.caption}")
            else:
                img.caption = f"{article.title}配图{i+1}"
                logger.info(f"图片{i+1}使用默认图注: {img.caption}")
        
        return images
    
    def _search_images_bing(self, keyword: str, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            search_url = f"https://www.bing.com/images/search?q={quote_plus(keyword)}&first=1&count={max_images * 2}&qft=+filterui:imagesize-large"
            
            response = requests.get(search_url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            pattern = r'"murl":"([^"]+)"'
            matches = re.findall(pattern, response.text)
            
            for url in matches[:max_images]:
                url = url.replace("\\u002f", "/").replace("\\u003a", ":").replace("\\u003f", "?").replace("\\u003d", "=").replace("\\u0026", "&")
                if url.startswith("http"):
                    images.append(ImageInfo(
                        url=url,
                        caption=keyword,
                        source="Bing"
                    ))
                
        except Exception as e:
            logger.error(f"Bing图片搜索失败: {e}")
            
        return images
    
    def _search_images_pexels(self, keyword: str, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            access_key = os.getenv("PEXELS_API_KEY")
            if not access_key:
                return images
                
            url = f"https://api.pexels.com/v1/search"
            params = {
                "query": keyword,
                "per_page": max_images,
                "orientation": "landscape"
            }
            headers = {"Authorization": access_key}
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            for item in data.get("photos", []):
                images.append(ImageInfo(
                    url=item["src"]["large"],
                    caption=item.get("alt") or keyword,
                    source="Pexels",
                    width=item.get("width", 0),
                    height=item.get("height", 0)
                ))
                
        except Exception as e:
            logger.error(f"Pexels图片搜索失败: {e}")
            
        return images
    
    def _extract_images_from_articles(self, materials, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            for article in materials.articles[:5]:
                if len(images) >= max_images:
                    break
                
                content = article.get('content', '')
                url = article.get('url', '')
                
                img_pattern = r'<img[^>]+src=["\']([^"\']+)["\']'
                img_matches = re.findall(img_pattern, content)
                
                for img_url in img_matches[:2]:
                    if len(images) >= max_images:
                        break
                    
                    if img_url.startswith('//'):
                        img_url = 'https:' + img_url
                    elif not img_url.startswith('http'):
                        if url:
                            from urllib.parse import urljoin
                            img_url = urljoin(url, img_url)
                    
                    if img_url.startswith('http') and img_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                        images.append(ImageInfo(
                            url=img_url,
                            caption=article.get('title', ''),
                            source="NewsArticle"
                        ))
                
        except Exception as e:
            logger.error(f"从文章提取图片失败: {e}")
            
        return images
    
    def _search_images_unsplash_public(self, keyword: str, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            search_url = f"https://source.unsplash.com/random?{quote_plus(keyword)}&orientation=landscape"
            
            for i in range(max_images):
                try:
                    response = requests.get(search_url, headers=self.headers, timeout=10, allow_redirects=True)
                    if response.status_code == 200 and response.url:
                        images.append(ImageInfo(
                            url=response.url,
                            caption=keyword,
                            source="Unsplash"
                        ))
                except:
                    pass
                
        except Exception as e:
            logger.error(f"Unsplash公开图片搜索失败: {e}")
            
        return images
    
    def _search_images_pixabay(self, keyword: str, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            url = "https://pixabay.com/api/"
            params = {
                "key": "42279673-6e6f0f9e9b3b9e9e9b9e9b9e9b9e9b9e9b9e",
                "q": keyword,
                "per_page": max_images,
                "image_type": "photo",
                "orientation": "horizontal"
            }
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            for item in data.get("hits", []):
                images.append(ImageInfo(
                    url=item["webformatURL"],
                    caption=item.get("tags") or keyword,
                    source="Pixabay",
                    width=item.get("imageWidth", 0),
                    height=item.get("imageHeight", 0)
                ))
                
        except Exception as e:
            logger.error(f"Pixabay图片搜索失败: {e}")
            
        return images
    
    def _search_images_google(self, keyword: str, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            search_url = f"https://www.google.com/search?q={quote_plus(keyword)}&tbm=isch&tbs=isz:l"
            
            response = requests.get(search_url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            pattern = r'\["(https://[^"]+\.(?:jpg|jpeg|png|webp)[^"]*)",'
            matches = re.findall(pattern, response.text)
            
            for url in matches[:max_images]:
                url = url.replace("\\u003d", "=").replace("\\u0026", "&")
                if url.startswith("http"):
                    images.append(ImageInfo(
                        url=url,
                        caption=keyword,
                        source="Google"
                    ))
                
        except Exception as e:
            logger.error(f"Google图片搜索失败: {e}")
            
        return images
    
    def _search_images_unsplash(self, keyword: str, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            access_key = os.getenv("UNSPLASH_ACCESS_KEY")
            if not access_key:
                logger.warning("未配置UNSPLASH_ACCESS_KEY，跳过Unsplash搜索")
                return images
                
            url = f"https://api.unsplash.com/search/photos"
            params = {
                "query": keyword,
                "per_page": max_images,
                "orientation": "landscape"
            }
            headers = {"Authorization": f"Client-ID {access_key}"}
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            for item in data.get("results", []):
                images.append(ImageInfo(
                    url=item["urls"]["regular"],
                    caption=item.get("description") or keyword,
                    source="Unsplash",
                    width=item.get("width", 0),
                    height=item.get("height", 0)
                ))
                
        except Exception as e:
            logger.error(f"Unsplash图片搜索失败: {e}")
            
        return images
    
    def _download_image(self, url: str, filename_prefix: str) -> Optional[str]:
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            content_type = response.headers.get("content-type", "")
            ext = ".jpg"
            if "png" in content_type:
                ext = ".png"
            elif "webp" in content_type:
                ext = ".webp"
            
            filename = f"{filename_prefix}{ext}"
            filepath = os.path.join(self.image_dir, filename)
            
            with open(filepath, "wb") as f:
                f.write(response.content)
                
            logger.info(f"图片下载成功: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"图片下载失败: {e}")
            return None
    
    def _select_or_create_cover(self, images: List[ImageInfo], article: Article) -> Optional[ImageInfo]:
        if not images:
            return None
        
        cover = images[0]
        cover.caption = article.title
        
        return cover
    
    def _select_local_images(self, article: Article, max_images: int = 5) -> List[ImageInfo]:
        images = []
        
        try:
            all_files = os.listdir(self.image_dir)
            image_files = [f for f in all_files if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
            
            keywords_lower = [k.lower() for k in article.keywords]
            title_lower = article.title.lower()
            
            matched_files = []
            for filename in image_files:
                filename_lower = filename.lower()
                score = 0
                
                for keyword in keywords_lower:
                    if keyword in filename_lower:
                        score += 3
                
                if "ai" in filename_lower:
                    score += 2
                if "agent" in filename_lower:
                    score += 2
                if "tech" in filename_lower or "科技" in filename_lower:
                    score += 1
                if "data" in filename_lower or "数据" in filename_lower:
                    score += 1
                if "chip" in filename_lower or "芯片" in filename_lower:
                    score += 1
                if "robot" in filename_lower or "机器人" in filename_lower:
                    score += 1
                if "deepseek" in filename_lower:
                    score += 5
                
                if "cover" in filename_lower:
                    score += 1
                
                if score > 0:
                    matched_files.append((score, filename))
            
            matched_files.sort(key=lambda x: x[0], reverse=True)
            
            for score, filename in matched_files[:max_images]:
                filepath = os.path.join(self.image_dir, filename)
                images.append(ImageInfo(
                    url="",
                    local_path=filepath,
                    caption=article.title,
                    source="Local",
                    width=0,
                    height=0
                ))
                logger.info(f"选择本地图片: {filename} (评分: {score})")
            
        except Exception as e:
            logger.error(f"选择本地图片失败: {e}")
        
        return images
    
    def get_image_urls_for_article(self, images: List[ImageInfo]) -> List[str]:
        return [img.local_path for img in images if img.local_path]
