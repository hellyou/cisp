#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
合并多个 exam_questions-*.xlsx 文件，以「题干内容」去重，输出合并后的 Excel。
"""

import sys
import io
import glob
import re
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Alignment
from openpyxl.drawing.image import Image as XLImage

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

INPUT_PATTERN = "exam_questions-*.xlsx"
OUTPUT_FILE = "exam_questions_merged.xlsx"
IMAGE_ROW_HEIGHT = 220
NORMAL_ROW_HEIGHT = 60
IMAGE_MAX_WIDTH = 400


def normalize_question(text: str) -> str:
    """规范化题干文本用于比对：去空格、去换行、去【见图】标记"""
    if not text:
        return ""
    t = text.replace("\n", "").replace("\r", "").replace(" ", "").replace("\t", "")
    t = t.replace("【见图】", "")
    return t.lower()


def main():
    files = sorted(glob.glob(INPUT_PATTERN))
    if not files:
        print(f"未找到匹配 '{INPUT_PATTERN}' 的文件")
        sys.exit(1)

    print(f"找到 {len(files)} 个文件:")
    for f in files:
        print(f"  {f}")

    # 读取所有题目
    all_questions = []  # [(来源文件, 行号, {题目数据})]
    seen_keys = {}       # normalized_question -> (file, row)
    dup_count = 0
    dup_details = []

    for fname in files:
        wb = load_workbook(fname)
        ws = wb.active
        file_row_count = ws.max_row - 1
        file_dup = 0

        for row_idx in range(2, ws.max_row + 1):
            question = ws.cell(row=row_idx, column=2).value or ""
            options = ws.cell(row=row_idx, column=3).value or ""
            answer = ws.cell(row=row_idx, column=4).value or ""
            analysis = ws.cell(row=row_idx, column=5).value or ""

            norm_q = normalize_question(question)

            if norm_q in seen_keys:
                dup_count += 1
                file_dup += 1
                prev_file, prev_row = seen_keys[norm_q]
                dup_details.append({
                    "dup_in": fname,
                    "dup_row": row_idx,
                    "orig_file": prev_file,
                    "orig_row": prev_row,
                    "question": question[:80],
                })
            else:
                seen_keys[norm_q] = (fname, row_idx)
                all_questions.append({
                    "question": question,
                    "options": options,
                    "answer": answer,
                    "analysis": analysis,
                })

        print(f"  {fname}: {file_row_count}题, 新增 {file_row_count - file_dup}, 重复 {file_dup}")

    # 输出重复详情
    print(f"\n总去重: {len(all_questions)} 题, 重复 {dup_count} 题")
    if dup_details:
        print(f"\n重复题目明细:")
        for d in dup_details:
            print(f"  [{d['dup_in']}] 行{d['dup_row']} 与 [{d['orig_file']}] 行{d['orig_row']} 重复")
            print(f"    题干: {d['question']}...")

    # 生成合并后的 Excel
    print(f"\n正在生成合并文件: {OUTPUT_FILE}")

    wb = Workbook()
    ws = wb.active
    ws.title = "题库-合并去重"
    ws.append(["题目序号", "题干内容", "选项", "答案", "解析"])

    for seq, q in enumerate(all_questions, start=1):
        ws.append([
            seq,
            q["question"],
            q["options"],
            q["answer"],
            q["analysis"],
        ])

    # 列宽
    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 60
    ws.column_dimensions["C"].width = 55
    ws.column_dimensions["D"].width = 8
    ws.column_dimensions["E"].width = 50

    # 行高 & 对齐
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        has_img = "【见图】" in str(row[1].value or "") or "【见图】" in str(row[4].value or "")
        if has_img:
            ws.row_dimensions[row[0].row].height = IMAGE_ROW_HEIGHT
        else:
            ws.row_dimensions[row[0].row].height = NORMAL_ROW_HEIGHT
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    wb.save(OUTPUT_FILE)

    total = len(all_questions)
    print(f"\n{'='*50}")
    print(f"合并完成! 总 {total} 题（已去重）")
    print(f"去重前: {total + dup_count} 题, 去重后: {total} 题, 去除重复: {dup_count} 题")
    print(f"输出文件: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
