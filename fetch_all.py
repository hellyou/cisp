#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
预抓取综合题库所有题目，保存为 exam_data.json，
供刷题 Web 页面离线使用。

反爬虫防护措施：
- 随机延迟 1.5~4.5 秒（模拟人类浏览间隔）
- User-Agent 轮换
- 请求带 Referer 和 X-Requested-With
- 每 20 题长休息 8~15 秒（模拟翻页/思考）
- 失败自动重试 2 次
- 断点续传
"""

import requests
import base64
import urllib.parse
import json
import re
import time
import random
import sys
import io
import os

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

OUTPUT_FILE = "exam_data.json"
TEMP_FILE = "exam_data_temp.json"  # 断点续传临时文件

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

# ===== 反爬虫配置 =====
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:135.0) Gecko/20100101 Firefox/135.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
]

# 解析 Cookie
cookies = {}
for item in COOKIE_STR.split("; "):
    if "=" in item:
        key, value = item.split("=", 1)
        cookies[key] = value

def random_delay(base_min=1.5, base_max=4.5):
    """随机延迟，模拟人类操作间隔"""
    delay = random.uniform(base_min, base_max)
    time.sleep(delay)
    return delay


def long_rest():
    """每 N 题后长休息"""
    delay = random.uniform(8, 15)
    print(f"  ... 休息 {delay:.1f} 秒 ...")
    time.sleep(delay)


def get_random_headers():
    """带随机 User-Agent 的请求头"""
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": random.choice([
            "zh-CN,zh;q=0.9,en;q=0.8",
            "zh-CN,zh;q=0.9",
            "zh-CN,zh;q=0.9,en;q=0.8,zh-TW;q=0.7",
        ]),
        "Accept-Encoding": "gzip, deflate, br",
        "Referer": "https://exam.zpedu.com/pc/course35/practive/",
    }


def get_qids_and_token():
    """从综合题库页面获取所有 qid 和 _token"""
    print("正在获取题库页面 ...", end=" ", flush=True)
    url = "https://exam.zpedu.com/pc/course35/practive/"
    resp = requests.get(
        url,
        headers={
            **get_random_headers(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
        cookies=cookies,
        timeout=30,
    )
    resp.raise_for_status()
    html = resp.text

    if "login" in html.lower() and len(html) < 500:
        print("\n[错误] 被重定向到登录页，Cookie 已过期！")
        print("请重新从浏览器复制 Cookie 到脚本中。")
        sys.exit(1)

    tok = re.search(r'id="_token"[^>]*>([^<]+)<', html)
    if not tok:
        raise ValueError("未找到 _token")
    token = tok.group(1).strip()

    options = re.findall(r'<li\s+option="([^"]+)"', html)
    qids = []
    seen = set()
    for opt in options:
        parts = opt.split('-')
        qid = parts[2]
        if qid not in seen:
            seen.add(qid)
            qids.append(int(qid))

    print(f"OK，共 {len(qids)} 道题目")
    print(f"  Token: {token[:30]}...")
    print(f"  QID 范围: {qids[0]} ~ {qids[-1]}")
    return qids, token


def fetch_question(qid, token, session, retry=2):
    """抓取单题数据，失败自动重试"""
    last_err = None
    for attempt in range(1, retry + 2):
        try:
            resp = session.get(
                "https://exam.zpedu.com/exam/get_question",
                params={"qid": qid, "type": "3", "_token": token},
                headers={
                    **get_random_headers(),
                    "X-Requested-With": "XMLHttpRequest",
                    "Accept": "*/*",
                },
                timeout=30,
            )
            resp.raise_for_status()
            raw = resp.text

            if "login" in raw.lower() and len(raw) < 500:
                if attempt <= retry:
                    print(f"\n    [重试 {attempt}/{retry}] session 过期，等待后重试...")
                    time.sleep(random.uniform(5, 10))
                    continue
                return None

            decoded_bytes = base64.b64decode(raw)
            url_decoded = urllib.parse.unquote(decoded_bytes.decode("utf-8"))
            data = json.loads(url_decoded)

            return {
                "id": data.get("id", qid),
                "type": data.get("type", 1),
                "question": data.get("question", ""),
                "options": data.get("option", []),
                "answer": data.get("answer", ""),
                "analysis": data.get("analysis", ""),
                "score": data.get("score", 0),
            }

        except requests.exceptions.ConnectionError as e:
            last_err = f"连接错误: {e}"
            if attempt <= retry:
                wait = random.uniform(3, 8)
                print(f"\n    [重试 {attempt}/{retry}] 连接异常，等待 {wait:.1f}s...")
                time.sleep(wait)
        except requests.exceptions.Timeout as e:
            last_err = f"超时: {e}"
            if attempt <= retry:
                wait = random.uniform(2, 5)
                print(f"\n    [重试 {attempt}/{retry}] 超时，等待 {wait:.1f}s...")
                time.sleep(wait)
        except Exception as e:
            last_err = str(e)
            if attempt <= retry:
                print(f"\n    [重试 {attempt}/{retry}] {e}")
                time.sleep(random.uniform(1, 3))

    print(f"    [失败] 已耗尽重试次数: {last_err}")
    return None


def main():
    print("=" * 55)
    print("  综合题库预抓取工具（含反爬虫防护）")
    print("=" * 55)

    session = requests.Session()
    session.cookies.update(cookies)

    # 设置自动重试适配器
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    retry_strategy = Retry(total=1, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)

    # 获取 qid 列表
    qids, token = get_qids_and_token()
    total = len(qids)
    print()

    # 断点续传：如果已有临时文件，跳过已抓取的
    already_fetched = set()
    if os.path.exists(TEMP_FILE):
        try:
            with open(TEMP_FILE, "r", encoding="utf-8") as f:
                temp_data = json.load(f)
            for q in temp_data.get("questions", []):
                already_fetched.add(q["id"])
            print(f"发现临时文件，已有 {len(already_fetched)} 题，继续抓取剩余题目")
        except:
            pass

    questions = []
    # 加载已有数据
    if already_fetched:
        with open(TEMP_FILE, "r", encoding="utf-8") as f:
            temp_data = json.load(f)
        questions = temp_data["questions"]

    success = len(already_fetched)
    fail_list = []

    for i, qid in enumerate(qids, start=1):
        if qid in already_fetched:
            print(f"[{i}/{total}] qid={qid} ... 跳过（已有）", flush=True)
            continue

        print(f"[{i}/{total}] qid={qid} ...", end=" ", flush=True)

        # 抓取前随机延迟（模拟人类阅读时间）
        delay = random_delay(1.5, 4.5)
        print(f"(等待 {delay:.1f}s)", end=" ", flush=True)

        q = fetch_question(qid, token, session)
        if q:
            questions.append(q)
            success += 1
            print("OK")
        else:
            fail_list.append(qid)
            print("FAIL")

        # 每 20 题长休息
        if success % 20 == 0 and i < total:
            print(f"  --- 已抓 {success} 题，长休整 ---")
            long_rest()

        # 每 50 题自动保存临时文件
        if success % 50 == 0:
            temp_out = {
                "total": len(questions),
                "questions": questions,
            }
            with open(TEMP_FILE, "w", encoding="utf-8") as f:
                json.dump(temp_out, f, ensure_ascii=False, indent=2)
            print(f"  [自动保存] 已保存 {len(questions)} 题到临时文件")

    # 保存最终 JSON
    output = {
        "total": len(questions),
        "questions": questions,
    }
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    # 清理临时文件
    if os.path.exists(TEMP_FILE):
        os.remove(TEMP_FILE)

    file_size = os.path.getsize(OUTPUT_FILE) / 1024 / 1024

    print(f"\n{'='*55}")
    print(f"  完成！")
    print(f"  成功: {success}/{total} 题")
    if fail_list:
        print(f"  失败: {len(fail_list)} 题")
        print(f"  失败 qid: {fail_list[:20]}{'...' if len(fail_list) > 20 else ''}")
    print(f"  保存至: {OUTPUT_FILE}")
    print(f"  文件大小: {file_size:.1f} MB")
    print(f"  总耗时: 约 {success * 3:.0f} 秒 (~{success * 3 // 60} 分钟)")
    print("=" * 55)


if __name__ == "__main__":
    main()
