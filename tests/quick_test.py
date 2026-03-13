#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""快速测试 - 验证 Ollama 连接"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import requests
import json

def test_ollama_direct():
    """直接测试 Ollama API"""
    print("测试 Ollama API 直接调用...")
    
    url = "http://localhost:11434/api/chat"
    payload = {
        "model": "deepseek-r1:1.5b",
        "messages": [
            {"role": "user", "content": "你好"}
        ],
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        content = result.get("message", {}).get("content", "")
        print(f"✅ 响应: {content[:200]}...")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_llm_client():
    """测试 LLM 客户端"""
    print("\n测试 LLM 客户端...")
    
    from src.ai.llm_client import LLMClient
    
    try:
        client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
        print(f"后端: {client.get_backend()}")
        
        response = client.simple_chat("请用一句话回答：1+1等于几？")
        print(f"✅ 响应: {response}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*50)
    print("Ollama 快速测试")
    print("="*50)
    
    test_ollama_direct()
    test_llm_client()
