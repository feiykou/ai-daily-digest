"""Render a locally authored Linux DO digest. Requires Pandoc."""
import html
import re
import subprocess
import sys
from pathlib import Path

source = Path(sys.argv[1])
md = source.read_text(encoding="utf-8")
ids = ["news", "tech", "tools", "cases", "todo", "qa"]
pattern = r'^<a id="([a-z][a-z0-9-]*)"></a>\s*^(#{2,3} .+)$'
md = re.sub(pattern, r'\2 {#\1}', md, flags=re.M)
body = subprocess.check_output(
    ["pandoc", "-f", "markdown-raw_html-raw_tex", "-t", "html5",
     "--section-divs", "--wrap=none"], input=md, text=True)
anchors = re.findall(r' id="([^"]+)"', body)
missing = (set(ids) | set(re.findall(r'href="#([^"]+)"', body))) - set(anchors)
if missing or len(set(anchors)) != len(anchors):
    sys.exit(f"请检查重复锚点或缺失目标 {missing}")
body = re.sub(r'<h2>(0[1-6])\s*', r'<h2><b>\1</b> ', body)
body = re.sub(r'(<h3>Q\d+.*?</h3>)(.*?)(?=</section>)',
              r'\1<details open><summary>参考回答与追问</summary>\2</details>', body, flags=re.S)
css = (Path(__file__).resolve().parents[1] / "assets/daily.css").read_text()
title = html.escape(source.stem)
with source.with_suffix(".html").open("x", encoding="utf-8") as out:
    out.write(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{css}</style><body>{body}</body></html>')
