import logging
import json
import re
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum

from .base_agent import BaseAgent, AgentResult
from .writer_agent import Article
from .image_agent import ImageInfo
from ..ai.llm_client import LLMClient
from ..ai.prompts import PromptTemplates

logger = logging.getLogger(__name__)

class ReviewStatus(Enum):
    PASSED = "passed"
    NEEDS_REVISION = "needs_revision"
    REJECTED = "rejected"

@dataclass
class ReviewIssue:
    type: str
    description: str
    severity: str
    position: str = ""

@dataclass
class ReviewResult:
    status: ReviewStatus
    score: int
    issues: List[ReviewIssue]
    suggestions: List[str]
    sensitive_words: List[str]
    
    @property
    def passed(self) -> bool:
        return self.status == ReviewStatus.PASSED

class ReviewAgent(BaseAgent):
    SENSITIVE_WORDS = [
        "政治敏感词", "违禁词", "敏感事件"
    ]
    
    QUALITY_CRITERIA = {
        "min_word_count": 800,
        "max_word_count": 5000,
        "min_paragraphs": 3,
        "required_elements": ["标题", "正文"]
    }
    
    def __init__(self, llm_client: LLMClient):
        super().__init__("ReviewAgent", llm_client)
        
    def execute(self, article: Article, images: List[ImageInfo] = None) -> AgentResult:
        return self.review(article, images)
    
    def review(self, article: Article, images: List[ImageInfo] = None) -> AgentResult:
        try:
            logger.info("开始审核文章...")
            
            issues = []
            suggestions = []
            
            format_issues = self._check_format(article)
            issues.extend(format_issues)
            
            sensitive_result = self._check_sensitive_content(article.content)
            issues.extend(sensitive_result["issues"])
            
            quality_result = self._check_quality_with_ai(article)
            issues.extend(quality_result.get("issues", []))
            suggestions.extend(quality_result.get("suggestions", []))
            
            score = self._calculate_score(article, issues)
            
            status = self._determine_status(score, issues)
            
            result = ReviewResult(
                status=status,
                score=score,
                issues=issues,
                suggestions=suggestions,
                sensitive_words=sensitive_result.get("words", [])
            )
            
            return AgentResult(
                success=True,
                data=result,
                message=f"审核完成，状态: {status.value}，评分: {score}"
            )
            
        except Exception as e:
            logger.error(f"文章审核失败: {e}")
            return AgentResult(
                success=False,
                data=None,
                message="文章审核失败",
                error=str(e)
            )
    
    def _check_format(self, article: Article) -> List[ReviewIssue]:
        issues = []
        
        word_count = len(article.content)
        if word_count < self.QUALITY_CRITERIA["min_word_count"]:
            issues.append(ReviewIssue(
                type="format",
                description=f"文章字数不足，当前{word_count}字，建议至少{self.QUALITY_CRITERIA['min_word_count']}字",
                severity="medium"
            ))
        elif word_count > self.QUALITY_CRITERIA["max_word_count"]:
            issues.append(ReviewIssue(
                type="format",
                description=f"文章字数过多，当前{word_count}字，建议不超过{self.QUALITY_CRITERIA['max_word_count']}字",
                severity="low"
            ))
        
        if not article.title or len(article.title) < 5:
            issues.append(ReviewIssue(
                type="format",
                description="标题过短或缺失",
                severity="high"
            ))
        
        if not article.summary or len(article.summary) < 20:
            issues.append(ReviewIssue(
                type="format",
                description="摘要过短或缺失",
                severity="medium"
            ))
        
        paragraphs = [p for p in article.content.split("\n\n") if p.strip()]
        if len(paragraphs) < self.QUALITY_CRITERIA["min_paragraphs"]:
            issues.append(ReviewIssue(
                type="format",
                description="文章段落过少，建议增加分段",
                severity="low"
            ))
        
        return issues
    
    def _check_sensitive_content(self, content: str) -> Dict:
        issues = []
        words = []
        
        try:
            prompt = PromptTemplates.get_sensitive_check_prompt(content[:2000])
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=PromptTemplates.SENSITIVE_CHECK_SYSTEM
            )
            
            if result.get("has_sensitive", False):
                words = [item.get("text", "") for item in result.get("sensitive_items", [])]
                
                for item in result.get("sensitive_items", []):
                    severity = "high" if result.get("risk_level") == "high" else "medium"
                    issues.append(ReviewIssue(
                        type="sensitive",
                        description=f"检测到敏感内容: {item.get('text', '')}",
                        severity=severity,
                        position=item.get("suggestion", "")
                    ))
                    
        except Exception as e:
            logger.error(f"敏感内容检测失败: {e}")
        
        return {"issues": issues, "words": words}
    
    def _check_quality_with_ai(self, article: Article) -> Dict:
        try:
            prompt = PromptTemplates.get_review_prompt(article.title, article.content[:3000])
            result = self.llm_client.analyze_json(
                prompt,
                system_prompt=PromptTemplates.REVIEW_SYSTEM
            )
            
            issues = []
            for item in result.get("issues", []):
                issues.append(ReviewIssue(
                    type=item.get("type", "quality"),
                    description=item.get("description", ""),
                    severity=item.get("severity", "low")
                ))
            
            return {
                "issues": issues,
                "suggestions": result.get("suggestions", [])
            }
            
        except Exception as e:
            logger.error(f"AI质量检测失败: {e}")
            return {"issues": [], "suggestions": []}
    
    def _calculate_score(self, article: Article, issues: List[ReviewIssue]) -> int:
        score = 100
        
        for issue in issues:
            if issue.severity == "high":
                score -= 20
            elif issue.severity == "medium":
                score -= 10
            else:
                score -= 5
        
        word_count = len(article.content)
        if 1500 <= word_count <= 3000:
            score += 5
        elif word_count > 3000:
            score += 3
            
        if article.keywords and len(article.keywords) >= 3:
            score += 2
            
        return max(0, min(100, score))
    
    def _determine_status(self, score: int, issues: List[ReviewIssue]) -> ReviewStatus:
        high_severity = any(i.severity == "high" for i in issues)
        sensitive_issues = any(i.type == "sensitive" for i in issues)
        
        if sensitive_issues:
            return ReviewStatus.REJECTED
        
        if high_severity or score < 60:
            return ReviewStatus.NEEDS_REVISION
        
        return ReviewStatus.PASSED
    
    def quick_review(self, content: str) -> bool:
        for word in self.SENSITIVE_WORDS:
            if word in content:
                return False
        return True
