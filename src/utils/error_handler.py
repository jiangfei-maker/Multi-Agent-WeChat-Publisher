#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
日志和错误处理工具模块
"""

import os
import sys
import json
import logging
import traceback
import functools
from datetime import datetime
from typing import Optional, Callable, Any
from pathlib import Path


class AppLogger:
    """应用程序日志管理器"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, log_dir: str = "logs", log_level: int = logging.INFO):
        if self._initialized:
            return
            
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.log_level = log_level
        self.loggers = {}
        
        self._setup_root_logger()
        self._initialized = True
    
    def _setup_root_logger(self):
        """配置根日志记录器"""
        log_file = self.log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        file_handler.setLevel(self.log_level)
        
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.setLevel(self.log_level)
        
        root_logger = logging.getLogger()
        root_logger.setLevel(self.log_level)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)
    
    def get_logger(self, name: str) -> logging.Logger:
        """获取指定名称的日志记录器"""
        if name not in self.loggers:
            self.loggers[name] = logging.getLogger(name)
        return self.loggers[name]


class AppError(Exception):
    """应用程序基础异常类"""
    
    def __init__(self, message: str, error_code: Optional[str] = None, 
                 details: Optional[dict] = None):
        self.message = message
        self.error_code = error_code or "UNKNOWN_ERROR"
        self.details = details or {}
        self.timestamp = datetime.now().isoformat()
        super().__init__(self.message)
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "error": True,
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details,
            "timestamp": self.timestamp
        }


class APIError(AppError):
    """API调用错误"""
    
    def __init__(self, message: str, api_name: str = "Unknown", 
                 status_code: Optional[int] = None, response: Optional[str] = None):
        details = {
            "api_name": api_name,
            "status_code": status_code,
            "response": response[:500] if response else None
        }
        super().__init__(message, error_code="API_ERROR", details=details)


class ConfigError(AppError):
    """配置错误"""
    
    def __init__(self, message: str, config_key: Optional[str] = None):
        details = {"config_key": config_key} if config_key else {}
        super().__init__(message, error_code="CONFIG_ERROR", details=details)


class NetworkError(AppError):
    """网络错误"""
    
    def __init__(self, message: str, url: Optional[str] = None, 
                 timeout: Optional[int] = None):
        details = {"url": url, "timeout": timeout}
        super().__init__(message, error_code="NETWORK_ERROR", details=details)


class ContentError(AppError):
    """内容生成错误"""
    
    def __init__(self, message: str, content_type: Optional[str] = None):
        details = {"content_type": content_type}
        super().__init__(message, error_code="CONTENT_ERROR", details=details)


class PublishError(AppError):
    """发布错误"""
    
    def __init__(self, message: str, platform: str = "WeChat", 
                 draft_id: Optional[str] = None):
        details = {"platform": platform, "draft_id": draft_id}
        super().__init__(message, error_code="PUBLISH_ERROR", details=details)


def handle_errors(logger: Optional[logging.Logger] = None, 
                  reraise: bool = True, 
                  default_return: Any = None) -> Callable:
    """
    错误处理装饰器
    
    Args:
        logger: 日志记录器
        reraise: 是否重新抛出异常
        default_return: 发生异常时的默认返回值
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal logger
            if logger is None:
                logger = logging.getLogger(func.__module__)
            
            try:
                return func(*args, **kwargs)
            except AppError as e:
                logger.error(f"AppError in {func.__name__}: {e.message}", 
                           extra={"error_code": e.error_code, "details": e.details})
                if reraise:
                    raise
                return default_return
            except Exception as e:
                logger.error(f"Unexpected error in {func.__name__}: {str(e)}\n"
                           f"Traceback: {traceback.format_exc()}")
                if reraise:
                    raise
                return default_return
        return wrapper
    return decorator


def log_execution_time(logger: Optional[logging.Logger] = None) -> Callable:
    """执行时间记录装饰器"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal logger
            if logger is None:
                logger = logging.getLogger(func.__module__)
            
            start_time = datetime.now()
            result = func(*args, **kwargs)
            end_time = datetime.now()
            
            duration = (end_time - start_time).total_seconds()
            logger.info(f"{func.__name__} executed in {duration:.2f}s")
            
            return result
        return wrapper
    return decorator


class ErrorReporter:
    """错误报告器"""
    
    def __init__(self, report_dir: str = "logs"):
        self.report_dir = Path(report_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
    
    def report(self, error: Exception, context: Optional[dict] = None) -> str:
        """
        生成错误报告
        
        Returns:
            报告文件路径
        """
        report = {
            "timestamp": datetime.now().isoformat(),
            "error_type": type(error).__name__,
            "error_message": str(error),
            "traceback": traceback.format_exc(),
            "context": context or {}
        }
        
        if isinstance(error, AppError):
            report["error_code"] = error.error_code
            report["details"] = error.details
        
        report_file = self.report_dir / f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        self.logger.error(f"Error report saved to: {report_file}")
        return str(report_file)


def safe_execute(func: Callable, *args, default: Any = None, 
                 logger: Optional[logging.Logger] = None, **kwargs) -> Any:
    """
    安全执行函数
    
    Args:
        func: 要执行的函数
        default: 发生异常时的默认返回值
        logger: 日志记录器
    
    Returns:
        函数执行结果或默认值
    """
    if logger is None:
        logger = logging.getLogger(func.__module__)
    
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.error(f"Error in {func.__name__}: {e}")
        return default


app_logger = AppLogger()
