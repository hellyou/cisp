#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
抓取 exam.zpedu.com 题库题目，生成 Excel 表格。
从分析页面自动获取 qid 列表和 _token，无需手动配置。
支持题干/解析中的图片下载并嵌入 Excel 单元格。

用法：
    python fetch_exam.py  <analysis_url>

示例：
    python fetch_exam.py  https://exam.zpedu.com/pc/exam/analysis282316/all/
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
import tempfile
from openpyxl import Workbook
from openpyxl.styles import Alignment
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter
from typing import Optional

# 解决 Windows GBK 终端编码问题
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ========== 配置 ==========
OUTPUT_FILE = "exam_questions.xlsx"
IMAGE_ROW_HEIGHT = 220  # 有图片的行高度（像素）
NORMAL_ROW_HEIGHT = 60  # 普通行高度
IMAGE_MAX_WIDTH = 400   # 图片最大宽度（像素）

# ========== Cookie（从浏览器复制） ==========
COOKIE_STR = (
    "Hm_lvt_3996e407c6a6a9f9491aaa84e90c6979=1782464175,1782780991; "
    "HMACCOUNT=4409B0F1FAD995F7; "
    "vcode_num=eyJpdiI6IjFBYjNPUDU2XC9JeWFzTlM5cUwxdjBBPT0iLCJ2YWx1ZSI6IlIxM3p2OG1DU3huNHhRcUJcL003SkZBPT0iLCJtYWMiOiI5MGQ4ZDYxOTk4NWFkYTcwNDNlMTIwMzQ2NmNiOGFkYzI1Y2YzZWZmZTI4ZWZkNzU5NjgwMzUzMzM0ZWJjNzI1In0%3D; "
    "exam_nowid=eyJpdiI6IlVPenp0WGxWU1wvN3ltV3o0Y2o4MCt3PT0iLCJ2YWx1ZSI6ImNiVU5oMThNZnRuQ01tZnVxcFZsUHc9PSIsIm1hYyI6IjU3MTBiYjI5MDdjNmE3YmM3NTg0NzkzNGIzMjViMDFkYzU4Yjc2MGU2ZTgxZDEyYmY5ZDVmMDJmYmEwM2FmZjgifQ%3D%3D; "
    "Hm_lpvt_3996e407c6a6a9f9491aaa84e90c6979=1782782949; "
    "XSRF-TOKEN=eyJpdiI6InF5YWQxMkxzemE1U2cxcDE2WW5TSkE9PSIsInZhbHVlIjoiT2FrWVNEVTArcG85Z015OUhJNytUWUZwN3BmXC94ZWJyMjZZeTFRaEtqSmtnSHF1NVNaUXJIa0NZY2F0N0RHSEkiLCJtYWMiOiI5MDQyMjAzYjU4OWUxMWQ0NzQ4OTRmNDNiMDAwMDhiY2U1ZGIwZDdjMGQwNzc1ZmM1NmFhYzQ3OTNjYmU3Yzc0In0%3D; "
    "laravel_session=eyJpdiI6ImFzZWp4N2Z3cmRwRnExYkFsV3NIVUE9PSIsInZhbHVlIjoiRkRycGVPbUpvaEk2YURrZHlsNmFMMklQdjNpYmlJREVMaDcyZjU1ZXZITmhEdzVwYTduZU51UFpYaitlOXFHbCIsIm1hYyI6IjNmODZkMTQwOGRjMDExNWEwNzJlZjZkMzBlZWQ5OTJlZDVmNGExODA4YjU2OWZmM2UwNzE1NTdkNWZlZDVlNWYifQ%3D%3D; "
    "exam_uid=eyJpdiI6InBMam9SbzF0aWZTWWdPQk5BUVVObXc9PSIsInZhbHVlIjoiNk5vYXRmdVlETVpKVmNVd3V0QmJzZz09IiwibWFjIjoiMzNjYzJlMzk4YjNjNGM5MzZiZmRiYjkzZDM3ZTExNmUyNmNhNDdkNmY0ODc4YjJlYmUxNjc5MTgyMTAzY2Q3MSJ9; "
    "exam_userroleid=eyJpdiI6IjE1UW9IaTVLTkZWb2F6WGZkYmd5N2c9PSIsInZhbHVlIjoid2dUeHRlN2VMMFcyK0tDd0pVK0V6dz09IiwibWFjIjoiNWYyODM2ODk2YmMxMTMwOTg1YzY0OTgxYmU2MjhlMjdlMTNiNjViZjM2M2ZhNzA0NDNiMDJlMDZiODhkMjY1MyJ9; "
    "exam_username=eyJpdiI6Im01ZnpRVTVqNlVTWlZERHo3MWRGRnc9PSIsInZhbHVlIjoiYlo0ZGxkSkxoXC9XUnFhbVlIWWREZFE9PSIsIm1hYyI6IjdmNDg5YWYxODAyMWE2OGYzOTliMzk5MjA1ZjY2MzUyNzIwYzYyOTk2MmZlYmM2MzJhOGEyM2U5NWUyN2M5ZTUifQ%3D%3D"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def parse_cookies(cookie_str: str) -> dict:
    cookies = {}
    for item in cookie_str.split("; "):
        if "=" in item:
            key, value = item.split("=", 1)
            cookies[key] = value
    return cookies


def fetch_analysis_page(url: str, cookies: dict) -> tuple[list[int], str]:
    print(f"正在获取分析页面: {url}")
    headers = {**HEADERS, "Accept": "text/html,application/xhtml+xml,*/*"}
    resp = requests.get(url, headers=headers, cookies=cookies, timeout=30)
    resp.raise_for_status()
    html = resp.text

    token_match = re.search(r'id="_token"[^>]*>([^<]+)<', html)
    if not token_match:
        raise ValueError("未在页面中找到 _token")
    token = token_match.group(1).strip()
    print(f"  _token: {token[:20]}...")

    qid_matches = re.findall(r'<li\s+qid="(\d+)"', html)
    seen = set()
    qids = []
    for q in qid_matches:
        q_int = int(q)
        if q_int not in seen:
            seen.add(q_int)
            qids.append(q_int)
    print(f"  找到 {len(qids)} 个题目 (qid: {qids[0]} ~ {qids[-1]})")

    match = re.match(r"(https?://[^/]+/pc/exam/analysis\d+)", url)
    if match:
        HEADERS["Referer"] = match.group(1) + "/all/"
    return qids, token


def decode_response(raw_text: str) -> dict:
    decoded_bytes = base64.b64decode(raw_text)
    url_decoded = urllib.parse.unquote(decoded_bytes.decode("utf-8"))
    return json.loads(url_decoded)


def strip_html_preserve_images(text: str) -> tuple[str, list[str]]:
    """去除 HTML 标签但保留 <img> 的 src，返回 (纯文本, 图片URL列表)"""
    if not text:
        return "", []
    # 提取所有 img src
    img_urls = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', text)
    # 替换 <img ...> 为占位符
    text = re.sub(r'<img[^>]*/?>', ' 【见图】', text)
    # <br> 转换行
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    # 去掉其余 HTML 标签
    text = re.sub(r"<[^>]+>", "", text)
    # 清理多余空白
    text = re.sub(r"\n\s*\n", "\n", text)
    return text.strip(), img_urls


def option_letter(index: int) -> str:
    return chr(ord("A") + index)


def fetch_question(qid: int, token: str, session: requests.Session) -> Optional[dict]:
    url = "https://exam.zpedu.com/exam/get_question"
    params = {"qid": qid, "type": "2", "_token": token}
    api_headers = {**HEADERS, "X-Requested-With": "XMLHttpRequest", "Accept": "*/*"}

    try:
        resp = session.get(url, params=params, headers=api_headers, timeout=30)
        resp.raise_for_status()
        if "login" in resp.text.lower() and len(resp.text) < 500:
            print(f"  [警告] qid={qid}: session 过期")
            return None

        data = decode_response(resp.text)

        # 题干：去 HTML + 提取图片
        question_raw = data.get("question", "")
        question_text, question_imgs = strip_html_preserve_images(question_raw)

        # 选项
        options = data.get("option", [])
        option_map = {}
        option_lines = []
        for i, opt in enumerate(options):
            letter = option_letter(i)
            option_map[str(opt["id"])] = letter
            option_lines.append(f"{letter}. {opt['option']}")

        # 答案
        answer_id = str(data.get("answer", ""))
        answer_letter = option_map.get(answer_id, answer_id)

        # 解析：去 HTML + 提取图片
        analysis_raw = data.get("analysis") or ""
        analysis_text, analysis_imgs = strip_html_preserve_images(analysis_raw)

        return {
            "qid": data.get("id", qid),
            "question": question_text,
            "question_imgs": question_imgs,
            "options": "\n".join(option_lines),
            "answer": answer_letter,
            "analysis": analysis_text,
            "analysis_imgs": analysis_imgs,
        }

    except requests.RequestException as e:
        print(f"  [错误] qid={qid}: 网络 - {e}")
        return None
    except Exception as e:
        print(f"  [错误] qid={qid}: 解析 - {e}")
        return None


def download_images(img_urls: list[str], session: requests.Session, tmp_dir: str) -> list[str]:
    """下载图片到临时目录，返回本地路径列表"""
    paths = []
    for url in img_urls:
        try:
            # 用文件名后缀
            ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
            local_name = f"{abs(hash(url))}_{len(paths)}{ext}"
            local_path = os.path.join(tmp_dir, local_name)
            r = session.get(url, headers=HEADERS, timeout=30)
            r.raise_for_status()
            with open(local_path, "wb") as f:
                f.write(r.content)
            paths.append(local_path)
        except Exception as e:
            print(f"    [警告] 下载图片失败 {url[:60]}...: {e}")
            paths.append(None)
    return paths


def main():
    if len(sys.argv) < 2:
        print("用法: python fetch_exam.py <analysis_url>")
        print("示例: python fetch_exam.py https://exam.zpedu.com/pc/exam/analysis282316/all/")
        sys.exit(1)

    analysis_url = sys.argv[1].strip()
    cookies = parse_cookies(COOKIE_STR)
    session = requests.Session()
    session.cookies.update(cookies)

    # 1. 获取 qid 列表和 token
    try:
        qids, token = fetch_analysis_page(analysis_url, cookies)
    except Exception as e:
        print(f"获取分析页面失败: {e}")
        sys.exit(1)

    total = len(qids)
    tmp_dir = tempfile.mkdtemp(prefix="exam_imgs_")
    print(f"  临时图片目录: {tmp_dir}")

    # 2. 准备 Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "题库"
    ws.append(["题目序号", "题干内容", "选项", "答案", "解析"])

    # 存储图片信息，等 Excel 内容写完后统一插入
    image_tasks = []  # [(row_idx, img_local_path, column_letter)]

    success_count = 0
    fail_list = []
    img_count = 0

    print(f"\n开始抓取 {total} 题，每题间隔: 随机 0.5~1.5 秒\n")

    # 3. 逐题抓取
    for seq, qid in enumerate(qids, start=1):
        print(f"[{seq}/{total}] 抓取 qid={qid} ...", end=" ", flush=True)

        data = fetch_question(qid, token, session)

        if data:
            row_idx = seq + 1  # Excel 行号（第1行是表头）

            ws.append([
                seq,
                data["question"],
                data["options"],
                data["answer"],
                data["analysis"],
            ])

            # 收集题干图片
            if data["question_imgs"]:
                local_paths = download_images(data["question_imgs"], session, tmp_dir)
                for lp in local_paths:
                    if lp:
                        image_tasks.append((row_idx, lp, "B"))  # B列=题干内容
                        img_count += 1

            # 收集解析图片
            if data["analysis_imgs"]:
                local_paths = download_images(data["analysis_imgs"], session, tmp_dir)
                for lp in local_paths:
                    if lp:
                        image_tasks.append((row_idx, lp, "E"))  # E列=解析
                        img_count += 1

            success_count += 1
            imgs_info = f"({len(data['question_imgs'])+len(data['analysis_imgs'])}图)" if data['question_imgs'] or data['analysis_imgs'] else ""
            print(f"OK ({data['answer']}) {imgs_info}")
        else:
            fail_list.append(qid)
            ws.append([seq, f"[抓取失败 qid={qid}]", "", "", ""])
            print("FAIL")

        if seq < total:
            delay = random.uniform(0.5, 1.5)
            time.sleep(delay)

    # 4. 插入图片到 Excel
    if image_tasks:
        print(f"\n正在插入 {img_count} 张图片到 Excel...")
        # 标记哪些行有图片
        rows_with_images = set(task[0] for task in image_tasks)

        for row_idx, img_path, col_letter in image_tasks:
            try:
                img = XLImage(img_path)
                # 限制图片宽度，保持比例
                if img.width > IMAGE_MAX_WIDTH:
                    ratio = IMAGE_MAX_WIDTH / img.width
                    img.width = int(img.width * ratio)
                    img.height = int(img.height * ratio)
                # 锚定到单元格
                anchor_cell = f"{col_letter}{row_idx}"
                ws.add_image(img, anchor_cell)
            except Exception as e:
                print(f"  [警告] 插入图片失败 row={row_idx}: {e}")

    # 5. 调整列宽和行高
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 60
    ws.column_dimensions["C"].width = 55
    ws.column_dimensions["D"].width = 8
    ws.column_dimensions["E"].width = 50

    # 设置对齐和行高
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        row_num = row[0].row
        # 有图片的行加高
        if row_num in rows_with_images:
            ws.row_dimensions[row_num].height = IMAGE_ROW_HEIGHT
        else:
            ws.row_dimensions[row_num].height = NORMAL_ROW_HEIGHT
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    # 6. 保存
    wb.save(OUTPUT_FILE)
    print(f"  已保存: {OUTPUT_FILE}")

    # 清理临时文件
    for f in os.listdir(tmp_dir):
        os.remove(os.path.join(tmp_dir, f))
    os.rmdir(tmp_dir)

    print(f"\n{'='*50}")
    print(f"完成! 成功 {success_count}/{total} 题, 图片 {img_count} 张")
    if fail_list:
        print(f"失败 qid: {fail_list}")
    print(f"输出文件: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
