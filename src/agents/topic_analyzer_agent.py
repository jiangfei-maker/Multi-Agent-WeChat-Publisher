import logging
import json
import re
from typing import List, Dict, Optional
from dataclasses import dataclass, field

from .base_agent import BaseAgent, AgentResult
from ..ai.llm_client import LLMClient

logger = logging.getLogger(__name__)

@dataclass
class TopicScore:
    title: str
    score: float
    reason: str
    angle: str
    target_audience: str
    potential_views: str
    difficulty: str
    source: str = ""
    url: str = ""

TOPIC_ANALYSIS_SYSTEM = """你是一位资深的科技媒体选题分析师，拥有10年以上的新媒体运营经验。
你的核心职责是评估选题价值，为公众号筛选最具传播潜力的科技话题。

## 专业能力
1. 热点敏感度：快速识别具有传播潜力的科技话题
2. 受众分析：精准判断目标读者群体和阅读需求
3. 竞品分析：了解同类话题的市场表现
4. 风险评估：预判话题可能存在的争议或风险

## 评估维度
1. **时效性**（权重20%）：新闻的新鲜程度，是否为独家或首发
2. **影响力**（权重25%）：对社会/行业的影响范围和深度
3. **可读性**（权重20%）：是否适合公众号读者，能否通俗化表达
4. **独特性**（权重15%）：是否有独特视角，能否形成差异化内容
5. **传播性**（权重20%）：是否具备病毒传播的潜质

## 输出要求
- 评分客观公正，避免主观偏好
- 推荐理由具体明确，有数据支撑
- 写作角度要有新意，避免同质化
- 目标受众描述要精准"""

TOPIC_ANALYSIS_PROMPT = """请对以下科技热点新闻进行专业的选题价值分析：

{news_list}

## 分析要求
1. 对每条新闻进行多维度评分（1-10分）
2. 计算综合得分并排序
3. 为每个选题提供具体的写作角度建议
4. 预估目标受众和潜在阅读量

## 输出格式（JSON）
{{
    "topics": [
        {{
            "title": "新闻标题",
            "score": 8.5,
            "dimensions": {{
                "timeliness": 9,
                "impact": 8,
                "readability": 9,
                "uniqueness": 7,
                "virality": 9
            }},
            "reason": "推荐理由（50字以内）",
            "angle": "建议写作角度（必须包含2-3个具体关键词，用顿号分隔，如：人工智能、医疗诊断、技术突破。不要使用深度分析等泛泛词汇）",
            "target_audience": "目标读者群体",
            "potential_views": "预估阅读量级别（高/中/高）",
            "difficulty": "写作难度（简单/中等/困难）",
            "key_points": ["要点1", "要点2", "要点3"]
        }}
    ],
    "recommendation": 0,
    "analysis_summary": "整体分析摘要"
}}

请开始分析："""

TOPIC_COMPARISON_SYSTEM = """你是一位专业的选题决策顾问，擅长在多个备选选题中做出最优选择。
你需要综合考虑以下因素：
1. 当前热点趋势
2. 公众号定位和调性
3. 历史文章表现
4. 竞争对手动态
5. 时效性要求"""

TOPIC_COMPARISON_PROMPT = """请从以下备选选题中选择最佳选题：

{topics}

公众号定位：科技资讯类，目标读者为科技爱好者和行业从业者
历史表现：深度分析类文章阅读量较高，快讯类文章传播较广

请输出JSON格式的决策结果：
{{
    "selected_index": 0,
    "decision_reason": "选择理由",
    "alternative_plan": "备选方案（如首选选题无法完成）",
    "risk_assessment": "风险评估",
    "timing_suggestion": "最佳发布时间建议"
}}"""

class TopicAnalyzerAgent(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__("TopicAnalyzerAgent", llm_client)
        
    def execute(self, news_list: List[Dict]) -> AgentResult:
        return self.analyze_topics(news_list)
    
    def analyze_topics(self, news_list: List[Dict]) -> AgentResult:
        try:
            logger.info(f"开始分析 {len(news_list)} 条新闻的选题价值...")
            
            news_text = self._format_news_for_analysis(news_list[:15])
            
            prompt = TOPIC_ANALYSIS_PROMPT.format(news_list=news_text)
            
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=TOPIC_ANALYSIS_SYSTEM
            )
            
            if result.get("parse_error"):
                logger.warning("JSON解析失败，尝试从原始响应中提取选题")
                return self._fallback_topic_extraction(result.get("raw_response", ""), news_list)
            
            topics = []
            if "topics" in result:
                for i, item in enumerate(result["topics"]):
                    source_news = news_list[i] if i < len(news_list) else {}
                    topics.append(TopicScore(
                        title=item.get("title", ""),
                        score=item.get("score", 0),
                        reason=item.get("reason", ""),
                        angle=item.get("angle", ""),
                        target_audience=item.get("target_audience", ""),
                        potential_views=item.get("potential_views", ""),
                        difficulty=item.get("difficulty", ""),
                        source=source_news.get("source_platform", ""),
                        url=source_news.get("url", "")
                    ))
            
            if not topics:
                logger.warning("未从AI响应中提取到选题，使用备选方案")
                return self._create_default_topics(news_list)
            
            topics.sort(key=lambda x: x.score, reverse=True)
            
            return AgentResult(
                success=True,
                data={
                    "topics": topics,
                    "recommendation": result.get("recommendation", 0),
                    "analysis_summary": result.get("analysis_summary", "")
                },
                message=f"完成 {len(topics)} 个选题的价值分析"
            )
            
        except Exception as e:
            logger.error(f"选题分析失败: {e}")
            return self._create_default_topics(news_list)
    
    def _fallback_topic_extraction(self, raw_response: str, news_list: List[Dict]) -> AgentResult:
        """当JSON解析失败时，尝试从原始响应中提取选题信息"""
        import re
        
        topics = []
        title_pattern = r'"title"\s*:\s*"([^"]+)"'
        score_pattern = r'"score"\s*:\s*([\d.]+)'
        
        titles = re.findall(title_pattern, raw_response)
        scores = re.findall(score_pattern, raw_response)
        
        for i, title in enumerate(titles[:len(news_list)]):
            score = float(scores[i]) if i < len(scores) else 7.0
            source_news = news_list[i] if i < len(news_list) else {}
            
            title_keywords = re.findall(r'[\u4e00-\u9fa5]{2,4}', title)
            angle_keywords = "、".join(title_keywords[:3]) if title_keywords else "行业动态"
            
            topics.append(TopicScore(
                title=title,
                score=score,
                reason="自动提取",
                angle=angle_keywords,
                target_audience="科技爱好者",
                potential_views="中",
                difficulty="中等",
                source=source_news.get("source_platform", ""),
                url=source_news.get("url", "")
            ))
        
        if not topics:
            return self._create_default_topics(news_list)
        
        topics.sort(key=lambda x: x.score, reverse=True)
        
        return AgentResult(
            success=True,
            data={"topics": topics, "recommendation": 0, "analysis_summary": "从原始响应提取"},
            message=f"完成 {len(topics)} 个选题的价值分析（备选方案）"
        )
    
    def _create_default_topics(self, news_list: List[Dict]) -> AgentResult:
        """创建默认选题列表"""
        topics = []
        for i, news in enumerate(news_list[:5]):
            title = news.get("title", f"选题{i+1}")
            
            title_keywords = re.findall(r'[\u4e00-\u9fa5]{2,4}', title)
            angle_keywords = "、".join(title_keywords[:3]) if title_keywords else "行业动态"
            
            topics.append(TopicScore(
                title=title,
                score=7.0,
                reason="热门话题",
                angle=angle_keywords,
                target_audience="科技爱好者",
                potential_views="中",
                difficulty="中等",
                source=news.get("source_platform", ""),
                url=news.get("url", "")
            ))
        
        return AgentResult(
            success=True,
            data={"topics": topics, "recommendation": 0, "analysis_summary": "使用默认评分"},
            message=f"创建 {len(topics)} 个默认选题"
        )
    
    def compare_topics(self, topics: List[TopicScore]) -> AgentResult:
        try:
            topics_text = "\n".join([
                f"{i+1}. {t.title} (评分: {t.score})\n   角度: {t.angle}\n   受众: {t.target_audience}"
                for i, t in enumerate(topics[:5])
            ])
            
            prompt = TOPIC_COMPARISON_PROMPT.format(topics=topics_text)
            
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=TOPIC_COMPARISON_SYSTEM
            )
            
            selected_idx = result.get("selected_index", 0)
            if 0 <= selected_idx < len(topics):
                selected_topic = topics[selected_idx]
            else:
                selected_topic = topics[0]
            
            return AgentResult(
                success=True,
                data={
                    "selected_topic": selected_topic,
                    "decision_reason": result.get("decision_reason", ""),
                    "alternative_plan": result.get("alternative_plan", ""),
                    "risk_assessment": result.get("risk_assessment", "")
                },
                message=f"选中选题: {selected_topic.title}"
            )
            
        except Exception as e:
            logger.error(f"选题比较失败: {e}")
            return AgentResult(
                success=True,
                data={"selected_topic": topics[0] if topics else None},
                message="使用默认选择"
            )
    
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
    
    def get_best_topic(self, topics: List[TopicScore]) -> Optional[TopicScore]:
        if not topics:
            return None
        return max(topics, key=lambda x: x.score)
