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

result_data = {
    "url": url,
    "model": payload['model'],
    "status_code": None,
    "response": None,
    "error": None
}

try:
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    result_data["status_code"] = response.status_code
    
    if response.status_code == 200:
        result_data["response"] = response.json()
    else:
        result_data["response"] = response.text
        
except Exception as e:
    result_data["error"] = str(e)

with open("nvidia_test_result.json", "w", encoding="utf-8") as f:
    json.dump(result_data, f, indent=2, ensure_ascii=False)

print("Result saved to nvidia_test_result.json")
