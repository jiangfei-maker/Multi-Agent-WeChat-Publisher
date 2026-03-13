import logging
import json
from typing import List, Dict, Optional
from dataclasses import dataclass, field

from .base_agent import BaseAgent, AgentResult
from ..ai.llm_client import LLMClient

logger = logging.getLogger(__name__)

@dataclass
class OutlineSection:
    title: str
    points: List[str]
    word_count: int
    key_data: List[str] = field(default_factory=list)
    tone: str = ""

@dataclass
class ArticleOutline:
    title: str
    subtitle: str
    summary: str
    sections: List[OutlineSection]
    total_words: int
    style: str
    hooks: List[str]

OUTLINE_GENERATION_SYSTEM = """你是一位资深的科技自媒体主编，拥有丰富的文章策划经验。
你擅长根据选题和资料，设计结构清晰、逻辑严密、吸引读者的文章大纲。

## 核心能力
1. **结构设计**：构建层次分明、逻辑连贯的文章框架
2. **节奏把控**：合理安排信息密度，保持阅读节奏
3. **亮点提炼**：从资料中挖掘最有价值的信息点
4. **读者思维**：站在读者角度设计内容呈现方式

## 大纲设计原则
1. **开头抓人**：前200字必须抓住读者注意力
2. **层次递进**：由浅入深，层层推进
3. **数据支撑**：每个观点都要有数据或案例支撑
4. **金句收尾**：结尾要有令人印象深刻的总结

## 结构模板
- 开篇（10%）：引入话题，设置悬念
- 背景（15%）：交代背景，建立认知
- 核心（40%）：深入分析，呈现观点
- 延展（20%）：关联话题，拓展视野
- 收尾（15%）：总结升华，引导互动

## 注意事项
- 避免平铺直叙，要有起伏节奏
- 每个段落要有明确的信息增量
- 适当设置悬念和反转
- 保持专业性的同时兼顾可读性"""

OUTLINE_GENERATION_PROMPT = """请根据以下选题和资料，设计一篇高质量的科技文章大纲：

## 选题信息
- 标题：{topic}
- 写作角度：{angle}
- 目标受众：{audience}

## 参考资料
{materials}

## 设计要求
1. 总字数：2000-3000字
2. 风格：专业但不晦涩，有深度又有趣味
3. 结构：5-7个章节，层次分明
4. 每个章节要有明确的写作要点和预估字数

## 输出格式（JSON）
{{
    "title": "文章标题（可优化原标题）",
    "subtitle": "副标题（可选，用于补充说明）",
    "summary": "文章摘要（100字以内，用于封面展示）",
    "style": "写作风格定位",
    "hooks": ["开篇悬念/吸引点1", "开篇悬念/吸引点2"],
    "sections": [
        {{
            "title": "章节标题",
            "points": ["要点1", "要点2", "要点3"],
            "word_count": 300,
            "key_data": ["需要引用的数据/案例"],
            "tone": "章节基调（如：轻松/严肃/悬念）"
        }}
    ],
    "total_words": 2500,
    "key_questions": ["文章要回答的核心问题1", "核心问题2"],
    "unique_angle": "本文的独特视角"
}}

请开始设计大纲："""

OUTLINE_OPTIMIZATION_SYSTEM = """你是一位文章结构优化专家，擅长发现和改进大纲中的问题。
你需要检查：
1. 结构是否平衡
2. 逻辑是否连贯
3. 重点是否突出
4. 节奏是否合理"""

OUTLINE_OPTIMIZATION_PROMPT = """请优化以下文章大纲：

{outline}

检查要点：
1. 各章节字数分配是否合理
2. 信息密度是否均匀
3. 是否有重复或冗余内容
4. 开头是否足够吸引人
5. 结尾是否有力度

请输出优化后的完整大纲（JSON格式）："""

class OutlineAgent(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__("OutlineAgent", llm_client)
        
    def execute(self, topic_title: str, angle: str, materials: str, audience: str = "科技爱好者") -> AgentResult:
        return self.generate_outline(topic_title, angle, materials, audience)
    
    def generate_outline(self, topic_title: str, angle: str, materials: str, audience: str = "科技爱好者") -> AgentResult:
        try:
            logger.info(f"开始生成文章大纲: {topic_title}")
            
            prompt = OUTLINE_GENERATION_PROMPT.format(
                topic=topic_title,
                angle=angle,
                audience=audience,
                materials=materials[:6000]
            )
            
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=OUTLINE_GENERATION_SYSTEM
            )
            
            sections = []
            for section_data in result.get("sections", []):
                sections.append(OutlineSection(
                    title=section_data.get("title", ""),
                    points=section_data.get("points", []),
                    word_count=section_data.get("word_count", 300),
                    key_data=section_data.get("key_data", []),
                    tone=section_data.get("tone", "")
                ))
            
            outline = ArticleOutline(
                title=result.get("title", topic_title),
                subtitle=result.get("subtitle", ""),
                summary=result.get("summary", ""),
                sections=sections,
                total_words=result.get("total_words", 2500),
                style=result.get("style", "专业分析"),
                hooks=result.get("hooks", [])
            )
            
            return AgentResult(
                success=True,
                data={
                    "outline": outline,
                    "key_questions": result.get("key_questions", []),
                    "unique_angle": result.get("unique_angle", "")
                },
                message=f"大纲生成完成，共 {len(sections)} 个章节，预计 {outline.total_words} 字"
            )
            
        except Exception as e:
            logger.error(f"大纲生成失败: {e}")
            return AgentResult(
                success=False,
                data=None,
                message="大纲生成失败",
                error=str(e)
            )
    
    def optimize_outline(self, outline: ArticleOutline) -> AgentResult:
        try:
            outline_text = json.dumps({
                "title": outline.title,
                "sections": [
                    {
                        "title": s.title,
                        "points": s.points,
                        "word_count": s.word_count
                    }
                    for s in outline.sections
                ]
            }, ensure_ascii=False, indent=2)
            
            prompt = OUTLINE_OPTIMIZATION_PROMPT.format(outline=outline_text)
            
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=OUTLINE_OPTIMIZATION_SYSTEM
            )
            
            sections = []
            for section_data in result.get("sections", []):
                sections.append(OutlineSection(
                    title=section_data.get("title", ""),
                    points=section_data.get("points", []),
                    word_count=section_data.get("word_count", 300),
                    key_data=section_data.get("key_data", []),
                    tone=section_data.get("tone", "")
                ))
            
            optimized = ArticleOutline(
                title=result.get("title", outline.title),
                subtitle=result.get("subtitle", outline.subtitle),
                summary=result.get("summary", outline.summary),
                sections=sections,
                total_words=result.get("total_words", outline.total_words),
                style=result.get("style", outline.style),
                hooks=result.get("hooks", outline.hooks)
            )
            
            return AgentResult(
                success=True,
                data={"outline": optimized},
                message="大纲优化完成"
            )
            
        except Exception as e:
            logger.error(f"大纲优化失败: {e}")
            return AgentResult(
                success=True,
                data={"outline": outline},
                message="使用原始大纲"
            )
    
    def adjust_outline_by_feedback(self, outline: ArticleOutline, feedback: str) -> AgentResult:
        try:
            prompt = f"""请根据以下反馈意见调整文章大纲：

当前大纲：
{json.dumps({
    "title": outline.title,
    "sections": [{"title": s.title, "points": s.points, "word_count": s.word_count} for s in outline.sections]
}, ensure_ascii=False, indent=2)}

反馈意见：
{feedback}

请输出调整后的完整大纲（JSON格式）："""

            result = self.llm_client.analyze_json(prompt)
            
            sections = []
            for section_data in result.get("sections", []):
                sections.append(OutlineSection(
                    title=section_data.get("title", ""),
                    points=section_data.get("points", []),
                    word_count=section_data.get("word_count", 300)
                ))
            
            adjusted = ArticleOutline(
                title=result.get("title", outline.title),
                subtitle=result.get("subtitle", outline.subtitle),
                summary=result.get("summary", outline.summary),
                sections=sections,
                total_words=result.get("total_words", outline.total_words),
                style=outline.style,
                hooks=outline.hooks
            )
            
            return AgentResult(
                success=True,
                data={"outline": adjusted},
                message="大纲调整完成"
            )
            
        except Exception as e:
            logger.error(f"大纲调整失败: {e}")
            return AgentResult(
                success=True,
                data={"outline": outline},
                message="保持原始大纲"
            )
