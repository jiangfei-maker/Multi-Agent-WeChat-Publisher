#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试NVIDIA API响应"""

import sys
import os
import io
import json
import requests

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("NVIDIA_API_KEY")
url = "https://integrate.api.nvidia.com/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "z-ai/glm4.7",
    "messages": [{"role": "user", "content": "请回复: 测试成功"}],
    "max_tokens": 50,
    "temperature": 0.1
}

print("测试NVIDIA API...")
print(f"URL: {url}")
print(f"Model: {payload['model']}")
print()

try:
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    print(f"Status Code: {response.status_code}")
    print()
    
    if response.status_code == 200:
        result = response.json()
        print("Response JSON:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("Error Response:")
        print(response.text)
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
