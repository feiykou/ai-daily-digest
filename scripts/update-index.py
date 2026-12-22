#!/usr/bin/env python3
"""Regenerate static navigation from dated reports."""
from pathlib import Path
from datetime import date
import html,re
root=Path(__file__).resolve().parents[1]
groups=[('FDE 行业日报','fde','fde'),('Linux DO 社区日报','linux-do','linuxdo')]
cards=[]
for label,folder,suffix in groups:
    entries=[]
    for p in (root/'reports'/folder).glob('*.html'):
        m=re.fullmatch(r'(\d{4}-\d{2}-\d{2})-'+suffix+r'\.html',p.name)
        if not m: continue
        date.fromisoformat(m.group(1))
        entries.append((m.group(1),p))
    entries.sort(reverse=True)
    rows=[]
    for i,(day,p) in enumerate(entries):
        href=p.relative_to(root).as_posix()
        md=p.with_suffix('.md')
        source=f'<a class="source" href="{html.escape(md.relative_to(root).as_posix(),quote=True)}">Markdown</a>' if md.exists() else ''
        rows.append(f'<li><a href="{html.escape(href,quote=True)}">{day}'+(' <span class="badge">最新</span>' if i==0 else '')+f'</a>{source}</li>')
    cards.append(f'<section><h2>{label} <small>{len(entries)} 期</small></h2><ul>'+(''.join(rows) or '<li>暂无日报</li>')+'</ul></section>')
doc='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI 每日资讯归档</title><style>
*{box-sizing:border-box}body{margin:0;background:#edf2fa;color:#283449;font:16px/1.6 system-ui,-apple-system,sans-serif}main{max-width:1060px;margin:auto;padding:32px 20px}header{margin-bottom:24px}h1{font-size:32px;margin:0;color:#173573}p{color:#58677f;margin:8px 0}.grid{display:grid;gap:20px;grid-template-columns:repeat(2,minmax(0,1fr))}section{background:#fff;padding:22px;border-radius:16px;box-shadow:0 3px 16px #1735730c;border-top:4px solid #2558cb}section:nth-child(2){border-top-color:#00798a}h2{font-size:21px;margin:0 0 12px}small{font-size:12px;color:#65748c;font-weight:500}ul{padding:0;list-style:none;margin:0}li{display:flex;align-items:center;justify-content:space-between;min-height:48px;border-bottom:1px solid #e6ebf4;gap:8px}li:last-child{border:0}a{color:#2558cb;text-decoration:none}a:hover{text-decoration:underline}.badge{border-radius:6px;background:#e7efff;color:#2558cb;padding:3px 7px;font-size:12px}.source{font-size:12px;color:#65748c}footer{margin-top:22px;font-size:14px}footer a{margin-right:14px}@media(max-width:650px){.grid{grid-template-columns:1fr}main{padding:20px 14px}h1{font-size:26px}}
</style></head><body><main><header><h1>AI 每日资讯归档</h1><p>FDE 行业情报 · Linux DO 社区动态 | 日期统一为北京时间</p></header><div class="grid">'''+''.join(cards)+'''</div><footer><a href="README.md">归档规则</a><a href="skills/fde-industry-daily/SKILL.md">FDE Skill</a><a href="skills/linux-do-daily/SKILL.md">Linux DO Skill</a></footer></main></body></html>'''
(root/'index.html').write_text(doc,encoding='utf-8')
