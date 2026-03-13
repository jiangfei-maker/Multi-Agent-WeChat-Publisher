
import requests
import json
import re
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class NewsScraper:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def get_baidu_hot(self) -> List[Dict]:
        """获取百度热搜"""
        try:
            url = "https://top.baidu.com/board?tab=realtime"
            res = requests.get(url, headers=self.headers)
            res.encoding = 'utf-8'
            
            # 提取 JSON 数据
            match = re.search(r'<!--s-data:(.*?)-->', res.text, re.S)
            if not match:
                logger.error("未找到百度热搜数据")
                return []
            
            data = json.loads(match.group(1))
            items = []
            
            for card in data['data']['cards'][0]['content']:
                if not card.get('isTop'): # 过滤置顶
                    items.append({
                        "title": card['word'],
                        "url": card['rawUrl'],
                        "desc": card.get('desc', ''),
                        "hot_score": card.get('hotScore', ''),
                        "source": "百度"
                    })
                    if len(items) >= 10: break
            
            return items
        except Exception as e:
            logger.error(f"获取百度热搜失败: {e}")
            return []

    def get_zhihu_hot(self) -> List[Dict]:
        """获取知乎热榜"""
        try:
            url = "https://www.zhihu.com/api/v3/feed/topstory/hot-list-web?limit=20&desktop=true"
            res = requests.get(url, headers=self.headers)
            data = res.json()
            
            items = []
            for item in data['data']:
                target = item['target']
                items.append({
                    "title": target['title_area']['text'],
                    "url": target['link']['url'],
                    "desc": target['excerpt_area']['text'] if 'excerpt_area' in target else '',
                    "hot_score": target['metrics_area']['text'] if 'metrics_area' in target else '',
                    "source": "知乎"
                })
                if len(items) >= 10: break
                
            return items
        except Exception as e:
            logger.error(f"获取知乎热榜失败: {e}")
            return []

    def get_weibo_hot(self) -> List[Dict]:
        """获取微博热搜"""
        try:
            url = "https://weibo.com/ajax/side/hotSearch"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Referer": "https://weibo.com",
                "X-Requested-With": "XMLHttpRequest"
            }
            res = requests.get(url, headers=headers, timeout=10)
            
            if res.status_code != 200:
                logger.warning(f"微博API返回状态码: {res.status_code}")
                return self._get_weibo_hot_backup()
            
            data = res.json()
            
            items = []
            if data.get('ok') == 1 and 'data' in data:
                for item in data['data']['realtime'][:15]:
                    if item.get('is_ad', 0) == 1:
                        continue
                    items.append({
                        "title": item.get('word', ''),
                        "url": f"https://s.weibo.com/weibo?q=%23{item.get('word', '')}%23",
                        "desc": item.get('note', ''),
                        "hot_score": item.get('num', 0),
                        "source": "微博"
                    })
                    if len(items) >= 10: break
            
            if not items:
                return self._get_weibo_hot_backup()
                
            return items
        except Exception as e:
            logger.error(f"获取微博热搜失败: {e}")
            return self._get_weibo_hot_backup()
    
    def _get_weibo_hot_backup(self) -> List[Dict]:
        """微博热搜备用方案"""
        try:
            url = "https://s.weibo.com/top/summary"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Host": "s.weibo.com"
            }
            res = requests.get(url, headers=headers, timeout=10)
            res.encoding = 'utf-8'
            
            items = []
            import re
            pattern = r'<a href=".*?q=%23(.*?)%23.*?".*?>(.*?)</a>'
            matches = re.findall(pattern, res.text)
            
            for i, (encoded_title, title) in enumerate(matches[:15]):
                if '荐' in title or '广告' in title:
                    continue
                items.append({
                    "title": title.strip(),
                    "url": f"https://s.weibo.com/weibo?q=%23{encoded_title}%23",
                    "desc": "",
                    "hot_score": "",
                    "source": "微博"
                })
                if len(items) >= 10: break
            
            return items
        except Exception as e:
            logger.error(f"微博备用方案失败: {e}")
            return []
    
    def get_toutiao_hot(self) -> List[Dict]:
        """获取今日头条热榜"""
        try:
            url = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao"
            res = requests.get(url, headers=self.headers, timeout=10)
            data = res.json()
            
            items = []
            for item in data.get('data', [])[:10]:
                items.append({
                    "title": item.get('Title', ''),
                    "url": item.get('Url', ''),
                    "desc": item.get('Abstract', ''),
                    "hot_score": item.get('HotValue', 0),
                    "source": "今日头条"
                })
                
            if not items:
                return self._get_toutiao_hot_backup()
                
            return items
        except Exception as e:
            logger.error(f"获取今日头条热榜失败: {e}")
            return self._get_toutiao_hot_backup()
    
    def _get_toutiao_hot_backup(self) -> List[Dict]:
        """今日头条备用方案 - 使用聚合数据"""
        try:
            url = "https://is-lq.snssdk.com/api/suggest_words/?business_id=10016"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            res = requests.get(url, headers=headers, timeout=10)
            data = res.json()
            
            items = []
            data_content = data.get('data', [])
            if isinstance(data_content, list):
                for category in data_content:
                    words = category.get('words', [])
                    for item in words[:10]:
                        title = item.get('word', '')
                        if not title:
                            continue
                        params = item.get('params', {})
                        items.append({
                            "title": title,
                            "url": f"https://www.toutiao.com/search?keyword={title}",
                            "desc": "",
                            "hot_score": params.get('fake_click_cnt', 0),
                            "source": "今日头条"
                        })
                        if len(items) >= 10:
                            break
                    if len(items) >= 10:
                        break
            
            return items
        except Exception as e:
            logger.error(f"今日头条备用方案失败: {e}")
            return []
    
    def get_douyin_hot(self) -> List[Dict]:
        """获取抖音热榜"""
        try:
            url = "https://www.douyin.com/passport/web/api/hotsearch/billboard/?aid=6383&cookie_enabled=true"
            res = requests.get(url, headers=self.headers, timeout=10)
            data = res.json()
            
            items = []
            for item in data.get('data', {}).get('word_list', [])[:10]:
                items.append({
                    "title": item.get('word', ''),
                    "url": f"https://www.douyin.com/search/{item.get('word', '')}",
                    "desc": item.get('sentence', ''),
                    "hot_score": item.get('hot_value', 0),
                    "source": "抖音"
                })
            
            if not items:
                return self._get_douyin_hot_backup()
                
            return items
        except Exception as e:
            logger.error(f"获取抖音热榜失败: {e}")
            return self._get_douyin_hot_backup()
    
    def _get_douyin_hot_backup(self) -> List[Dict]:
        """抖音热榜备用方案"""
        try:
            url = "https://api3-normal-c-lf.amemv.com/aweme/v1/hot/search/list/"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            res = requests.get(url, headers=headers, timeout=10)
            data = res.json()
            
            items = []
            word_list = data.get('data', {}).get('word_list', [])
            for item in word_list[:10]:
                items.append({
                    "title": item.get('word', ''),
                    "url": f"https://www.douyin.com/search/{item.get('word', '')}",
                    "desc": item.get('sentence', ''),
                    "hot_score": item.get('hot_value', 0),
                    "source": "抖音"
                })
            
            return items
        except Exception as e:
            logger.error(f"抖音备用方案失败: {e}")
            return []

    def get_all_hot(self) -> Dict[str, List[Dict]]:
        """获取所有平台热搜"""
        result = {
            "baidu": self.get_baidu_hot(),
            "zhihu": self.get_zhihu_hot(),
            "weibo": self.get_weibo_hot(),
            "toutiao": self.get_toutiao_hot(),
            "douyin": self.get_douyin_hot()
        }
        
        total = sum(len(v) for v in result.values())
        logger.info(f"热搜获取完成: 百度{len(result['baidu'])}条, 知乎{len(result['zhihu'])}条, 微博{len(result['weibo'])}条, 今日头条{len(result['toutiao'])}条, 抖音{len(result['douyin'])}条, 共{total}条")
        
        return result
