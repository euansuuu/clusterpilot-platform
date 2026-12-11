#!/usr/bin/env python3
"""Validate docs/PROGRESS.md and keep its status summary in sync.

Usage:
    python scripts/check_progress.py
    python scripts/check_progress.py --fix
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

PROGRESS = Path(__file__).resolve().parents[1] / "docs" / "PROGRESS.md"

WAVES = {
    0: "Wave 0 · 基座",
    1: "Wave 1 · 接入与纳管闭环",
    2: "Wave 2 · 可观测性",
    3: "Wave 3 · 租户运营与权限",
    4: "Wave 4 · 治理与支持",
}
STATUSES = ["TODO", "DOING", "REVIEW", "BLOCKED", "DONE"]
TYPES = {"BE", "FE", "BE+FE", "QA", "INFRA", "DOC", "ARCH", "DOC+FE", "BE+FE+INFRA"}
TASK_RE = re.compile(r"^CP-W(\d)-(\d{2})(?:-(BE|FE|QA))?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DEP_RE = re.compile(r"^W(\d)-\d{2}$")
COLUMNS = 9


def task_rows(lines: list[str]) -> list[dict]:
    rows = []
    wave = None
    for no, line in enumerate(lines, 1):
        heading = re.match(r"^## Wave (\d)", line)
        if heading:
            wave = int(heading.group(1))
        if line.startswith("| CP-"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append({"line": no, "wave": wave, "cells": cells})
    return rows


def counts_from(rows: list[dict]) -> Counter:
    counts: Counter = Counter()
    for row in rows:
        cells = row["cells"]
        if len(cells) != COLUMNS:
            continue
        match = TASK_RE.match(cells[0])
        if match and cells[5] in STATUSES:
            counts[(int(match.group(1)), cells[5])] += 1
    return counts


def summary_from(lines: list[str]) -> dict[int, dict[str, int]]:
    summary: dict[int, dict[str, int]] = {}
    in_section = False
    for line in lines:
        if line.startswith("## 状态汇总"):
            in_section = True
            continue
        if not in_section or not line.startswith("| Wave "):
            continue
        cells = [c.strip().strip("*") for c in line.strip().strip("|").split("|")]
        if len(cells) >= 7 and cells[0].split()[1].isdigit():
            summary[int(cells[0].split()[1])] = dict(zip(STATUSES, map(int, cells[2:7])))
    return summary


def render_summary(counts: Counter) -> list[str]:
    lines = ["| 波次 | 任务数 | TODO | DOING | REVIEW | BLOCKED | DONE |", "|---|---|---|---|---|---|---|"]
    total: Counter = Counter()
    for wave in sorted(WAVES):
        values = [counts[(wave, status)] for status in STATUSES]
        total.update(dict(zip(STATUSES, values)))
        lines.append(f"| Wave {wave} | {sum(values)} | " + " | ".join(map(str, values)) + " |")
    lines.append(f"| **合计** | **{sum(total.values())}** | " + " | ".join(f"**{total[s]}**" for s in STATUSES) + " |")
    return lines


def rewrite_summary(lines: list[str], counts: Counter) -> list[str]:
    out: list[str] = []
    i = 0
    replaced = False
    while i < len(lines):
        line = lines[i]
        if not line.startswith("## 状态汇总"):
            out.append(line)
            i += 1
            continue
        out.append(line)
        i += 1
        while i < len(lines) and not lines[i].startswith("| 波次"):
            out.append(lines[i])
            i += 1
        while i < len(lines) and lines[i].startswith("|"):
            i += 1
        out.extend(render_summary(counts))
        replaced = True
    if not replaced:
        out.extend(["", "## 状态汇总", ""] + render_summary(counts))
    return out


def validate(rows: list[dict], lines: list[str]) -> list[str]:
    errors: list[str] = []
    ids: set[str] = set()
    known_ids = {row["cells"][0] for row in rows if row["cells"]}
    for row in rows:
        cells = row["cells"]
        if len(cells) != COLUMNS:
            errors.append(f"line {row['line']}: expected {COLUMNS} columns, got {len(cells)}")
            continue
        task_id, _, task_type, _, deps, status, _, pr, date = cells
        match = TASK_RE.match(task_id)
        if not match:
            errors.append(f"line {row['line']}: invalid task id {task_id!r}")
        elif row["wave"] is not None and int(match.group(1)) != row["wave"]:
            errors.append(f"line {row['line']}: {task_id} is under Wave {row['wave']} section")
        if task_id in ids:
            errors.append(f"line {row['line']}: duplicate task id {task_id}")
        ids.add(task_id)
        if status not in STATUSES:
            errors.append(f"line {row['line']}: invalid status {status!r}")
        if task_type not in TYPES:
            errors.append(f"line {row['line']}: invalid type {task_type!r}")
        if not DATE_RE.match(date):
            errors.append(f"line {row['line']}: invalid date {date!r}")
        if status == "DONE" and pr == "-":
            errors.append(f"line {row['line']}: DONE task {task_id} needs a PR reference")
        if deps != "-":
            for ref in (part.strip() for part in deps.replace("~", ",").split(",")):
                if not ref:
                    continue
                if not DEP_RE.match(ref):
                    errors.append(f"line {row['line']}: invalid dependency {ref!r}")
                elif f"CP-{ref}" not in known_ids:
                    errors.append(f"line {row['line']}: unknown dependency CP-{ref}")

    actual = counts_from(rows)
    summary = summary_from(lines)
    for wave in sorted(WAVES):
        expected = {status: actual[(wave, status)] for status in STATUSES}
        if summary.get(wave) != expected:
            errors.append(f"summary mismatch for Wave {wave}: file={summary.get(wave)} actual={expected}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate docs/PROGRESS.md")
    parser.add_argument("--fix", action="store_true", help="rewrite the status summary table")
    args = parser.parse_args()

    lines = PROGRESS.read_text(encoding="utf-8").splitlines()
    rows = task_rows(lines)
    if not rows:
        print("ERROR no tasks found in docs/PROGRESS.md", file=sys.stderr)
        return 1

    if args.fix:
        lines = rewrite_summary(lines, counts_from(rows))
        PROGRESS.write_text("\n".join(lines) + "\n", encoding="utf-8")
        rows = task_rows(lines)
        print("summary updated")

    errors = validate(rows, lines)
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    if errors:
        return 1

    print(f"OK {len(rows)} tasks, {len(WAVES)} waves")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
