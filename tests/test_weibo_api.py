#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试微博热搜API"""

import sys
import os
import io
import json
import requests

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

url = "https://m.weibo.cn/api/container/getIndex?containerid=106003type%3D25%26t%3D3%26disable_hot%3D1%26filter_type%3Drealtimehot"

result_data = {
    "url": url,
    "status_code": None,
    "response": None,
    "error": None
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    result_data["status_code"] = response.status_code
    
    if response.status_code == 200:
        result_data["response"] = response.json()
    else:
        result_data["response"] = response.text
        
except Exception as e:
    result_data["error"] = str(e)

with open("weibo_test_result.json", "w", encoding="utf-8") as f:
    json.dump(result_data, f, indent=2, ensure_ascii=False)

print("Result saved to weibo_test_result.json")
