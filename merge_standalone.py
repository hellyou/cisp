#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成单文件版刷题系统（index_standalone.html），数据直接嵌入 HTML，
双击即可打开使用，无需任何服务器。
"""

import json
import os
import re

HTML_FILE = "index.html"
JSON_FILE = "exam_data.json"
OUTPUT_FILE = "刷题系统-单文件版.html"

with open(JSON_FILE, "r", encoding="utf-8") as f:
    exam_data = json.load(f)

json_str = json.dumps(exam_data, ensure_ascii=False)

with open(HTML_FILE, "r", encoding="utf-8") as f:
    html = f.read()

# 移除原来的 fetch 代码，替换为直接读取内联数据
# 找到 (async function init() { ... })();
old_init_pattern = r"\(async function init\(\) \{[^}]*fetch\('exam_data\.json[^}]*\}"  # partial, need better approach

# 更精确的替换：找到 init 函数中用 fetch 加载的整个部分
new_init_js = f"""(function init() {{
  allQuestions = EXAM_DATA.questions || [];
  document.getElementById('qCount').textContent = allQuestions.length;
  document.getElementById('headerStats').textContent = allQuestions.length + ' 题';
  renderGrid();
  // Mobile: sidebar collapsed by default
  if (window.innerWidth < 700) {{
    document.getElementById('sidebar').classList.add('collapsed');
  }}
  if (allQuestions.length === 0) {{
    document.getElementById('practiceNotice').innerHTML = `
      <div class="big-icon">⚠️</div>
      <h2>题库为空</h2>
      <p>数据加载失败。</p>`;
  }}
}})();"""

# Replace the init function
# Find the async init function
start_marker = "(async function init() {"
end_marker = "})();"

start_idx = html.find(start_marker)
end_idx = html.find(end_marker, start_idx) + len(end_marker) if start_idx >= 0 else -1

if start_idx >= 0 and end_idx > start_idx:
    # Replace the old init
    new_html = html[:start_idx] + new_init_js + html[end_idx:]
else:
    print("错误：未找到 init 函数")
    sys.exit(1)

# Insert the data right before the init call
data_marker = "let allQuestions = [];"
data_idx = new_html.find(data_marker)
if data_idx >= 0:
    data_declaration = f"let allQuestions = [];\nconst EXAM_DATA = {json_str};"
    new_html = new_html[:data_idx] + data_declaration + new_html[data_idx + len(data_marker):]
else:
    print("错误：未找到 allQuestions 声明")
    sys.exit(1)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(new_html)

file_size = os.path.getsize(OUTPUT_FILE) / 1024 / 1024
print(f"生成完成!")
print(f"文件: {OUTPUT_FILE}")
print(f"大小: {file_size:.1f} MB")
print(f"使用: 直接双击打开，无需任何服务器")
