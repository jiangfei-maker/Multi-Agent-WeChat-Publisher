import logging
import json
from typing import Dict, List, Optional
from dataclasses import dataclass, field

from .base_agent import BaseAgent, AgentResult
from .news_agent import Topic, ResearchResult
from ..ai.llm_client import LLMClient
from ..ai.prompts import PromptTemplates

logger = logging.getLogger(__name__)

@dataclass
class ArticleOutline:
    title: str
    subtitle: str
    summary: str
    sections: List[Dict]

@dataclass
class Article:
    title: str
    subtitle: str
    summary: str
    content: str
    keywords: List[str] = field(default_factory=list)
    word_count: int = 0

class WriterAgent(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__("WriterAgent", llm_client)
        
    def execute(self, topic: Topic, materials: ResearchResult) -> AgentResult:
        return self.write_article(topic, materials)
    
    def write_article(self, topic: Topic, materials: ResearchResult) -> AgentResult:
        try:
            logger.info(f"开始撰写文章: {topic.title}")
            
            outline = self._generate_outline(topic, materials)
            
            article = self._write_content(outline, materials)
            
            polished_article = self._polish_article(article)
            
            keywords = self._extract_keywords(polished_article.content)
            
            final_article = Article(
                title=polished_article.title,
                subtitle=polished_article.subtitle,
                summary=polished_article.summary,
                content=polished_article.content,
                keywords=keywords,
                word_count=len(polished_article.content)
            )
            
            return AgentResult(
                success=True,
                data={
                    "article": final_article,
                    "outline": outline
                },
                message=f"文章撰写完成，共 {final_article.word_count} 字"
            )
            
        except Exception as e:
            logger.error(f"文章撰写失败: {e}")
            return AgentResult(
                success=False,
                data=None,
                message="文章撰写失败",
                error=str(e)
            )
    
    def _generate_outline(self, topic: Topic, materials: ResearchResult) -> ArticleOutline:
        logger.info("生成文章大纲...")
        
        materials_text = self._format_materials(materials)
        prompt = PromptTemplates.get_outline_prompt(topic.title, materials_text)
        
        try:
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=PromptTemplates.OUTLINE_GENERATION_SYSTEM
            )
            
            return ArticleOutline(
                title=result.get("title", topic.title),
                subtitle=result.get("subtitle", ""),
                summary=result.get("summary", ""),
                sections=result.get("sections", [])
            )
            
        except Exception as e:
            logger.error(f"大纲生成失败: {e}")
            return self._default_outline(topic)
    
    def _default_outline(self, topic: Topic) -> ArticleOutline:
        return ArticleOutline(
            title=topic.title,
            subtitle="",
            summary=f"本文将深入分析{topic.title}的相关内容。",
            sections=[
                {"title": "背景介绍", "points": ["事件背景", "相关历史"], "word_count": 300},
                {"title": "核心内容", "points": ["主要信息", "关键细节"], "word_count": 500},
                {"title": "深度分析", "points": ["影响分析", "未来展望"], "word_count": 400},
                {"title": "总结", "points": ["核心观点", "行动建议"], "word_count": 200}
            ]
        )
    
    def _write_content(self, outline: ArticleOutline, materials: ResearchResult) -> Article:
        logger.info("撰写文章正文...")
        
        materials_text = self._format_materials(materials)
        outline_text = json.dumps(outline.sections, ensure_ascii=False, indent=2)
        
        prompt = PromptTemplates.get_article_prompt(
            outline.title,
            outline.summary,
            outline_text,
            materials_text
        )
        
        content = self.llm_client.simple_chat(
            prompt,
            system_prompt=PromptTemplates.ARTICLE_WRITING_SYSTEM,
            max_tokens=8192
        )
        
        return Article(
            title=outline.title,
            subtitle=outline.subtitle,
            summary=outline.summary,
            content=content,
            word_count=len(content)
        )
    
    def _polish_article(self, article: Article) -> Article:
        logger.info("润色文章...")
        
        prompt = PromptTemplates.get_polish_prompt(article.content)
        
        polished_content = self.llm_client.simple_chat(
            prompt,
            system_prompt=PromptTemplates.ARTICLE_POLISH_SYSTEM,
            temperature=0.3
        )
        
        return Article(
            title=article.title,
            subtitle=article.subtitle,
            summary=article.summary,
            content=polished_content,
            word_count=len(polished_content)
        )
    
    def _extract_keywords(self, content: str) -> List[str]:
        prompt = PromptTemplates.get_keyword_extraction_prompt(content[:2000])
        
        try:
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=PromptTemplates.KEYWORD_EXTRACTION_SYSTEM
            )
            return result.get("core_keywords", [])
        except:
            return []
    
    def _format_materials(self, materials: ResearchResult) -> str:
        parts = []
        
        if materials.raw_materials:
            parts.append("===原始网络资料===\n" + materials.raw_materials[:5000])
        
        if materials.background:
            parts.append(f"背景：{materials.background}")
        
        if materials.key_points:
            parts.append("核心要点：\n" + "\n".join(f"- {p}" for p in materials.key_points))
        
        if materials.data:
            data_str = "\n".join(f"- {d}" for d in materials.data)
            parts.append(f"关键数据：\n{data_str}")
        
        if materials.quotes:
            parts.append("专家观点：\n" + "\n".join(f"- {q}" for q in materials.quotes))
        
        return "\n\n".join(parts)
    
    def optimize_title(self, article: Article) -> List[Dict]:
        logger.info("优化标题...")
        
        keywords = ", ".join(article.keywords[:5])
        prompt = PromptTemplates.get_title_optimization_prompt(
            article.title,
            article.summary,
            keywords
        )
        
        try:
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=PromptTemplates.TITLE_OPTIMIZATION_SYSTEM
            )
            return result if isinstance(result, list) else []
        except:
            return [{"title": article.title, "style": "原版", "score": 7}]
    
    def revise_article(self, article: Article, suggestions: List[str]) -> Article:
        logger.info("根据审核建议修改文章...")
        
        revision_prompt = f"""请根据以下审核建议修改文章：

原文：
{article.content}

审核建议：
{chr(10).join(f'- {s}' for s in suggestions)}

请直接输出修改后的文章内容，保持Markdown格式。"""
        
        revised_content = self.llm_client.simple_chat(
            revision_prompt,
            system_prompt=PromptTemplates.ARTICLE_WRITING_SYSTEM
        )
        
        return Article(
            title=article.title,
            subtitle=article.subtitle,
            summary=article.summary,
            content=revised_content,
            keywords=article.keywords,
            word_count=len(revised_content)
        )
