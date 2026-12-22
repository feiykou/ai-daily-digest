# AI Daily Digest

FDE 行业日报与 Linux DO 社区日报的个人归档。

- [日报可视化目录](index.html)
- [FDE 日报](reports/fde/)
- [Linux DO 日报](reports/linux-do/)
- [生成 Skills](skills/)
- [HTML 模板](templates/)

## 归档约定

- FDE: `reports/fde/YYYY-MM-DD-fde.html`
- Linux DO: `reports/linux-do/YYYY-MM-DD-linuxdo.html`（只保留 HTML 成品，Markdown 草稿仅供临时渲染，不归档）
- 日期为北京时间。每日只在主目录展示一个最终版；后续修订通过 Git 历史追溯。Linux DO 的历史 Markdown 已从当前版本移除，原始资料及原有 Git 历史均保留。
- 2026-12-07 至 12-11 的 Linux DO 历史汇总来自原 Markdown，HTML 为等价转换。12-09 的帖子总结与增量汇总合并展示。
- 12-11 原 HTML 实际标题为 12-14，故采用 12-11 的原 Markdown 重建；12-17 与 12-18 采用最新六栏版。
- FDE 当前仅归档最终行业日报，不混入独立学习任务。原始资料目录不会被修改。
- 旧版历史日报中的知识库链接保留，见 [Linux DO 知识库](reports/linux-do/linux.do-AI知识库.html)。

## 新增日报

在支持 Skills 的模型中通过 `skills/fde-industry-daily` 或 `skills/linux-do-daily` 生成一份 HTML。
从仓库根目录运行：

```bash
python3 scripts/archive-report.py fde 2026-12-23 /path/to/report.html
python3 scripts/archive-report.py linuxdo 2026-12-23 /path/to/report.html
git add reports/ index.html
git commit -m "docs: add daily digest 2026-12-23"
git push
```

归档脚本自动生成日期文件名、更新首页并拒绝无意覆盖。确认替换同日最终稿时加 `--replace`。推送前检查内容和目标仓库。
可独立执行 `python3 scripts/update-index.py` 刷新导航。仓库默认私有，未开启公开 Pages。
