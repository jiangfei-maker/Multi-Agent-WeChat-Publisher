#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试微博热搜API - 查看原始响应"""

import sys
import os
import io
import requests

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

url = "https://m.weibo.cn/api/container/getIndex?containerid=106003type%3D25%26t%3D3%26disable_hot%3D1%26filter_type%3Drealtimehot"

try:
    response = requests.get(url, headers=headers, timeout=10)
    
    with open("weibo_raw_response.txt", "w", encoding="utf-8") as f:
        f.write(f"Status Code: {response.status_code}\n")
        f.write(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}\n")
        f.write(f"\nResponse Text:\n")
        f.write(response.text[:5000])
    
    print("Raw response saved to weibo_raw_response.txt")
    print(f"Status Code: {response.status_code}")
    print(f"Content Length: {len(response.text)}")
        
except Exception as e:
    print(f"Error: {e}")
