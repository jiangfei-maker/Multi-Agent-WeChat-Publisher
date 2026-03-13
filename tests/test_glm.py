#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试 NVIDIA GLM4.7 API 连接
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.ai.llm_client import LLMClient

def main():
    print("="*60)
    print("测试 NVIDIA GLM4.7 API")
    print("="*60)
    
    try:
        client = LLMClient()
        print(f"[OK] 模型: {client.get_model()}")
        
        print("\n发送测试消息...")
        response = client.simple_chat("你好，请用一句话介绍你自己。")
        print(f"[OK] 响应: {response[:200]}...")
        
        print("\n测试 JSON 解析...")
        result = client.analyze_json("请输出一个包含name和age字段的JSON对象")
        print(f"[OK] JSON结果: {result}")
        
        print("\n" + "="*60)
        print("[OK] 所有测试通过！")
        print("="*60)
        
    except Exception as e:
        print(f"[FAIL] 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
