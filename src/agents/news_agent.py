import logging
import json
import re
from typing import List, Dict, Optional
from dataclasses import dataclass, field

from .base_agent import BaseAgent, AgentResult
from ..ai.llm_client import LLMClient
from ..ai.prompts import PromptTemplates
from ..core.news_scraper import NewsScraper
from ..utils.web_searcher import WebSearcher
from ..config.settings import settings

logger = logging.getLogger(__name__)

@dataclass
class Topic:
    title: str
    score: float
    reason: str
    angle: str
    source: str = ""
    url: str = ""
    materials: Dict = field(default_factory=dict)

@dataclass 
class ResearchResult:
    background: str
    key_points: List[str]
    timeline: List[Dict]
    stakeholders: List[str]
    data: List[Dict]
    quotes: List[str]
    related_topics: List[str]
    raw_materials: str = ""
    articles: List[Dict] = field(default_factory=list)

class NewsAgent(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__("NewsAgent", llm_client)
        self.scraper = NewsScraper()
        self.web_searcher = WebSearcher(proxy=settings.WECHAT_PROXY)
        self.tech_keywords = [
            "AI", "人工智能", "GPT", "大模型", "机器学习", "深度学习",
            "芯片", "半导体", "处理器", "GPU", "CPU",
            "互联网", "电商", "社交", "短视频", "直播",
            "手机", "智能硬件", "可穿戴", "VR", "AR", "XR",
            "自动驾驶", "新能源", "电动车", "智能汽车",
            "云计算", "大数据", "区块链", "Web3",
            "机器人", "无人机", "智能硬件",
            "5G", "6G", "通信", "卫星",
            "量子计算", "生物科技", "脑机接口"
        ]
        
    def execute(self, platform: str = "all", keyword_filter: bool = True) -> AgentResult:
        return self.collect_and_analyze(platform, keyword_filter)
    
    def collect_and_analyze(self, platform: str = "all", keyword_filter: bool = True) -> AgentResult:
        try:
            logger.info("开始收集热点新闻...")
            
            if platform == "all":
                news_data = self.scraper.get_all_hot()
            elif platform == "baidu":
                news_data = {"baidu": self.scraper.get_baidu_hot()}
            elif platform == "zhihu":
                news_data = {"zhihu": self.scraper.get_zhihu_hot()}
            elif platform == "weibo":
                news_data = {"weibo": self.scraper.get_weibo_hot()}
            else:
                news_data = self.scraper.get_all_hot()
            
            all_news = []
            for source, items in news_data.items():
                for item in items:
                    item['source_platform'] = source
                    all_news.append(item)
            
            if keyword_filter:
                all_news = self._filter_tech_news(all_news)
            
            if not all_news:
                return AgentResult(
                    success=False,
                    data=None,
                    message="未找到符合条件的科技热点"
                )
            
            topics = self._analyze_with_ai(all_news)
            
            return AgentResult(
                success=True,
                data={
                    "raw_news": all_news,
                    "topics": topics,
                    "total_count": len(all_news)
                },
                message=f"成功收集并分析 {len(all_news)} 条热点，生成 {len(topics)} 个选题"
            )
            
        except Exception as e:
            logger.error(f"热点收集分析失败: {e}")
            return AgentResult(
                success=False,
                data=None,
                message="热点收集分析失败",
                error=str(e)
            )
    
    def _filter_tech_news(self, news_list: List[Dict]) -> List[Dict]:
        filtered = []
        for news in news_list:
            title = news.get('title', '')
            desc = news.get('desc', '')
            content = f"{title} {desc}"
            
            for keyword in self.tech_keywords:
                if keyword.lower() in content.lower():
                    filtered.append(news)
                    break
                    
        return filtered
    
    def _analyze_with_ai(self, news_list: List[Dict]) -> List[Topic]:
        news_text = self._format_news_for_analysis(news_list[:15])
        
        prompt = PromptTemplates.get_news_analysis_prompt(news_text)
        
        try:
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=PromptTemplates.NEWS_ANALYSIS_SYSTEM
            )
            
            topics = []
            if "topics" in result:
                for i, item in enumerate(result["topics"]):
                    source_news = news_list[i] if i < len(news_list) else {}
                    topics.append(Topic(
                        title=item.get("title", ""),
                        score=item.get("score", 0),
                        reason=item.get("reason", ""),
                        angle=item.get("angle", ""),
                        source=source_news.get("source_platform", ""),
                        url=source_news.get("url", "")
                    ))
            
            topics.sort(key=lambda x: x.score, reverse=True)
            return topics
            
        except Exception as e:
            logger.error(f"AI分析失败: {e}")
            return self._fallback_analysis(news_list)
    
    def _fallback_analysis(self, news_list: List[Dict]) -> List[Topic]:
        topics = []
        for i, news in enumerate(news_list[:5]):
            topics.append(Topic(
                title=news.get("title", ""),
                score=5.0,
                reason="基于热度排序",
                angle="客观报道",
                source=news.get("source_platform", ""),
                url=news.get("url", "")
            ))
        return topics
    
    def _format_news_for_analysis(self, news_list: List[Dict]) -> str:
        lines = []
        for i, news in enumerate(news_list, 1):
            lines.append(f"{i}. 【{news.get('source_platform', '未知')}】{news.get('title', '')}")
            if news.get('desc'):
                lines.append(f"   描述: {news['desc'][:100]}")
            if news.get('hot_score'):
                lines.append(f"   热度: {news['hot_score']}")
            lines.append("")
        return "\n".join(lines)
    
    def research_topic(self, topic: Topic, background: str = "") -> ResearchResult:
        logger.info(f"开始深度研究选题: {topic.title}")
        
        search_keywords = [topic.title]
        
        if topic.angle:
            angle_keywords = [a.strip() for a in topic.angle.replace("、", ",").split(",")]
            generic_words = ["深度分析", "分析", "解读", "评论", "观点", "观察", "研究", "探讨", "剖析", "洞察"]
            for kw in angle_keywords:
                if kw and kw not in generic_words and len(kw) >= 2:
                    search_keywords.append(kw)
        
        logger.info(f"搜索关键词: {search_keywords}")
        search_result = self.web_searcher.collect_materials(
            topic=topic.title,
            keywords=search_keywords[1:4] if len(search_keywords) > 1 else None
        )
        
        raw_materials = search_result.get("raw_content", "")
        articles = search_result.get("articles", [])
        logger.info(f"搜索到 {len(articles)} 篇相关文章")
        
        if raw_materials:
            prompt = PromptTemplates.TOPIC_RESEARCH_PROMPT_WITH_MATERIALS.format(
                topic=topic.title,
                background=background,
                materials=raw_materials[:6000]
            )
        else:
            prompt = PromptTemplates.get_topic_research_prompt(topic.title, background)
        
        try:
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=PromptTemplates.TOPIC_RESEARCH_SYSTEM
            )
            
            return ResearchResult(
                background=result.get("background", ""),
                key_points=result.get("key_points", []),
                timeline=result.get("timeline", []),
                stakeholders=result.get("stakeholders", []),
                data=result.get("data", []),
                quotes=result.get("quotes", []),
                related_topics=result.get("related_topics", []),
                raw_materials=raw_materials,
                articles=articles
            )
            
        except Exception as e:
            logger.error(f"深度研究失败: {e}")
            return ResearchResult(
                background=background,
                key_points=[],
                timeline=[],
                stakeholders=[],
                data=[],
                quotes=[],
                related_topics=[],
                raw_materials=raw_materials,
                articles=articles
            )
    
    def get_best_topic(self, topics: List[Topic]) -> Optional[Topic]:
        if not topics:
            return None
        return max(topics, key=lambda x: x.score)
