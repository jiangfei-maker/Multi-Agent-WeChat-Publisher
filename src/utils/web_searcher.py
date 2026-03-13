import re
import time
import logging
import requests
from typing import List, Dict, Optional
from urllib.parse import quote_plus, urljoin
from bs4 import BeautifulSoup
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    source: str
    content: str = ""

class WebSearcher:
    def __init__(self, proxy: str = None):
        self.session = requests.Session()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        self.session.headers.update(self.headers)
        
        if proxy:
            self.session.proxies = {
                "http": proxy,
                "https": proxy
            }
        
        self.timeout = 15
        self.delay = 1
        
    def search_baidu(self, keyword: str, max_results: int = 10) -> List[SearchResult]:
        results = []
        
        try:
            url = f"https://www.baidu.com/s?wd={quote_plus(keyword)}&rn={max_results}"
            response = self.session.get(url, timeout=self.timeout)
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            for item in soup.select('.result'):
                try:
                    title_elem = item.select_one('h3 a')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link = title_elem.get('href', '')
                    
                    snippet_elem = item.select_one('.c-abstract, .c-span9, .c-color-text')
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                    
                    source_elem = item.select_one('.c-showurl, .c-color-gray')
                    source = source_elem.get_text(strip=True) if source_elem else "百度"
                    
                    if title and link:
                        results.append(SearchResult(
                            title=title,
                            url=link,
                            snippet=snippet,
                            source=source
                        ))
                        
                except Exception as e:
                    logger.debug(f"解析搜索结果失败: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"百度搜索失败: {e}")
            
        return results[:max_results]
    
    def search_bing(self, keyword: str, max_results: int = 10) -> List[SearchResult]:
        results = []
        
        try:
            url = f"https://www.bing.com/search?q={quote_plus(keyword)}&count={max_results}"
            response = self.session.get(url, timeout=self.timeout)
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            for item in soup.select('.b_algo'):
                try:
                    title_elem = item.select_one('h2 a')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link = title_elem.get('href', '')
                    
                    snippet_elem = item.select_one('.b_caption p')
                    snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
                    
                    source = "Bing"
                    cite_elem = item.select_one('cite')
                    if cite_elem:
                        source = cite_elem.get_text(strip=True)
                    
                    if title and link:
                        results.append(SearchResult(
                            title=title,
                            url=link,
                            snippet=snippet,
                            source=source
                        ))
                        
                except Exception as e:
                    logger.debug(f"解析搜索结果失败: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Bing搜索失败: {e}")
            
        return results[:max_results]
    
    def fetch_article_content(self, url: str) -> str:
        try:
            time.sleep(self.delay)
            
            response = self.session.get(url, timeout=self.timeout)
            response.encoding = response.apparent_encoding or 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            for selector in [
                'article',
                '.article-content',
                '.post-content',
                '.entry-content',
                '.content',
                '#content',
                '.main-content',
                '.article-body',
                '.news-content',
                '.text-content',
                'main'
            ]:
                content_elem = soup.select_one(selector)
                if content_elem:
                    for tag in content_elem.select('script, style, nav, header, footer, aside, .ad, .advertisement, .comments'):
                        tag.decompose()
                    
                    text = content_elem.get_text(separator='\n', strip=True)
                    text = re.sub(r'\n{3,}', '\n\n', text)
                    text = re.sub(r' {2,}', ' ', text)
                    
                    if len(text) > 200:
                        return text
            
            paragraphs = soup.find_all('p')
            if paragraphs:
                text = '\n'.join(p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 20)
                if len(text) > 200:
                    return text
            
            return ""
            
        except Exception as e:
            logger.error(f"获取文章内容失败 [{url}]: {e}")
            return ""
    
    def search_and_fetch(self, keyword: str, max_results: int = 5, 
                         fetch_content: bool = True) -> List[SearchResult]:
        results = self.search_baidu(keyword, max_results)
        
        if not results:
            results = self.search_bing(keyword, max_results)
        
        if fetch_content:
            for i, result in enumerate(results):
                logger.info(f"正在获取文章内容 ({i+1}/{len(results)}): {result.title[:30]}...")
                content = self.fetch_article_content(result.url)
                result.content = content
                
        return results
    
    def search_news_detail(self, keyword: str, max_results: int = 5) -> Dict:
        results = self.search_and_fetch(keyword, max_results, fetch_content=True)
        
        articles = []
        for r in results:
            if r.content:
                articles.append({
                    "title": r.title,
                    "url": r.url,
                    "source": r.source,
                    "snippet": r.snippet,
                    "content": r.content[:2000]
                })
        
        return {
            "keyword": keyword,
            "total": len(articles),
            "articles": articles
        }
    
    def collect_materials(self, topic: str, keywords: List[str] = None) -> Dict:
        logger.info(f"开始搜集资料: {topic}")
        
        all_articles = []
        
        search_keywords = [topic]
        if keywords:
            search_keywords.extend(keywords[:3])
        
        for keyword in search_keywords[:3]:
            logger.info(f"搜索关键词: {keyword}")
            result = self.search_news_detail(keyword, max_results=3)
            all_articles.extend(result.get("articles", []))
            time.sleep(self.delay)
        
        seen_urls = set()
        unique_articles = []
        for article in all_articles:
            if article["url"] not in seen_urls:
                seen_urls.add(article["url"])
                unique_articles.append(article)
        
        return {
            "topic": topic,
            "total_articles": len(unique_articles),
            "articles": unique_articles[:10],
            "raw_content": self._merge_articles(unique_articles[:5])
        }
    
    def _merge_articles(self, articles: List[Dict]) -> str:
        parts = []
        for i, article in enumerate(articles, 1):
            parts.append(f"【资料{i}】{article['title']}")
            parts.append(f"来源: {article['source']}")
            parts.append(article['content'][:1500])
            parts.append("")
        
        return "\n".join(parts)
