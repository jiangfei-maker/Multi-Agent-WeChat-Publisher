#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""诊断测试"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import requests
import json
import logging

logging.basicConfig(level=logging.DEBUG)

print("步骤1: 直接测试 Ollama API...")
url = "http://localhost:11434/api/chat"
payload = {
    "model": "deepseek-r1:1.5b",
    "messages": [{"role": "user", "content": "1+1=?"}],
    "stream": False
}

try:
    resp = requests.post(url, json=payload, timeout=30)
    print(f"状态码: {resp.status_code}")
    result = resp.json()
    print(f"响应: {result.get('message', {}).get('content', '')[:100]}")
except Exception as e:
    print(f"失败: {e}")

print("\n步骤2: 测试 LLM 客户端初始化...")
from src.ai.llm_client import LLMClient

try:
    client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
    print(f"后端: {client.backend}")
    print(f"模型: {client.model}")
    print(f"API Base: {client.api_base}")
except Exception as e:
    print(f"初始化失败: {e}")
    import traceback
    traceback.print_exc()

print("\n步骤3: 测试 simple_chat...")
try:
    response = client.simple_chat("1+1等于几？只需要回答数字")
    print(f"响应: {response}")
except Exception as e:
    print(f"调用失败: {e}")
    import traceback
    traceback.print_exc()
