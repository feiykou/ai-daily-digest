#!/usr/bin/env python3
"""Copy a finished digest into the repo and update the index. Never push implicitly."""
import argparse, shutil, subprocess, sys
from pathlib import Path
from datetime import date
p=argparse.ArgumentParser()
p.add_argument('kind',choices=('fde','linuxdo'))
p.add_argument('date')
p.add_argument('html',type=Path)
p.add_argument('--markdown',type=Path)
p.add_argument('--replace',action='store_true')
a=p.parse_args()
if date.fromisoformat(a.date).isoformat()!=a.date: p.error('日期须为 YYYY-MM-DD')
root=Path(__file__).resolve().parents[1]
folder=root/'reports'/('fde' if a.kind=='fde' else 'linux-do')
dest=folder/f'{a.date}-{a.kind}.html'
pairs=[(a.html,dest)]
if a.markdown:pairs.append((a.markdown,dest.with_suffix('.md')))
for src,target in pairs:
    if not src.is_file() or src.suffix.lower()!=target.suffix: p.error(f'无效的源文件: {src}')
    if src.resolve()==target.resolve():p.error(f'源文件已在归档目录: {src}')
    if target.exists() and not a.replace:p.error(f'目标已存在: {target}；确认修订时加 --replace')
if '<html' not in a.html.read_text(encoding='utf-8').lower():p.error('HTML 源文件缺少 html 根元素')
for src,target in pairs: shutil.copy2(src,target)
subprocess.run([sys.executable,str(root/'scripts/update-index.py')],check=True)
print(dest.relative_to(root))
