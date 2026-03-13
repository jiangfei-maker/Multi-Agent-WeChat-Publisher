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
    NVIDIA_API_BASE = "https://integrate.api.nvidia.com/v1"
    DEFAULT_MODEL = "z-ai/glm4.7"
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.getenv("NVIDIA_API_KEY")
        if not self.api_key:
            raise ValueError("NVIDIA_API_KEY is required. Please set it in .env file.")
        
        self.model = model or self.DEFAULT_MODEL
        self.api_base = self.NVIDIA_API_BASE
        
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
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
        
        url = f"{self.api_base}/chat/completions"
        
        for attempt in range(self.max_retries):
            try:
                response = self.session.post(url, json=payload, timeout=180)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.HTTPError as e:
                if response.status_code == 429:
                    wait_time = self.retry_delay * (attempt + 1) * 2
                    logger.warning(f"Rate limited, waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                elif response.status_code == 401:
                    raise ValueError("Invalid API Key")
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
        result = self._make_request(messages, model, temperature, max_tokens)
        choice = result["choices"][0]
        message = choice["message"]
        
        content = message.get("content")
        if content is None:
            content = message.get("reasoning_content", "")
        
        return LLMResponse(
            content=content or "",
            model=result.get("model", self.model),
            usage=result.get("usage", {}),
            finish_reason=choice.get("finish_reason", "")
        )
    
    def simple_chat(self, prompt: str, system_prompt: Optional[str] = None,
                    model: Optional[str] = None, temperature: float = 0.7,
                    max_tokens: int = 4096) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self.chat(messages, model, temperature, max_tokens)
        return response.content
    
    def chat_with_context(self, prompt: str, context: str, 
                          system_prompt: Optional[str] = None,
                          model: Optional[str] = None) -> str:
        full_prompt = f"参考资料：\n{context}\n\n问题：{prompt}"
        return self.simple_chat(full_prompt, system_prompt, model)
    
    def analyze_json(self, prompt: str, system_prompt: Optional[str] = None,
                     model: Optional[str] = None, max_tokens: Optional[int] = None) -> Dict:
        json_prompt = f"{prompt}\n\n请确保输出有效的JSON格式，只输出JSON，不要有其他内容。"
        response = self.simple_chat(json_prompt, system_prompt, model, temperature=0.3, max_tokens=max_tokens)
        
        try:
            json_match = response.strip()
            
            if "```json" in json_match:
                json_match = json_match.split("```json")[1].split("```")[0]
            elif "```" in json_match:
                parts = json_match.split("```")
                if len(parts) >= 2:
                    json_match = parts[1]
                    if json_match.startswith("json"):
                        json_match = json_match[4:]
            
            json_match = json_match.strip()
            
            import re
            json_match = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', json_match)
            
            json_objects = re.findall(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', json_match, re.DOTALL)
            if json_objects:
                json_match = json_objects[0]
            else:
                start = json_match.find('{')
                end = json_match.rfind('}') + 1
                if start != -1 and end > start:
                    json_match = json_match[start:end]
            
            return json.loads(json_match)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON response: {e}")
            logger.debug(f"Raw response: {response[:500]}")
            return {"raw_response": response, "parse_error": True}
    
    def set_model(self, model: str):
        self.model = model
        logger.info(f"Model set to: {model}")
    
    def get_model(self) -> str:
        return self.model
