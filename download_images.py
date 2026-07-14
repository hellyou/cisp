#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
下载题库中的图片到本地，并更新 exam_data.json 中的图片路径。
"""

import json
import re
import os
import requests
import time
import random
import sys
import io

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

IMG_DIR = "images"
JSON_FILE = "exam_data.json"

# 从浏览器复制的 Cookie（用于下载图片）
COOKIE_STR = (
    "Hm_lvt_3996e407c6a6a9f9491aaa84e90c6979=1782464175,1782780991,1783990539; "
    "HMACCOUNT=4409B0F1FAD995F7; "
    "exam_nowid=eyJpdiI6ImVKTlwvTThkMmkyUE9wTnZwTFlPXC9DUT09IiwidmFsdWUiOiIyNXJDK0FzR2V0dlwvZkhGVWZcLys3aUE9PSIsIm1hYyI6IjQ4YjVjNmYxMTUwOWU5MWJiZjU3Yjg0MmI4ZjdjYjA2Mjc3NjBiMjA5ZmE2ZTRiYzIyMDFhYTk5NGI3NjU0NzYifQ%3D%3D; "
    "Hm_lpvt_3996e407c6a6a9f9491aaa84e90c6979=1783990553; "
    "XSRF-TOKEN=eyJpdiI6ImRvN0dIMjZMYlp4WGFjNnNcL1lhNHpnPT0iLCJ2YWx1ZSI6IjFMZjRNdExLd1VUUnVCMlp0bWpNZUdIMTdyTm5haENJS0hITUROOHljekpFSnR3bDY0S3hSSTFNQjNMMDJ3QzciLCJtYWMiOiJkMWJlZDIwYWVmMmEyZmUxNGQxZGFjZDNhN2MzZDRlNGI0OGM0YzQ2Njk1NDNiOTNlMDRiZGY5NTRmYjE5ODUxIn0%3D; "
    "laravel_session=eyJpdiI6Ik9GSG5MTkw1NW9LdjluMmFKRlNGSXc9PSIsInZhbHVlIjoiV1l2WndNREgwUGl1R0RtSkpocDE4VlJaNlpqbGhVSEQ5d2FvWURCdE1JdEZ3M1ZcL3lKbjJhdmVncE53c2Z2XC9lIiwibWFjIjoiNjhiNDcyY2ExZWRjMzQxZWRmZjNmNmEyMjU5Mjg4ZDk1ZTQyMjA3YTg5OTQ0NGQxMTAwOWY3YjUyNGVhMTAyNCJ9; "
    "exam_uid=eyJpdiI6IlYycjI5YWZTa0NtTkdHeDdJeVkwd2c9PSIsInZhbHVlIjoiVGJJMzBQeCtsVXBWcm0xSWZjSkdRQT09IiwibWFjIjoiOWM1NWE2ZjFiNDQxMGI3NmVlNmViMjk2YmIyYjM5OGU4OWZiOWFjZDFlZDAwY2RhZjEzODViYzU3ZDA1ZmFjZiJ9; "
    "exam_userroleid=eyJpdiI6IjBmOU1kZnBvY0FIMkNGd3d0OXBCNXc9PSIsInZhbHVlIjoiVE5QdUNEenp3ZVwvandMQjZzM3Vhb2c9PSIsIm1hYyI6IjcxYTViMWE3N2E5NjBkZDg4N2JkM2Q0ZGMxZTk5MmNhM2E4YjQ2YzQxNTFlYWQ5Mzc4ZjQzNmQ5M2IyYjUzNDcifQ%3D%3D; "
    "exam_username=eyJpdiI6IlY2YjFOcWlpUmJndG9xYVBWc2tDYVE9PSIsInZhbHVlIjoiSzJkbDRcL1JpUkUxdlwvMSt0TmRtT2xBPT0iLCJtYWMiOiI0NWNhOWIzZWNjMmMzZWE4YjlhZGYwNzEwZjNmMTBjMzAxZWM1YjM5OGMwMGUwYTRiZmFkMGFkYjFmNTc4NTIyIn0%3D"
)

cookies = {}
for item in COOKIE_STR.split("; "):
    if "=" in item:
        key, value = item.split("=", 1)
        cookies[key] = value

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

os.makedirs(IMG_DIR, exist_ok=True)

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

questions = data["questions"]

# 收集所有图片 URL -> 本地文件名映射
url_to_local = {}
all_urls = set()
for q in questions:
    for field in ["question", "analysis"]:
        text = q.get(field, "") or ""
        for m in re.finditer(r'<img[^>]+src=["\']([^"\']+)["\']', text):
            all_urls.add(m.group(1))

print(f"共 {len(all_urls)} 张图片需要下载")
print()

# 下载每张图片
session = requests.Session()
session.cookies.update(cookies)

downloaded = 0
for url in sorted(all_urls):
    # 提取文件名
    basename = url.rstrip("/").split("/")[-1]
    # 避免文件名冲突，用 URL 路径结构
    path_parts = url.replace("https://", "").replace("http://", "").split("/")
    # 取 uploads/ 之后的路径作为子目录结构
    try:
        idx = path_parts.index("uploads")
        rel_parts = path_parts[idx:]
    except ValueError:
        rel_parts = path_parts[-2:]
    local_rel = "/".join(rel_parts)
    local_path = os.path.join(IMG_DIR, local_rel)

    # 创建子目录
    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:
        print(f"  [{downloaded+1}/{len(all_urls)}] 跳过(已存在): {local_rel}")
        url_to_local[url] = f"{IMG_DIR}/{local_rel}"
        downloaded += 1
        continue

    # 下载
    try:
        resp = session.get(url, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        with open(local_path, "wb") as f:
            f.write(resp.content)
        url_to_local[url] = f"{IMG_DIR}/{local_rel}"
        downloaded += 1
        print(f"  [{downloaded}/{len(all_urls)}] ✓ {local_rel}")
    except Exception as e:
        print(f"  [{downloaded+1}/{len(all_urls)}] ✗ {url}: {e}")
        # 保留在线 URL 作为 fallback
        url_to_local[url] = url

    time.sleep(random.uniform(0.3, 0.8))

# 更新 JSON 中的图片路径
print(f"\n正在更新 {JSON_FILE} 中的图片路径...")
replace_count = 0
for q in questions:
    for field in ["question", "analysis"]:
        text = q.get(field, "") or ""
        new_text = text
        for online_url, local_path in url_to_local.items():
            if online_url in new_text:
                # 对于 GitHub Pages，使用相对路径
                new_text = new_text.replace(f'src="{online_url}"', f'src="{local_path}"')
        if new_text != text:
            q[field] = new_text
            replace_count += 1

with open(JSON_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"更新完成，共替换 {replace_count} 处图片引用")
print(f"图片保存在 {IMG_DIR}/ 目录下")

# 生成文件大小
total_size = sum(os.path.getsize(os.path.join(dirpath, f))
                 for dirpath, _, files in os.walk(IMG_DIR) for f in files)
print(f"图片总大小: {total_size / 1024:.0f} KB")
