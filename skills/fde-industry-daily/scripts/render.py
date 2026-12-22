#!/usr/bin/env python3
"""Render already-verified FDE industry intelligence JSON to the portable HTML theme."""
from __future__ import annotations
import argparse
import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "assets" / "report-template.html"
SECTIONS = [
    ("news", "news", "国内外 FDE 要闻", "要闻", "新闻·优先最近72小时"),
    ("policy", "tech", "政策与产业市场", "产业", "政策、标准与产业需求"),
    ("tech", "tools", "技术与开源动态", "技术", "产品、开源、工程实践与社区"),
    ("cases", "cases", "真实场景故事与交付案例", "案例", "企业披露、合作方案例与社区自述分开标记"),
    ("jobs", "todo", "招聘与人才市场", "招聘", "公司、能力要求、薪资与待遇按原始职位口径"),
    ("interviews", "qa", "FDE 面试练习", "面试", "当期情境题及参考回答"),
    ("insight", "insight", "行业深度观察", "观察", "仅收录有新增洞察的内容"),
]

def require_str(obj, name, where):
    val = obj.get(name)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"{where}.{name} 必须是非空文本")
    return val.strip()

def require_list(obj, name, where, nonempty=False):
    val = obj.get(name)
    if not isinstance(val, list) or (nonempty and not val):
        raise ValueError(f"{where}.{name} 必须是{'非空' if nonempty else ''}数组")
    return val

def esc(v):
    return html.escape(str(v), quote=True)

def prose(v):
    return esc(v).replace("\n", "<br>")

def sources(rows, where, optional=False):
    if rows is None and optional:
        return ""
    if not isinstance(rows, list) or (not rows and not optional):
        raise ValueError(f"{where}.sources 至少有一个真实原文链接")
    links = []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"{where}.sources[{i}] 必须为对象")
        label = require_str(row, "label", where)
        url = require_str(row, "url", where)
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password or any(c.isspace() for c in url):
            raise ValueError(f"{where}: 链接必须是可打开的 HTTP(S) URL")
        links.append(f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)} ↗</a>')
    return "<small>来源：" + "　·　".join(links) + "</small>" if links else ""

def field(label, v):
    return f"<p><strong>{esc(label)}：</strong>{prose(v)}</p>"

def ordered(rows, where):
    result = []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"{where}[{i}] 必须为对象")
        result.append("<li><strong>" + esc(require_str(row, "title", where)) + "</strong>　" + prose(require_str(row, "detail", where)) + "</li>")
    return "<ol>" + "".join(result) + "</ol>"

def standard(item, where):
    title = require_str(item, "title", where)
    region = require_str(item, "region", where)
    published = require_str(item, "published", where)
    event = item.get("event_date")
    caption = f"{esc(region)} · {esc(published)}" + (f" · 事件：{esc(event)}" if event else "")
    return (f"<h3>{esc(title)}</h3><p><strong>{caption}</strong>　{prose(require_str(item,'summary',where))}</p>"
            + field("FDE 观察", require_str(item, "why", where)) + sources(item.get("sources"), where))

def case(item, where, number):
    title = require_str(item, "title", where)
    meta = " · ".join(require_str(item, k, where) for k in ("industry","published","source_kind"))
    body = f'<h3>{number:02d}　{esc(title)}</h3><p class="source-kind">{esc(meta)}</p><p>{prose(require_str(item,"context",where))}</p>'
    body += '<details open><summary>业务流程与系统分工</summary>' + ordered(require_list(item,"steps",where,True), where)
    if item.get("example"):
        body += "<blockquote><strong>情境推演 · 非客户实录</strong><p>" + prose(item["example"]) + "</p></blockquote>"
    body += field("异常与边界", require_str(item,"risks",where))
    body += field("结果与证据局限", require_str(item,"result",where))
    body += field("可复用做法", require_str(item,"reuse",where))
    return body + "</details>" + sources(item.get("sources"), where)

def job(item, where):
    title = require_str(item,"company",where) + " · " + require_str(item,"title",where) + "｜" + require_str(item,"location",where)
    body = f"<h3>{esc(title)}</h3><p>{prose(require_str(item,'responsibilities',where))}</p>"
    body += '<div class="job-facts">' + field("能力要求", require_str(item,"requirements",where))
    body += field("薪资待遇", require_str(item,"salary",where)) + field("福利与其他",require_str(item,"benefits",where)) + "</div>"
    body += "<small>" + esc(require_str(item,"updated",where)) + " · " + esc(require_str(item,"status",where)) + "</small><br>"
    return body + sources(item.get("sources"),where)

def interview(item, where, number):
    kind = require_str(item,"kind",where)
    optional = "模拟" in kind or "本刊" in kind
    return (f'<h3>Q{number}　{esc(require_str(item,"question",where))}</h3><p><small>{esc(kind)}</small></p>'
            + '<details open><summary>参考回答与追问</summary>'
            + ordered(require_list(item,"answer",where,True),where)
            + field("追问",require_str(item,"followup",where)) + "</details>"
            + sources(item.get("sources"),where,optional))

def render(data):
    if not isinstance(data, dict):
        raise ValueError("根节点必须为 JSON 对象")
    day = date.fromisoformat(require_str(data,"date","report"))
    lead = require_str(data,"lead","report")
    if len(lead) > 130:
        print("提示：导读偏长，建议缩成一两句话", file=sys.stderr)
    notes = data.get("notes",{})
    if not isinstance(notes, dict):
        raise ValueError("notes 必须为对象")
    articles = []
    nav = []
    ids = set()
    for index, (key, sid, title, short, caption) in enumerate(SECTIONS,1):
        if key == "insight" and not data.get(key):
            continue
        rows = require_list(data,key,"report")
        if key == "news":
            if len(rows)<5 and not (data.get("news_note") or notes.get(sid)):
                raise ValueError("要闻少于5条，请给 news_note 或 notes.news，禁止编造填充")
            if len(rows)>5:
                print("提示：要闻超过5条，确认是否均值得收录",file=sys.stderr)
        if not rows and not (notes.get(sid) or key=="news" and data.get("news_note")):
            raise ValueError(f"{key} 为空，请用 notes.{sid} 说明无法核实的原因")
        if key=="news" and data.get("news_note"):
            caption += " · "+str(data["news_note"])
        if notes.get(sid):
            caption += " · "+str(notes[sid])
        ids.add(sid)
        nav.append(f'<a href="#{sid}"><span>{index:02d} </span>{esc(short)}</a>')
        cards = []
        for number, item in enumerate(rows,1):
            where = f"{key}[{number}]"
            if not isinstance(item,dict):
                raise ValueError(where+" 必须为对象")
            if key=="cases":
                content=case(item,where,number)
            elif key=="jobs":
                content=job(item,where)
            elif key=="interviews":
                content=interview(item,where,number)
            else:
                content=standard(item,where)
            aid=f"{sid}-{number}"
            ids.add(aid)
            cards.append(f'<section class="level3" id="{aid}">{content}</section>')
        articles.append(f'<section class="level2" id="{sid}"><h2><b>{index:02d}</b>{esc(title)}</h2><p>{esc(caption)}</p>'+"".join(cards)+"</section>")
    links = []
    for item in data.get("quick_links",[]):
        if not isinstance(item,dict):
            raise ValueError("quick_links 必须是对象数组")
        target=require_str(item,"target","quick_links")
        if target not in ids:
            raise ValueError(f"速览链接不能跳到不存在的条目：{target}")
        links.append(f'<a href="#{esc(target)}">{esc(require_str(item,"label","quick_links"))}</a>')
    weekday="一二三四五六日"[day.weekday()]
    replacements={"TITLE":esc(f"FDE 行业日报 · {day.isoformat()}"),"DATE":f"{day:%Y.%m.%d}　周{weekday}",
                  "LEAD":prose(lead),"QUICK_LINKS":"".join(links),"NAV":"".join(nav),
                  "SECTIONS":"\n".join(articles),"FOOTER":prose(require_str(data,"footer","report"))}
    out=TEMPLATE.read_text(encoding="utf-8")
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: replacements[m.group(1)], out)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path,help="结构化 JSON")
    parser.add_argument("output",type=Path,help="HTML 文件路径")
    parser.add_argument("--overwrite",action="store_true",help="仅在用户授权时覆盖已有文件")
    args=parser.parse_args()
    try:
        if args.output.exists() and not args.overwrite:
            raise ValueError("输出已存在；另存新文件或明确授权 --overwrite")
        if args.output.suffix.lower() not in (".html",".htm"):
            raise ValueError("输出须为 HTML 文件")
        data=json.loads(args.input.read_text(encoding="utf-8"))
        result=render(data)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(result,encoding="utf-8")
    except (OSError,ValueError,TypeError,KeyError) as e:
        print("错误："+str(e),file=sys.stderr)
        return 1
    print(args.output)
    return 0
if __name__=="__main__":
    sys.exit(main())
