#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简单测试 - 验证 Ollama 连接"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import requests

print("="*50)
print("Ollama 连接测试")
print("="*50)

# 测试1: 直接调用
print("\n[测试1] 直接调用 Ollama API...")
url = "http://localhost:11434/api/chat"
payload = {
    "model": "deepseek-r1:1.5b",
    "messages": [{"role": "user", "content": "1+1=?"}],
    "stream": False
}

try:
    resp = requests.post(url, json=payload, timeout=60)
    result = resp.json()
    content = result.get("message", {}).get("content", "")
    print(f"✅ 成功: {content[:100]}")
except Exception as e:
    print(f"❌ 失败: {e}")
    sys.exit(1)

# 测试2: LLM客户端
print("\n[测试2] LLM 客户端...")
from src.ai.llm_client import LLMClient

try:
    client = LLMClient(backend="ollama", model="deepseek-r1:1.5b")
    print(f"✅ 初始化成功 - 后端: {client.backend}, 模型: {client.model}")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    sys.exit(1)

# 测试3: 简单对话
print("\n[测试3] 简单对话...")
try:
    response = client.simple_chat("你好，请用一句话回答")
    print(f"✅ 响应: {response[:150]}...")
except Exception as e:
    print(f"❌ 对话失败: {e}")
    sys.exit(1)

print("\n" + "="*50)
print("✅ 所有测试通过！")
print("="*50)
