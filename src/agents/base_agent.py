import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

class AgentStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

@dataclass
class AgentResult:
    success: bool
    data: Any
    message: str = ""
    error: Optional[str] = None
    metadata: Dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

class BaseAgent(ABC):
    def __init__(self, name: str, llm_client=None):
        self.name = name
        self.llm_client = llm_client
        self.status = AgentStatus.IDLE
        self.last_result: Optional[AgentResult] = None
        
    @abstractmethod
    def execute(self, *args, **kwargs) -> AgentResult:
        pass
    
    def run(self, *args, **kwargs) -> AgentResult:
        self.status = AgentStatus.RUNNING
        logger.info(f"[{self.name}] 开始执行任务...")
        
        try:
            result = self.execute(*args, **kwargs)
            self.status = AgentStatus.SUCCESS if result.success else AgentStatus.FAILED
            self.last_result = result
            
            if result.success:
                logger.info(f"[{self.name}] 任务执行成功")
            else:
                logger.warning(f"[{self.name}] 任务执行失败: {result.message}")
                
            return result
            
        except Exception as e:
            self.status = AgentStatus.FAILED
            error_msg = str(e)
            logger.error(f"[{self.name}] 任务执行异常: {error_msg}")
            
            self.last_result = AgentResult(
                success=False,
                data=None,
                message="任务执行异常",
                error=error_msg
            )
            return self.last_result
    
    def get_status(self) -> Dict:
        return {
            "name": self.name,
            "status": self.status.value,
            "last_result": self.last_result.__dict__ if self.last_result else None
        }
    
    def reset(self):
        self.status = AgentStatus.IDLE
        self.last_result = None
        logger.info(f"[{self.name}] 状态已重置")
