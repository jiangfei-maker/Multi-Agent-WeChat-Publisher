import os
import json
import time
import logging
import requests
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

@dataclass
class LLMResponse:
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str

class LLMClient:
    """
    Generic LLM Client supporting OpenAI-compatible APIs.
    Works with:
    - NVIDIA NIM
    - DeepSeek
    - ZhipuAI (GLM)
    - Moonshot (Kimi)
    - Qwen (DashScope)
    - Local LLMs (vLLM, Ollama)
    """
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        # Prioritize arguments, then env vars, then defaults
        self.api_key = api_key or os.getenv("AI_API_KEY") or os.getenv("NVIDIA_API_KEY")
        self.base_url = base_url or os.getenv("AI_BASE_URL", "https://integrate.api.nvidia.com/v1")
        self.model = model or os.getenv("AI_MODEL_NAME", "glm-4-7-flash")
        
        if not self.api_key:
            logger.warning("AI_API_KEY not found. Please set it in .env file.")
        
        # Ensure base_url doesn't end with slash
        self.base_url = self.base_url.rstrip("/")
        
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
        
        self.max_retries = 3
        self.retry_delay = 2
        
    def _make_request(self, messages: List[Dict], model: Optional[str] = None, 
                      temperature: float = 0.7, max_tokens: int = 4096,
                      stream: bool = False) -> Dict:
        model_name = model or self.model
            
        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        
        url = f"{self.base_url}/chat/completions"
        
        for attempt in range(self.max_retries):
            try:
                response = self.session.post(url, json=payload, timeout=180)
                
                if response.status_code != 200:
                    logger.error(f"API Error: {response.status_code} - {response.text}")
                
                response.raise_for_status()
                return response.json()
            except requests.exceptions.HTTPError as e:
                if response.status_code == 429:
                    wait_time = self.retry_delay * (attempt + 1) * 2
                    logger.warning(f"Rate limited, waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                elif response.status_code == 401:
                    raise ValueError(f"Invalid API Key for {self.base_url}")
                else:
                    logger.error(f"HTTP Error: {e}")
                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay)
                        continue
                    raise
            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout, attempt {attempt + 1}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                raise
                
        raise Exception("Max retries exceeded")
    
    def chat(self, messages: List[Dict], model: Optional[str] = None,
             temperature: float = 0.7, max_tokens: int = 4096) -> LLMResponse:
        """
        Send a chat completion request to the LLM.
        """
        try:
            result = self._make_request(messages, model, temperature, max_tokens)
            
            if "choices" not in result or not result["choices"]:
                raise ValueError(f"Invalid API response: {result}")
                
            choice = result["choices"][0]
            message = choice.get("message", {})
            
            content = message.get("content")
            # Fallback for reasoning models (like DeepSeek R1) that might put thought chain in reasoning_content
            if content is None:
                content = message.get("reasoning_content", "")
            
            usage = result.get("usage", {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
            
            return LLMResponse(
                content=content or "",
                model=result.get("model", model or self.model),
                usage=usage,
                finish_reason=choice.get("finish_reason", "stop")
            )
        except Exception as e:
            logger.error(f"Chat completion failed: {e}")
            # Return a fallback/error response structure instead of crashing
            return LLMResponse(
                content=f"Error generating response: {str(e)}",
                model=model or self.model,
                usage={},
                finish_reason="error"
            )
