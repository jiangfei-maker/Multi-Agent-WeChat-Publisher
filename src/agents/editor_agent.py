import logging
import json
from typing import List, Dict, Optional
from dataclasses import dataclass

from .base_agent import BaseAgent, AgentResult
from .writer_agent import Article
from ..ai.llm_client import LLMClient

logger = logging.getLogger(__name__)

ARTICLE_REVISION_SYSTEM = """你是一位资深的科技媒体编辑，擅长根据审核反馈优化文章。
你的修改原则：
1. **保持原意**：不改变文章的核心观点和立场
2. **解决问题**：针对性地解决审核中发现的问题
3. **提升质量**：在修改中提升文章整体质量
4. **保持风格**：维持原文的写作风格和调性

## 修改策略
- 格式问题：直接修正，不影响内容
- 内容问题：补充或调整相关内容
- 逻辑问题：重新组织段落结构
- 语言问题：优化表达，提升可读性
- 敏感问题：谨慎处理，必要时删除或替换

## 注意事项
- 不要过度修改，保持原文特色
- 修改后要确保逻辑连贯
- 避免引入新的问题
- 保持Markdown格式"""

ARTICLE_REVISION_PROMPT = """请根据以下审核反馈修改文章。

【重要】输出要求：
1. 直接输出修改后的文章，不要有任何解释、思考过程或前言
2. 第一行必须是标题（以#开头）
3. 第二行留空
4. 第三行开始是正文内容
5. 不要输出"以下是修改后的文章"等提示语

## 原文信息
标题：{title}

原文内容：
{content}

## 审核反馈
评分：{score}/100

问题列表：
{issues}

修改建议：
{suggestions}

## 修改要求
1. 针对每个问题进行修改
2. 保持原文的核心观点和风格
3. 确保修改后逻辑连贯
4. 保持Markdown格式
5. 不要删除重要信息，只做优化调整

现在请直接输出修改后的文章："""

ARTICLE_POLISH_SYSTEM = """你是一位专业的文字编辑，擅长润色和优化文章。
你的润色原则：
1. 保持原文核心内容和观点不变
2. 优化语言表达，使其更加流畅
3. 调整段落结构，增强可读性
4. 确保专业术语使用准确
5. 保持Markdown格式

## 润色重点
- 修正语法和表达问题
- 优化段落过渡
- 增强文章节奏感
- 提升语言精炼度
- 确保风格一致性"""

ARTICLE_POLISH_PROMPT = """请润色以下文章：

{content}

润色要求：
1. 保持原文核心内容和观点
2. 优化语言表达，使其更加流畅
3. 调整段落结构，增强可读性
4. 确保专业术语使用准确
5. 保持Markdown格式
6. 不要改变文章结构

请直接输出润色后的文章："""

ARTICLE_EXPANSION_SYSTEM = """你是一位内容扩展专家，擅长在保持原意的基础上丰富文章内容。
扩展原则：
1. 补充相关背景信息
2. 增加数据支撑
3. 添加案例分析
4. 深化观点论述
5. 保持风格一致"""

ARTICLE_EXPANSION_PROMPT = """请扩展以下文章，目标字数增加{target_increase}字：

标题：{title}

当前内容：
{content}

当前字数：{current_words}
目标字数：{target_words}

扩展要求：
1. 在合适位置补充相关内容
2. 保持原文结构和风格
3. 新增内容要有价值，不是凑字数
4. 可以补充背景、数据、案例等
5. 保持Markdown格式

请输出扩展后的完整文章："""

ARTICLE_COMPRESSION_SYSTEM = """你是一位内容精简专家，擅长在保持核心信息的前提下压缩文章。
精简原则：
1. 删除冗余表述
2. 合并相似内容
3. 保留核心观点
4. 保持逻辑完整
5. 维持可读性"""

ARTICLE_COMPRESSION_PROMPT = """请精简以下文章，目标字数减少{target_decrease}字：

标题：{title}

当前内容：
{content}

当前字数：{current_words}
目标字数：{target_words}

精简要求：
1. 删除冗余和重复内容
2. 合并相似段落
3. 保留核心观点和关键信息
4. 保持逻辑完整
5. 保持Markdown格式

请输出精简后的完整文章："""

class EditorAgent(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__("EditorAgent", llm_client)
        
    def execute(self, article: Article, review_result: Dict) -> AgentResult:
        return self.revise_article(article, review_result)
    
    def revise_article(self, article: Article, review_result: Dict) -> AgentResult:
        try:
            logger.info(f"开始修改文章: {article.title}")
            
            issues_text = "\n".join([
                f"- [{i.get('severity', 'low')}] {i.get('type', '')}: {i.get('description', '')}"
                for i in review_result.get('issues', [])
            ])
            
            suggestions_text = "\n".join([
                f"{i+1}. {s}"
                for i, s in enumerate(review_result.get('suggestions', []))
            ])
            
            prompt = ARTICLE_REVISION_PROMPT.format(
                title=article.title,
                content=article.content,
                score=review_result.get('score', 0),
                issues=issues_text if issues_text else "无具体问题",
                suggestions=suggestions_text if suggestions_text else "无具体建议"
            )
            
            revised_content = self.llm_client.simple_chat(
                prompt,
                system_prompt=ARTICLE_REVISION_SYSTEM,
                max_tokens=8192
            )
            
            lines = revised_content.strip().split('\n')
            new_title = article.title
            new_content = revised_content
            
            title_line_idx = -1
            for i, line in enumerate(lines):
                if line.strip().startswith('#'):
                    title_line_idx = i
                    break
            
            if title_line_idx >= 0:
                new_title = lines[title_line_idx].replace('# ', '').replace('#', '').strip()
                content_lines = lines[title_line_idx + 1:]
                while content_lines and content_lines[0].strip() == '':
                    content_lines = content_lines[1:]
                new_content = '\n'.join(content_lines)
            
            revised_article = Article(
                title=new_title,
                subtitle=article.subtitle,
                summary=article.summary,
                content=new_content,
                keywords=article.keywords,
                word_count=len(new_content)
            )
            
            return AgentResult(
                success=True,
                data={"article": revised_article},
                message=f"文章修改完成，字数: {revised_article.word_count}"
            )
            
        except Exception as e:
            logger.error(f"文章修改失败: {e}")
            return AgentResult(
                success=False,
                data=None,
                message="文章修改失败",
                error=str(e)
            )
    
    def polish_article(self, article: Article) -> AgentResult:
        try:
            logger.info("开始润色文章...")
            
            prompt = ARTICLE_POLISH_PROMPT.format(content=article.content)
            
            polished_content = self.llm_client.simple_chat(
                prompt,
                system_prompt=ARTICLE_POLISH_SYSTEM,
                temperature=0.3
            )
            
            polished_article = Article(
                title=article.title,
                subtitle=article.subtitle,
                summary=article.summary,
                content=polished_content,
                keywords=article.keywords,
                word_count=len(polished_content)
            )
            
            return AgentResult(
                success=True,
                data={"article": polished_article},
                message="文章润色完成"
            )
            
        except Exception as e:
            logger.error(f"文章润色失败: {e}")
            return AgentResult(
                success=True,
                data={"article": article},
                message="润色失败，保持原文"
            )
    
    def expand_article(self, article: Article, target_words: int) -> AgentResult:
        try:
            current_words = article.word_count
            target_increase = target_words - current_words
            
            if target_increase <= 0:
                return AgentResult(
                    success=True,
                    data={"article": article},
                    message="当前字数已达标，无需扩展"
                )
            
            logger.info(f"开始扩展文章，目标增加 {target_increase} 字...")
            
            prompt = ARTICLE_EXPANSION_PROMPT.format(
                title=article.title,
                content=article.content,
                current_words=current_words,
                target_words=target_words,
                target_increase=target_increase
            )
            
            expanded_content = self.llm_client.simple_chat(
                prompt,
                system_prompt=ARTICLE_EXPANSION_SYSTEM,
                max_tokens=8192
            )
            
            expanded_article = Article(
                title=article.title,
                subtitle=article.subtitle,
                summary=article.summary,
                content=expanded_content,
                keywords=article.keywords,
                word_count=len(expanded_content)
            )
            
            return AgentResult(
                success=True,
                data={"article": expanded_article},
                message=f"文章扩展完成，字数: {expanded_article.word_count}"
            )
            
        except Exception as e:
            logger.error(f"文章扩展失败: {e}")
            return AgentResult(
                success=True,
                data={"article": article},
                message="扩展失败，保持原文"
            )
    
    def compress_article(self, article: Article, target_words: int) -> AgentResult:
        try:
            current_words = article.word_count
            target_decrease = current_words - target_words
            
            if target_decrease <= 0:
                return AgentResult(
                    success=True,
                    data={"article": article},
                    message="当前字数已达标，无需精简"
                )
            
            logger.info(f"开始精简文章，目标减少 {target_decrease} 字...")
            
            prompt = ARTICLE_COMPRESSION_PROMPT.format(
                title=article.title,
                content=article.content,
                current_words=current_words,
                target_words=target_words,
                target_decrease=target_decrease
            )
            
            compressed_content = self.llm_client.simple_chat(
                prompt,
                system_prompt=ARTICLE_COMPRESSION_SYSTEM,
                max_tokens=8192
            )
            
            compressed_article = Article(
                title=article.title,
                subtitle=article.subtitle,
                summary=article.summary,
                content=compressed_content,
                keywords=article.keywords,
                word_count=len(compressed_content)
            )
            
            return AgentResult(
                success=True,
                data={"article": compressed_article},
                message=f"文章精简完成，字数: {compressed_article.word_count}"
            )
            
        except Exception as e:
            logger.error(f"文章精简失败: {e}")
            return AgentResult(
                success=True,
                data={"article": article},
                message="精简失败，保持原文"
            )
    
    def fix_specific_issue(self, article: Article, issue_type: str, issue_desc: str) -> AgentResult:
        try:
            prompt = f"""请修复文章中的以下问题：

问题类型：{issue_type}
问题描述：{issue_desc}

文章内容：
{article.content}

请只修复上述问题，不要做其他修改。保持Markdown格式。

请输出修复后的完整文章："""

            fixed_content = self.llm_client.simple_chat(
                prompt,
                system_prompt=ARTICLE_REVISION_SYSTEM,
                max_tokens=8192
            )
            
            fixed_article = Article(
                title=article.title,
                subtitle=article.subtitle,
                summary=article.summary,
                content=fixed_content,
                keywords=article.keywords,
                word_count=len(fixed_content)
            )
            
            return AgentResult(
                success=True,
                data={"article": fixed_article},
                message=f"问题修复完成: {issue_type}"
            )
            
        except Exception as e:
            logger.error(f"问题修复失败: {e}")
            return AgentResult(
                success=False,
                data=None,
                message="问题修复失败",
                error=str(e)
            )
