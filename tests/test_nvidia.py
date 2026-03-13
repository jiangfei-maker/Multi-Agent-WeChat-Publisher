#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试 NVIDIA NIM API 连接
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from dotenv import load_dotenv
load_dotenv()

import requests
import json

def test_nvidia_direct():
    """直接测试 NVIDIA API"""
    print("="*60)
    print("测试 NVIDIA NIM API 直接调用")
    print("="*60)
    
    api_key = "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"
    url = "https://integrate.api.nvidia.com/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "meta/llama-3.3-70b-instruct",
        "messages": [
            {"role": "user", "content": "Hello, please respond with 'NVIDIA API works!'"}
        ],
        "max_tokens": 50,
        "temperature": 0.1
    }
    
    try:
        print(f"请求URL: {url}")
        print(f"模型: {payload['model']}")
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            print(f"[OK] 响应: {content}")
            return True
        else:
            print(f"[FAIL] 状态码: {response.status_code}")
            print(f"[FAIL] 响应: {response.text}")
            return False
    except Exception as e:
        print(f"[FAIL] 错误: {e}")
        return False

def test_llm_client_nvidia():
    """测试 LLM 客户端 NVIDIA 后端"""
    print("\n" + "="*60)
    print("测试 LLM 客户端 - NVIDIA 后端")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    
    try:
        client = LLMClient(backend="nvidia", model="glm-4-7-flash")
        print(f"[OK] 后端: {client.backend}")
        print(f"[OK] 模型: {client.model}")
        
        response = client.simple_chat("Hello, please respond with 'API test successful!'")
        print(f"[OK] 响应: {response[:200]}...")
        return True
    except Exception as e:
        print(f"[FAIL] 错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_available_models():
    """测试可用模型"""
    print("\n" + "="*60)
    print("测试 NVIDIA 可用模型")
    print("="*60)
    
    from src.ai.llm_client import LLMClient
    
    try:
        client = LLMClient(backend="nvidia")
        models = client.list_models()
        print(f"[OK] 可用模型: {models}")
        return True
    except Exception as e:
        print(f"[FAIL] 错误: {e}")
        return False

if __name__ == "__main__":
    print("""
================================================================
        NVIDIA NIM API 连接测试
================================================================
    """)
    
    results = []
    results.append(("直接API调用", test_nvidia_direct()))
    results.append(("LLM客户端", test_llm_client_nvidia()))
    results.append(("模型列表", test_available_models()))
    
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    for name, passed in results:
        status = "[OK]" if passed else "[FAIL]"
        print(f"  {name}: {status}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    print(f"\n总计: {passed}/{total} 通过")
