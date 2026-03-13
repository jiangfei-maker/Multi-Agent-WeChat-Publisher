#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
公众号工作流系统 - 单元测试
运行方式: python -m pytest tests/test_core.py -v
"""

import os
import sys
import pytest
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestLLMClient:
    """LLM客户端测试"""
    
    @patch('src.ai.llm_client.os.getenv')
    def test_init_with_api_key(self, mock_getenv):
        """测试使用API密钥初始化"""
        mock_getenv.return_value = "test_api_key"
        
        from src.ai.llm_client import LLMClient
        client = LLMClient(api_key="test_key")
        
        assert client.api_key == "test_key"
        assert client.model == "z-ai/glm4.7"
    
    @patch('src.ai.llm_client.os.getenv')
    def test_init_without_api_key_raises_error(self, mock_getenv):
        """测试没有API密钥时抛出错误"""
        mock_getenv.return_value = None
        
        from src.ai.llm_client import LLMClient
        
        with pytest.raises(ValueError, match="NVIDIA_API_KEY is required"):
            LLMClient()
    
    @patch('src.ai.llm_client.requests.Session.post')
    @patch('src.ai.llm_client.os.getenv')
    def test_simple_chat(self, mock_getenv, mock_post):
        """测试简单聊天功能"""
        mock_getenv.return_value = "test_api_key"
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{
                "message": {"content": "测试响应"},
                "finish_reason": "stop"
            }],
            "model": "test_model",
            "usage": {"total_tokens": 100}
        }
        mock_post.return_value = mock_response
        
        from src.ai.llm_client import LLMClient
        client = LLMClient()
        
        with patch.object(client.session, 'post', return_value=mock_response):
            result = client.simple_chat("测试消息")
        
        assert result == "测试响应"


class TestNewsScraper:
    """新闻爬取测试"""
    
    @patch('src.core.news_scraper.requests.get')
    def test_get_baidu_hot(self, mock_get):
        """测试获取百度热搜"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": {
                "cards": [{
                    "content": [
                        {"desc": "测试热点1", "hotScore": "10000"},
                        {"desc": "测试热点2", "hotScore": "9000"}
                    ]
                }]
            }
        }
        mock_get.return_value = mock_response
        
        from src.core.news_scraper import NewsScraper
        scraper = NewsScraper()
        
        result = scraper.get_baidu_hot()
        
        assert isinstance(result, list)
    
    @patch('src.core.news_scraper.requests.get')
    def test_get_zhihu_hot(self, mock_get):
        """测试获取知乎热榜"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": [
                {"target": {"title": "测试问题1", "excerpt": "描述1"}},
                {"target": {"title": "测试问题2", "excerpt": "描述2"}}
            ]
        }
        mock_get.return_value = mock_response
        
        from src.core.news_scraper import NewsScraper
        scraper = NewsScraper()
        
        result = scraper.get_zhihu_hot()
        
        assert isinstance(result, list)


class TestWeChatPublisher:
    """微信公众号发布测试"""
    
    @patch('src.core.publisher.requests.get')
    @patch('src.config.settings.settings')
    def test_get_access_token(self, mock_settings, mock_get):
        """测试获取access_token"""
        mock_settings.WECHAT_APP_ID = "test_app_id"
        mock_settings.WECHAT_APP_SECRET = "test_secret"
        mock_settings.WECHAT_PROXY = None
        
        mock_response = Mock()
        mock_response.json.return_value = {
            "access_token": "test_token_123",
            "expires_in": 7200
        }
        mock_get.return_value = mock_response
        
        from src.core.publisher import WeChatPublisher
        publisher = WeChatPublisher()
        
        token = publisher.get_access_token()
        
        assert token == "test_token_123"
    
    @patch('src.core.publisher.requests.get')
    @patch('src.config.settings.settings')
    def test_get_access_token_failure(self, mock_settings, mock_get):
        """测试获取access_token失败"""
        mock_settings.WECHAT_APP_ID = "test_app_id"
        mock_settings.WECHAT_APP_SECRET = "test_secret"
        mock_settings.WECHAT_PROXY = None
        
        mock_response = Mock()
        mock_response.json.return_value = {
            "errcode": 40001,
            "errmsg": "invalid credential"
        }
        mock_get.return_value = mock_response
        
        from src.core.publisher import WeChatPublisher
        publisher = WeChatPublisher()
        
        with pytest.raises(Exception):
            publisher.get_access_token()


class TestStyleRenderer:
    """样式渲染测试"""
    
    def test_render_basic_markdown(self):
        """测试基本Markdown渲染"""
        from src.core.style_renderer import StyleRenderer
        
        markdown_text = "# 标题\n\n这是正文内容。"
        html = StyleRenderer.render(markdown_text)
        
        assert "<h1" in html or "<strong>" in html
        assert "正文内容" in html
    
    def test_render_with_code_block(self):
        """测试代码块渲染"""
        from src.core.style_renderer import StyleRenderer
        
        markdown_text = "```python\nprint('hello')\n```"
        html = StyleRenderer.render(markdown_text)
        
        assert "print" in html
    
    def test_render_with_image(self):
        """测试图片渲染"""
        from src.core.style_renderer import StyleRenderer
        
        markdown_text = "![图片](http://example.com/image.png)"
        html = StyleRenderer.render(markdown_text)
        
        assert "<img" in html or "image.png" in html


class TestErrorHandler:
    """错误处理测试"""
    
    def test_app_error_creation(self):
        """测试应用错误创建"""
        from src.utils.error_handler import AppError
        
        error = AppError("测试错误", error_code="TEST_ERROR", details={"key": "value"})
        
        assert error.message == "测试错误"
        assert error.error_code == "TEST_ERROR"
        assert error.details == {"key": "value"}
    
    def test_app_error_to_dict(self):
        """测试错误转换为字典"""
        from src.utils.error_handler import AppError
        
        error = AppError("测试错误", error_code="TEST_ERROR")
        result = error.to_dict()
        
        assert result["error"] is True
        assert result["error_code"] == "TEST_ERROR"
        assert result["message"] == "测试错误"
    
    def test_api_error(self):
        """测试API错误"""
        from src.utils.error_handler import APIError
        
        error = APIError("API调用失败", api_name="NVIDIA", status_code=500)
        
        assert error.error_code == "API_ERROR"
        assert error.details["api_name"] == "NVIDIA"
        assert error.details["status_code"] == 500
    
    def test_config_error(self):
        """测试配置错误"""
        from src.utils.error_handler import ConfigError
        
        error = ConfigError("配置缺失", config_key="NVIDIA_API_KEY")
        
        assert error.error_code == "CONFIG_ERROR"
        assert error.details["config_key"] == "NVIDIA_API_KEY"


class TestSettings:
    """配置测试"""
    
    def test_settings_defaults(self):
        """测试默认配置"""
        from src.config.settings import settings
        
        assert hasattr(settings, 'DATA_DIR')
        assert hasattr(settings, 'LOG_DIR')
        assert hasattr(settings, 'DEFAULT_MODEL')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
