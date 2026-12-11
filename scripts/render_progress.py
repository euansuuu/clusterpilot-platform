#!/usr/bin/env python3
"""Render the progress dashboards from docs/PROGRESS.md.

Generates docs/progress.html (self-contained) and docs/DASHBOARD.md.

Usage:
    python scripts/render_progress.py
    python scripts/render_progress.py --check
"""

from __future__ import annotations

import argparse
import html
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from check_progress import WAVES, STATUSES, task_rows, counts_from

ROOT = Path(__file__).resolve().parents[1]
PROGRESS = ROOT / "docs" / "PROGRESS.md"
HTML_OUT = ROOT / "docs" / "progress.html"
MARKDOWN_OUT = ROOT / "docs" / "DASHBOARD.md"
INDEX_OUT = ROOT / "docs" / "index.html"

COLUMNS = 9
BAR_WIDTH = 10
KPI_STATUSES = ("DONE", "DOING", "REVIEW", "BLOCKED", "TODO")
REPOS = (
    ("platform", "https://github.com/euansuuu/clusterpilot-platform"),
    ("backend", "https://github.com/euansuuu/clusterpilot-backend"),
    ("frontend", "https://github.com/euansuuu/clusterpilot-frontend"),
)
TABLE_HEAD = (
    "任务 ID", "标题", "类型", "仓库", "依赖", "状态", "负责人", "PR",
)

CSS = """
:root {
  --primary: #1f6fff;
  --bg: #f5f8fc;
  --card: #ffffff;
  --text: #17233d;
  --muted: #6b7a90;
  --border: #e4ebf5;
  --done: #18a058;
  --doing: #1f6fff;
  --review: #f59e0b;
  --blocked: #ef4444;
  --todo: #8d99ad;
  --radius: 8px;
  --shadow: 0 1px 2px rgba(23, 35, 61, 0.06), 0 4px 14px rgba(23, 35, 61, 0.05);
  --mono: ui-monospace, SFMono-Regular, "SF Mono", Consolas, "Liberation Mono", monospace;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
  font-size: 14px;
  line-height: 1.6;
}
a { color: var(--primary); text-decoration: none; }
a:hover { text-decoration: underline; }
code {
  font-family: var(--mono);
  font-size: 0.92em;
  background: #eef3fb;
  color: #274168;
  padding: 1px 5px;
  border-radius: 4px;
}
.wrap { width: min(1180px, 100% - 40px); margin: 0 auto; }
.hero { background: var(--card); border-bottom: 1px solid var(--border); }
.hero-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 22px 0;
  flex-wrap: wrap;
}
.brand { display: flex; align-items: center; gap: 14px; }
.mark {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: var(--radius);
  background: linear-gradient(135deg, #1f6fff, #5b93ff);
  color: #fff;
  font-weight: 700;
  letter-spacing: 0.5px;
}
.brand h1 { margin: 0; font-size: 22px; line-height: 1.2; }
.brand p { margin: 2px 0 0; color: var(--muted); font-size: 13px; }
.repos { display: flex; gap: 8px; flex-wrap: wrap; }
.repos a {
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 5px 12px;
  font-size: 12.5px;
  color: #3b4a63;
  background: #fbfdff;
}
.repos a:hover { border-color: var(--primary); color: var(--primary); text-decoration: none; }
main { padding: 24px 0 40px; }
.kpis {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}
.kpi {
  background: var(--card);
  border: 1px solid var(--border);
  border-top: 3px solid var(--todo);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 12px 16px 14px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.kpi-label { color: var(--muted); font-size: 12.5px; }
.kpi-value { font-size: 26px; line-height: 1.15; font-variant-numeric: tabular-nums; }
.kpi-total { border-top-color: var(--primary); }
.kpi-done { border-top-color: var(--done); }
.kpi-doing { border-top-color: var(--doing); }
.kpi-review { border-top-color: var(--review); }
.kpi-blocked { border-top-color: var(--blocked); }
.kpi-todo { border-top-color: var(--todo); }
.kpi-done .kpi-value { color: var(--done); }
.kpi-doing .kpi-value { color: var(--doing); }
.kpi-review .kpi-value { color: var(--review); }
.kpi-blocked .kpi-value { color: var(--blocked); }
.kpi-todo .kpi-value { color: var(--todo); }
.card {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 18px 20px;
  margin-bottom: 16px;
}
.row { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; }
.card h2 { margin: 0; font-size: 16px; }
.pct { font-size: 22px; font-weight: 700; color: var(--done); font-variant-numeric: tabular-nums; }
.bar {
  height: 10px;
  background: #e8eef8;
  border-radius: 999px;
  overflow: hidden;
  margin: 10px 0 8px;
}
.bar > span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #1f6fff, #18a058);
}
.muted { color: var(--muted); margin: 0; font-size: 13px; }
.wave-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.wave-meta { color: var(--muted); font-size: 13px; font-variant-numeric: tabular-nums; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 14px; }
.chip {
  display: inline-flex;
  align-items: center;
  border: 1px solid transparent;
  border-radius: 999px;
  padding: 1px 9px;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.7;
  white-space: nowrap;
}
.chip.dim { opacity: 0.45; }
.chip-todo { color: #5f6c80; background: #f0f3f8; border-color: #d7dee9; }
.chip-doing { color: #1259d6; background: #e9f1ff; border-color: #b9d2ff; }
.chip-review { color: #a16207; background: #fff6e3; border-color: #fde3a7; }
.chip-blocked { color: #c92a2a; background: #ffeded; border-color: #ffc9c9; }
.chip-done { color: #0f7a3d; background: #e7f6ee; border-color: #b7e4ca; }
.table-wrap { overflow-x: auto; border: 1px solid var(--border); border-radius: var(--radius); }
table { width: 100%; border-collapse: collapse; min-width: 820px; }
th, td { padding: 8px 10px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--border); }
th {
  background: #f7faff;
  color: var(--muted);
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}
tbody tr:last-child td { border-bottom: 0; }
tbody tr:hover { background: #f9fbff; }
td.mono { font-family: var(--mono); font-size: 12.5px; white-space: nowrap; }
.footer {
  border-top: 1px solid var(--border);
  background: var(--card);
  padding: 18px 0 24px;
  color: var(--muted);
  font-size: 12.5px;
}
.footer p { margin: 4px 0; }
@media (max-width: 640px) {
  .wrap { width: calc(100% - 24px); }
  .brand h1 { font-size: 19px; }
  .kpi-value { font-size: 22px; }
  .card { padding: 14px; }
}
"""


LANDING_CSS = """
.landing { min-height: 100vh; display: grid; place-items: center; padding: 40px 0; }
.landing-card { max-width: 560px; width: 100%; margin: 0; padding: 40px 32px; text-align: center; }
.landing-card .mark { width: 56px; height: 56px; margin: 0 auto 18px; font-size: 18px; }
.landing-card h1 { margin: 0 0 8px; font-size: 26px; }
.landing-card .lead { margin: 0 0 22px; }
.cta {
  display: inline-block;
  background: var(--primary);
  color: #fff;
  border-radius: var(--radius);
  padding: 10px 22px;
  font-weight: 600;
}
.cta:hover { background: #1857d6; text-decoration: none; }
.landing-card .note { margin: 18px 0 0; font-size: 12.5px; }
"""


@dataclass(frozen=True)
class Task:
    wave: int
    id: str
    title: str
    type: str
    repo: str
    deps: str
    status: str
    owner: str
    pr: str


def parse_tasks(rows: list[dict]) -> list[Task]:
    tasks: list[Task] = []
    for row in rows:
        cells = row["cells"]
        wave = row["wave"]
        if len(cells) != COLUMNS or wave not in WAVES:
            continue
        tasks.append(
            Task(wave, cells[0], cells[1], cells[2], cells[3], cells[4], cells[5], cells[6], cells[7])
        )
    return tasks


def totals(counts: Counter) -> Counter:
    total: Counter = Counter()
    for wave in WAVES:
        for status in STATUSES:
            total[status] += counts[(wave, status)]
    return total


def wave_values(counts: Counter, wave: int) -> dict[str, int]:
    return {status: counts[(wave, status)] for status in STATUSES}


def percent(part: int, whole: int) -> int:
    return round(part * 100 / whole) if whole else 0


def bar_text(pct: int, width: int = BAR_WIDTH) -> str:
    filled = round(pct * width / 100)
    return "█" * filled + "░" * (width - filled) + f" {pct}%"


def last_updated(lines: list[str]) -> str:
    for line in lines:
        if line.startswith("| 最近更新"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) == 2:
                return cells[1]
    return "-"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def html_chip(status: str, count: int | None = None) -> str:
    label = status if count is None else f"{status} {count}"
    dim = " dim" if count == 0 else ""
    return f'<span class="chip chip-{status.lower()}{dim}">{esc(label)}</span>'


def html_bar(pct: int, label: str) -> str:
    return (
        f'<div class="bar" role="progressbar" aria-label="{esc(label)}" '
        f'aria-valuemin="0" aria-valuemax="100" aria-valuenow="{pct}">'
        f'<span style="width: {pct}%"></span></div>'
    )


def render_html(tasks: list[Task], counts: Counter, updated: str) -> str:
    overall = totals(counts)
    task_total = sum(overall.values())
    done_total = overall["DONE"]
    overall_pct = percent(done_total, task_total)

    parts: list[str] = [
        "<!doctype html>",
        '<html lang="zh-CN">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>ClusterPilot 开发进度</title>",
        "<style>",
        CSS.strip(),
        "</style>",
        "</head>",
        "<body>",
        '<header class="hero">',
        '<div class="wrap hero-inner">',
        '<div class="brand">',
        '<span class="mark" aria-hidden="true">CP</span>',
        '<div class="brand-text">',
        "<h1>开发进度</h1>",
        f"<p>由 docs/PROGRESS.md 自动生成 · 最近更新 {esc(updated)}</p>",
        "</div>",
        "</div>",
        '<nav class="repos" aria-label="仓库链接">',
    ]
    for name, url in REPOS:
        parts.append(f'<a href="{esc(url)}">{esc(name)}</a>')
    parts.extend(["</nav>", "</div>", "</header>", '<main class="wrap">'])

    parts.append('<section class="kpis" aria-label="关键指标">')
    parts.append(
        '<div class="kpi kpi-total"><span class="kpi-label">总任务</span>'
        f'<strong class="kpi-value">{task_total}</strong></div>'
    )
    for status in KPI_STATUSES:
        parts.append(
            f'<div class="kpi kpi-{status.lower()}"><span class="kpi-label">{status}</span>'
            f'<strong class="kpi-value">{overall[status]}</strong></div>'
        )
    parts.append("</section>")

    parts.extend(
        [
            '<section class="card overall">',
            f'<div class="row"><h2>总进度</h2><span class="pct">{overall_pct}%</span></div>',
            html_bar(overall_pct, "总进度"),
            f'<p class="muted">{done_total} / {task_total} 项完成 · 数据截至 {esc(updated)}</p>',
            "</section>",
        ]
    )

    head = "".join(f'<th scope="col">{esc(column)}</th>' for column in TABLE_HEAD)
    for wave, title in WAVES.items():
        values = wave_values(counts, wave)
        count = sum(values.values())
        done = values["DONE"]
        pct = percent(done, count)
        parts.extend(
            [
                '<section class="card wave">',
                '<div class="wave-head">',
                f"<h2>{esc(title)}</h2>",
                f'<span class="wave-meta">{count} 项 · {done}/{count} 完成 · {pct}%</span>',
                "</div>",
                html_bar(pct, f"{title} 进度"),
                '<div class="chips">',
            ]
        )
        for status in STATUSES:
            parts.append(html_chip(status, values[status]))
        parts.extend(
            [
                "</div>",
                '<div class="table-wrap">',
                "<table>",
                f"<thead><tr>{head}</tr></thead>",
                "<tbody>",
            ]
        )
        for task in (item for item in tasks if item.wave == wave):
            parts.append(
                "<tr>"
                f'<td class="mono">{esc(task.id)}</td>'
                f"<td>{esc(task.title)}</td>"
                f"<td>{esc(task.type)}</td>"
                f"<td>{esc(task.repo)}</td>"
                f'<td class="mono">{esc(task.deps)}</td>'
                f"<td>{html_chip(task.status)}</td>"
                f"<td>{esc(task.owner)}</td>"
                f'<td class="mono">{esc(task.pr)}</td>'
                "</tr>"
            )
        parts.extend(["</tbody>", "</table>", "</div>", "</section>"])

    parts.extend(
        [
            "</main>",
            '<footer class="footer">',
            '<div class="wrap">',
            f"<p>数据来源：<code>docs/PROGRESS.md</code> · 最近更新 {esc(updated)}</p>",
            "<p>校验：<code>python scripts/check_progress.py</code> · "
            "生成：<code>python scripts/render_progress.py</code> · "
            "过期检查：<code>python scripts/render_progress.py --check</code></p>",
            "<p>ClusterPilot · 面向大数据集群的统一接入、纳管与监控运营平台</p>",
            "</div>",
            "</footer>",
            "</body>",
            "</html>",
        ]
    )
    return "\n".join(parts) + "\n"


def md_cell(value: str) -> str:
    return value.replace("|", "\\|")


def render_markdown(tasks: list[Task], counts: Counter, updated: str) -> str:
    overall = totals(counts)
    task_total = sum(overall.values())
    done_total = overall["DONE"]
    overall_pct = percent(done_total, task_total)

    lines: list[str] = [
        "# ClusterPilot 开发进度看板",
        "",
        "> 由 [`docs/PROGRESS.md`](PROGRESS.md) 自动生成，请勿手改，运行 `scripts/render_progress.py` 重新生成。",
        f"> 最近更新：{updated} · 校验：`python scripts/check_progress.py`",
        "",
        "## 总览",
        "",
        f"**总进度** `{bar_text(overall_pct)}` · {done_total} / {task_total} 完成",
        "",
        "| 指标 | 数值 |",
        "|---|---|",
        f"| 总任务 | {task_total} |",
    ]
    for status in KPI_STATUSES:
        lines.append(f"| {status} | {overall[status]} |")
    lines.extend(["", "| 波次 | 任务数 | 完成 | 进度 |", "|---|---|---|---|"])
    for wave, title in WAVES.items():
        values = wave_values(counts, wave)
        count = sum(values.values())
        done = values["DONE"]
        lines.append(f"| {md_cell(title)} | {count} | {done} | `{bar_text(percent(done, count))}` |")
    lines.append(f"| **合计** | **{task_total}** | **{done_total}** | **`{bar_text(overall_pct)}`** |")

    pie = [(status, overall[status]) for status in STATUSES if overall[status]]
    if pie:
        lines.extend(["", "### 状态分布", "", "```mermaid", "pie showData", "    title 任务状态分布"])
        for status, value in pie:
            lines.append(f'    "{status}" : {value}')
        lines.extend(["```"])

    for wave, title in WAVES.items():
        values = wave_values(counts, wave)
        count = sum(values.values())
        done = values["DONE"]
        lines.extend(
            [
                "",
                f"## {title}",
                "",
                f"**进度** `{bar_text(percent(done, count))}` · {done}/{count} 完成",
                "",
                "| " + " | ".join(TABLE_HEAD) + " |",
                "|" + "---|" * len(TABLE_HEAD),
            ]
        )
        for task in (item for item in tasks if item.wave == wave):
            cells = (task.id, task.title, task.type, task.repo, task.deps, task.status, task.owner, task.pr)
            lines.append("| " + " | ".join(md_cell(cell) for cell in cells) + " |")

    lines.extend(
        [
            "",
            "---",
            "",
            f"数据来源 `docs/PROGRESS.md`（最近更新 {updated}） · 由 `scripts/render_progress.py` 生成，请勿手改。",
            "",
        ]
    )
    return "\n".join(lines)


def render_index() -> str:
    parts: list[str] = [
        "<!doctype html>",
        '<html lang="zh-CN">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>ClusterPilot 开发进度</title>",
        "<style>",
        CSS.strip() + LANDING_CSS,
        "</style>",
        "</head>",
        "<body>",
        '<main class="landing wrap">',
        '<section class="card landing-card">',
        '<span class="mark" aria-hidden="true">CP</span>',
        "<h1>ClusterPilot 开发进度</h1>",
        '<p class="lead muted">面向大数据集群的统一接入、纳管与监控运营平台 · 开发进度入口</p>',
        '<a class="cta" href="progress.html">查看看板 →</a>',
        '<p class="note muted">由 docs/PROGRESS.md 自动生成</p>',
        "</section>",
        "</main>",
        "</body>",
        "</html>",
    ]
    return "\n".join(parts) + "\n"


def normalized(path: Path) -> str | None:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def write(path: Path, content: str) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render progress dashboards from docs/PROGRESS.md")
    parser.add_argument("--check", action="store_true", help="fail if the dashboards are out of date")
    args = parser.parse_args()

    lines = PROGRESS.read_text(encoding="utf-8").splitlines()
    rows = task_rows(lines)
    if not rows:
        print("ERROR no tasks found in docs/PROGRESS.md", file=sys.stderr)
        return 1

    tasks = parse_tasks(rows)
    counts = counts_from(rows)
    updated = last_updated(lines)
    outputs = {
        HTML_OUT: render_html(tasks, counts, updated),
        MARKDOWN_OUT: render_markdown(tasks, counts, updated),
        INDEX_OUT: render_index(),
    }

    if args.check:
        stale = [path for path, content in outputs.items() if normalized(path) != content]
        for path in stale:
            print(f"out of date: {path.relative_to(ROOT).as_posix()}")
        if stale:
            return 1
        print("OK dashboards up to date")
        return 0

    for path, content in outputs.items():
        write(path, content)
        print(f"wrote {path.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
