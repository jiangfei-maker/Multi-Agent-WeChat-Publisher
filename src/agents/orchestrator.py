import os
import json
import re
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum

from .base_agent import AgentResult
from .news_agent import NewsAgent, Topic, ResearchResult
from .topic_analyzer_agent import TopicAnalyzerAgent, TopicScore
from .outline_agent import OutlineAgent, ArticleOutline
from .writer_agent import WriterAgent, Article
from .image_agent import ImageAgent, ImageInfo
from .review_agent import ReviewAgent, ReviewResult, ReviewStatus
from .editor_agent import EditorAgent
from ..ai.llm_client import LLMClient
from ..core.publisher import WeChatPublisher
from ..core.style_renderer import StyleRenderer
from ..config.settings import settings

logger = logging.getLogger(__name__)

class WorkflowStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

@dataclass
class WorkflowState:
    status: WorkflowStatus
    current_stage: str
    topic: Optional[Dict] = None
    outline: Optional[Dict] = None
    article: Optional[Dict] = None
    images: Optional[List[Dict]] = None
    review_result: Optional[Dict] = None
    revision_count: int = 0
    draft_id: Optional[str] = None
    errors: List[str] = field(default_factory=list)
    started_at: str = ""
    completed_at: str = ""
    
    def to_dict(self) -> Dict:
        result = {}
        for key, value in asdict(self).items():
            if isinstance(value, Enum):
                result[key] = value.value
            else:
                result[key] = value
        return result

class Orchestrator:
    STAGES = [
        "init",
        "news_collection",
        "topic_analysis",
        "topic_selection", 
        "research",
        "outline_generation",
        "content_writing",
        "image_processing",
        "review",
        "revision",
        "publishing",
        "completed"
    ]
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.llm_client = LLMClient(api_key=api_key, model=model)
        
        self.news_agent = NewsAgent(self.llm_client)
        self.topic_analyzer = TopicAnalyzerAgent(self.llm_client)
        self.outline_agent = OutlineAgent(self.llm_client)
        self.writer_agent = WriterAgent(self.llm_client)
        self.image_agent = ImageAgent(self.llm_client)
        self.review_agent = ReviewAgent(self.llm_client)
        self.editor_agent = EditorAgent(self.llm_client)
        
        self.publisher = WeChatPublisher()
        
        self.state = WorkflowState(
            status=WorkflowStatus.PENDING,
            current_stage="init",
            started_at=datetime.now().isoformat()
        )
        
        self.max_revision_attempts = 3
        self.min_review_score = 70
        self.save_state_path = os.path.join(settings.LOG_DIR, "workflow_state.json")
        
    def run(self, platform: str = "all", auto_publish: bool = False) -> Dict:
        logger.info("="*50)
        logger.info("开始执行多智能体工作流")
        logger.info("="*50)
        
        self.state.status = WorkflowStatus.RUNNING
        
        try:
            result = self._execute_workflow(platform, auto_publish)
            self.state.status = WorkflowStatus.COMPLETED
            self.state.completed_at = datetime.now().isoformat()
            return result
            
        except Exception as e:
            self.state.status = WorkflowStatus.FAILED
            self.state.errors.append(str(e))
            logger.error(f"工作流执行失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "state": self.state.to_dict()
            }
    
    def _execute_workflow(self, platform: str, auto_publish: bool) -> Dict:
        self._update_stage("news_collection")
        news_result = self.news_agent.run(platform=platform, keyword_filter=True)
        
        if not news_result.success:
            raise Exception(f"新闻收集失败: {news_result.message}")
        
        raw_news = news_result.data.get("raw_news", [])
        if not raw_news:
            raise Exception("未找到符合条件的新闻")
        
        self._update_stage("topic_analysis")
        analysis_result = self.topic_analyzer.run(news_list=raw_news)
        
        if not analysis_result.success:
            raise Exception(f"选题分析失败: {analysis_result.message}")
        
        topics = analysis_result.data.get("topics", [])
        if not topics:
            raise Exception("未找到合适的选题")
        
        self._update_stage("topic_selection")
        comparison_result = self.topic_analyzer.compare_topics(topics)
        selected_topic = comparison_result.data.get("selected_topic")
        
        if not selected_topic:
            selected_topic = self.topic_analyzer.get_best_topic(topics)
        
        self.state.topic = {
            "title": selected_topic.title,
            "score": selected_topic.score,
            "reason": selected_topic.reason,
            "angle": selected_topic.angle,
            "target_audience": selected_topic.target_audience
        }
        logger.info(f"选中选题: {selected_topic.title} (评分: {selected_topic.score})")
        
        self._update_stage("research")
        topic_obj = Topic(
            title=selected_topic.title,
            score=selected_topic.score,
            reason=selected_topic.reason,
            angle=selected_topic.angle,
            source=selected_topic.source,
            url=selected_topic.url
        )
        materials = self.news_agent.research_topic(topic_obj)
        logger.info(f"资料搜集完成，获取 {len(materials.key_points)} 个要点")
        
        self._update_stage("outline_generation")
        materials_text = self._format_materials(materials)
        outline_result = self.outline_agent.run(
            topic_title=selected_topic.title,
            angle=selected_topic.angle,
            materials=materials_text,
            audience=selected_topic.target_audience
        )
        
        if not outline_result.success:
            raise Exception(f"大纲生成失败: {outline_result.message}")
        
        outline = outline_result.data.get("outline")
        self.state.outline = {
            "title": outline.title,
            "subtitle": outline.subtitle,
            "summary": outline.summary,
            "total_words": outline.total_words,
            "sections_count": len(outline.sections)
        }
        logger.info(f"大纲生成完成: {outline.title}，共 {len(outline.sections)} 个章节")
        
        self._update_stage("content_writing")
        write_result = self.writer_agent.run(topic=topic_obj, materials=materials)
        
        if not write_result.success:
            raise Exception(f"文章撰写失败: {write_result.message}")
        
        article = write_result.data.get("article")
        self.state.article = {
            "title": article.title,
            "summary": article.summary,
            "word_count": article.word_count,
            "keywords": article.keywords
        }
        logger.info(f"文章撰写完成: {article.title} ({article.word_count}字)")
        
        self._update_stage("image_processing")
        image_result = self.image_agent.run(article=article, max_images=5, materials=materials)
        
        images = []
        cover = None
        if image_result.success:
            images = image_result.data.get("images", [])
            cover = image_result.data.get("cover")
            self.state.images = [{"url": img.url, "local_path": img.local_path} for img in images]
            logger.info(f"图片处理完成，获取 {len(images)} 张配图")
            if cover:
                logger.info(f"封面图片: {cover.local_path if cover.local_path else '无本地路径'}")
            else:
                logger.warning("未获取到封面图片")
        else:
            logger.warning(f"图片处理失败: {image_result.message}")
        
        self._update_stage("review")
        review_result = self.review_agent.run(article=article, images=images)
        
        if not review_result.success:
            raise Exception(f"文章审核失败: {review_result.message}")
        
        review_data = review_result.data
        self.state.review_result = {
            "status": review_data.status.value,
            "score": review_data.score,
            "issues": [{"type": i.type, "description": i.description, "severity": i.severity} for i in review_data.issues],
            "suggestions": review_data.suggestions
        }
        
        if review_data.status == ReviewStatus.REJECTED:
            raise Exception(f"文章被拒绝: {[i.description for i in review_data.issues]}")
        
        if review_data.status == ReviewStatus.NEEDS_REVISION or review_data.score < self.min_review_score:
            article = self._revise_article_loop(article, review_data, images)
        
        logger.info(f"审核完成，状态: {review_data.status.value}，评分: {review_data.score}")
        
        self._update_stage("publishing")
        publish_result = self._publish_article(article, images, cover, auto_publish)
        
        self._update_stage("completed")
        
        return {
            "success": True,
            "article": {
                "title": article.title,
                "summary": article.summary,
                "content": article.content,
                "word_count": article.word_count,
                "keywords": article.keywords
            },
            "images": [{"local_path": img.local_path, "url": img.url, "caption": img.caption} for img in images],
            "review": {
                "status": self.state.review_result.get("status"),
                "score": self.state.review_result.get("score")
            },
            "publish": publish_result,
            "state": self.state.to_dict()
        }
    
    def _update_stage(self, stage: str):
        self.state.current_stage = stage
        logger.info(f"\n{'='*30}\n进入阶段: {stage}\n{'='*30}")
        self._save_state()
    
    def _revise_article_loop(self, article: Article, review_data: ReviewResult, images: List[ImageInfo]) -> Article:
        logger.info("开始文章修改循环...")
        
        current_article = article
        current_review = review_data
        
        for attempt in range(self.max_revision_attempts):
            self._update_stage("revision")
            self.state.revision_count = attempt + 1
            logger.info(f"第 {attempt + 1} 次修改尝试...")
            
            review_dict = {
                "score": current_review.score,
                "issues": [{"type": i.type, "description": i.description, "severity": i.severity} for i in current_review.issues],
                "suggestions": current_review.suggestions
            }
            
            revision_result = self.editor_agent.run(article=current_article, review_result=review_dict)
            
            if not revision_result.success:
                logger.warning(f"第 {attempt + 1} 次修改失败")
                continue
            
            revised_article = revision_result.data.get("article")
            
            polish_result = self.editor_agent.polish_article(revised_article)
            if polish_result.success:
                revised_article = polish_result.data.get("article")
            
            new_review = self.review_agent.run(article=revised_article, images=images)
            
            if new_review.success:
                current_review = new_review.data
                current_article = revised_article
                
                self.state.review_result = {
                    "status": current_review.status.value,
                    "score": current_review.score,
                    "issues": [{"type": i.type, "description": i.description, "severity": i.severity} for i in current_review.issues]
                }
                
                logger.info(f"第 {attempt + 1} 次审核评分: {current_review.score}")
                
                if current_review.score >= self.min_review_score and current_review.status != ReviewStatus.NEEDS_REVISION:
                    logger.info(f"文章修改完成，最终评分: {current_review.score}")
                    return current_article
        
        logger.warning(f"达到最大修改次数 {self.max_revision_attempts}，使用最后版本")
        return current_article
    
    def _publish_article(self, article: Article, images: List[ImageInfo], 
                         cover: Optional[ImageInfo], auto_publish: bool) -> Dict:
        try:
            self.publisher.get_access_token()
            
            uploaded_urls = []
            for img in images:
                if img.local_path and os.path.exists(img.local_path):
                    _, url = self.publisher.upload_image(img.local_path)
                    if url:
                        uploaded_urls.append(url)
                        logger.info(f"图片上传成功: {os.path.basename(img.local_path)}")
            
            thumb_media_id = None
            
            if cover and cover.local_path and os.path.exists(cover.local_path):
                thumb_media_id = self.publisher.upload_thumb(cover.local_path)
                logger.info(f"使用封面图片: {os.path.basename(cover.local_path)}")
            
            if not thumb_media_id and images:
                for img in images:
                    if img.local_path and os.path.exists(img.local_path):
                        thumb_media_id = self.publisher.upload_thumb(img.local_path)
                        logger.info(f"使用配图作为封面: {os.path.basename(img.local_path)}")
                        break
            
            if not thumb_media_id:
                default_cover = os.path.join(settings.DATA_DIR, "images", "cover.png")
                if os.path.exists(default_cover):
                    logger.info("使用默认封面图")
                    thumb_media_id = self.publisher.upload_thumb(default_cover)
                else:
                    logger.warning("未找到封面图，无法创建草稿")
                    raise Exception("缺少封面图，无法创建草稿")
            
            content_with_images = self._insert_images(article.content, uploaded_urls, images)
            html_content = StyleRenderer.render(content_with_images)
            
            if thumb_media_id and auto_publish:
                draft_id = self.publisher.create_draft(
                    title=article.title,
                    content=html_content,
                    thumb_media_id=thumb_media_id,
                    digest=article.summary
                )
                
                self.state.draft_id = draft_id
                
                return {
                    "success": True,
                    "draft_id": draft_id,
                    "message": "草稿创建成功，请前往公众号后台确认发布"
                }
            else:
                local_path = self._save_local_article(article, uploaded_urls)
                return {
                    "success": True,
                    "draft_id": None,
                    "local_path": local_path,
                    "message": "已生成本地文章" + ("，请手动上传" if not auto_publish else "")
                }
                
        except Exception as e:
            logger.error(f"发布失败: {e}")
            local_path = self._save_local_article(article, [])
            return {
                "success": False,
                "error": str(e),
                "local_path": local_path,
                "message": "发布失败，已保存本地副本"
            }
    
    def _insert_images(self, content: str, image_urls: List[str], images: List = None) -> str:
        if not image_urls:
            return content
        
        captions = []
        if images:
            for img in images:
                if hasattr(img, 'caption') and img.caption:
                    captions.append(img.caption)
                else:
                    captions.append("")
        
        image_markers = re.findall(r'【图片[：:]\s*([^】]+)】', content)
        image_markers.extend(re.findall(r'【配图建议[：:]\s*([^】]+)】', content))
        image_markers.extend(re.findall(r'\[图片[：:]\s*([^\]]+)\]', content))
        
        if image_markers:
            result = content
            for i, url in enumerate(image_urls):
                if i < len(image_markers):
                    caption = captions[i] if i < len(captions) else image_markers[i]
                    
                    patterns = [
                        r'【图片[：:]\s*' + re.escape(image_markers[i]) + r'】',
                        r'【配图建议[：:]\s*' + re.escape(image_markers[i]) + r'】',
                        r'\[图片[：:]\s*' + re.escape(image_markers[i]) + r'\]'
                    ]
                    
                    image_block = f"![{caption}]({url})\n\n*图：{caption}*"
                    
                    for pattern in patterns:
                        if re.search(pattern, result):
                            result = re.sub(pattern, image_block, result, count=1)
                            break
            
            return result
        
        paragraphs = re.split(r'\n\n+', content)
        
        insert_positions = []
        total_paragraphs = len(paragraphs)
        
        if len(image_urls) == 1:
            insert_positions = [total_paragraphs // 2]
        elif len(image_urls) == 2:
            insert_positions = [total_paragraphs // 3, 2 * total_paragraphs // 3]
        else:
            interval = total_paragraphs // (len(image_urls) + 1)
            insert_positions = [interval * (i + 1) for i in range(len(image_urls))]
        
        result_paragraphs = []
        image_idx = 0
        
        for i, para in enumerate(paragraphs):
            result_paragraphs.append(para)
            
            if image_idx < len(image_urls) and i + 1 in insert_positions[:image_idx + 1]:
                if insert_positions[image_idx] == i + 1 or (image_idx < len(insert_positions) and i + 1 >= insert_positions[image_idx]):
                    caption = captions[image_idx] if image_idx < len(captions) else ""
                    
                    if caption:
                        image_block = f"\n\n![{caption}]({image_urls[image_idx]})\n\n*图：{caption}*\n\n"
                    else:
                        image_block = f"\n\n![配图{image_idx + 1}]({image_urls[image_idx]})\n\n"
                    
                    result_paragraphs.append(image_block)
                    image_idx += 1
        
        return "\n".join(result_paragraphs)
    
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
    
    def _save_local_article(self, article: Article, image_urls: List[str]) -> str:
        filename = f"article_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = os.path.join(settings.DATA_DIR, filename)
        
        content = f"""# {article.title}

> {article.summary}

{article.content}

---
*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*关键词: {', '.join(article.keywords)}*
"""
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        logger.info(f"文章已保存至: {filepath}")
        return filepath
    
    def _save_state(self):
        try:
            with open(self.save_state_path, "w", encoding="utf-8") as f:
                json.dump(self.state.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"状态保存失败: {e}")
    
    def get_status(self) -> Dict:
        return {
            "status": self.state.status.value,
            "current_stage": self.state.current_stage,
            "topic": self.state.topic,
            "outline": self.state.outline,
            "article_info": {
                "title": self.state.article.get("title") if self.state.article else None,
                "word_count": self.state.article.get("word_count") if self.state.article else 0
            } if self.state.article else None,
            "review_score": self.state.review_result.get("score") if self.state.review_result else None,
            "revision_count": self.state.revision_count,
            "draft_id": self.state.draft_id,
            "errors": self.state.errors
        }
    
    def pause(self):
        self.state.status = WorkflowStatus.PAUSED
        self._save_state()
        logger.info("工作流已暂停")
    
    def resume(self):
        if self.state.status == WorkflowStatus.PAUSED:
            self.state.status = WorkflowStatus.RUNNING
            logger.info("工作流已恢复")
            return True
        return False
