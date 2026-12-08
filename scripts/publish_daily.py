#!/usr/bin/env python3
"""Publish the next daily algorithm lesson as a GitHub Issue and update README progress."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CURRICULUM_PATH = ROOT / "curriculum.json"
STATE_PATH = ROOT / "state.json"
README_PATH = ROOT / "README.md"

PROGRESS_START = "<!-- PROGRESS_START -->"
PROGRESS_END = "<!-- PROGRESS_END -->"


def load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: pathlib.Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_fallback_lesson(item: dict) -> str:
    day = item["day"]
    title = item["title"]
    category = item["category"]
    summary = item["summary"]
    return f"""# Day {day:02d}：{title}

> 分类：`{category}` · 预计学习时间：20 分钟

## 今日目标

{summary}

## 建议学习步骤

1. **理解核心概念**：搞清楚这个算法/数据结构解决什么问题，它的核心思想是什么。
2. **手写 Python 实现**：不看答案，自己写一遍基础模板并跑通测试用例。
3. **分析复杂度**：写出时间复杂度与空间复杂度，并思考有没有边界情况。
4. **打卡复盘**：学完后在本 Issue 下方留言写下你的收获，并关闭 Issue 完成今日打卡！
"""


def github_request(method: str, url: str, token: str, payload: dict | None = None) -> dict:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "daily-algorithm-bot",
    }
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API {method} {url} failed ({exc.code}): {body}") from exc


def ensure_label(repo: str, token: str, name: str, color: str = "0e8a16") -> None:
    url = f"https://api.github.com/repos/{repo}/labels"
    try:
        github_request("POST", url, token, {"name": name, "color": color})
    except RuntimeError as exc:
        if "(422)" not in str(exc):
            raise


def create_issue(repo: str, token: str, title: str, body: str, labels: list[str]) -> dict:
    for label in labels:
        ensure_label(repo, token, label)
    url = f"https://api.github.com/repos/{repo}/issues"
    return github_request(
        "POST",
        url,
        token,
        {"title": title, "body": body, "labels": labels},
    )


def render_progress_table(curriculum: dict, state: dict) -> str:
    published_map = {entry["day"]: entry for entry in state.get("published", [])}
    total = len(curriculum["days"])
    done = len(published_map)

    lines = [
        f"当前进度：**{done} / {total}** 天",
        "",
        "| 天数 | 分类 | 主题 | 状态 | Issue |",
        "| :---: | :---: | :--- | :---: | :---: |",
    ]
    for item in curriculum["days"]:
        day = item["day"]
        entry = published_map.get(day)
        lesson_path = ROOT / item["file"]
        title_cell = (
            f"[{item['title']}]({item['file']})" if lesson_path.exists() else item["title"]
        )
        if entry:
            status = f"✅ {entry['date']}"
            issue_cell = (
                f"[#{entry['issue_number']}]({entry['issue_url']})"
                if entry.get("issue_url")
                else "-"
            )
        else:
            status = "⬜ 待学习"
            issue_cell = "-"
        lines.append(f"| Day {day:02d} | {item['category']} | {title_cell} | {status} | {issue_cell} |")

    return "\n".join(lines)


def update_readme(curriculum: dict, state: dict) -> None:
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")
    if PROGRESS_START not in content or PROGRESS_END not in content:
        return
    before = content.split(PROGRESS_START)[0]
    after = content.split(PROGRESS_END)[1]
    table = render_progress_table(curriculum, state)
    updated = f"{before}{PROGRESS_START}\n{table}\n{PROGRESS_END}{after}"
    README_PATH.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish daily algorithm lesson")
    parser.add_argument("--day", type=int, default=None, help="Publish a specific day number")
    parser.add_argument("--dry-run", action="store_true", help="Preview without calling GitHub API")
    args = parser.parse_args()

    curriculum = load_json(CURRICULUM_PATH)
    state = load_json(STATE_PATH)

    next_day = args.day if args.day is not None else state.get("last_published_day", 0) + 1
    day_map = {item["day"]: item for item in curriculum["days"]}

    if next_day not in day_map:
        print(f"All {len(curriculum['days'])} days have been published (requested day {next_day}).")
        return 0

    item = day_map[next_day]
    lesson_path = ROOT / item["file"]
    body = lesson_path.read_text(encoding="utf-8") if lesson_path.exists() else build_fallback_lesson(item)

    footer = (
        "\n\n---\n"
        "### 今日打卡\n"
        "- [ ] 看完概念与代码示例\n"
        "- [ ] 亲手运行或默写一遍代码\n"
        "- [ ] 在下方评论区写下今天的一句话总结，并关闭本 Issue 完成打卡\n"
    )
    issue_title = f"[Day {next_day:02d}] {item['title']}"
    issue_body = body.strip() + footer
    labels = ["daily-algorithm", item["category"]]

    if args.dry_run:
        print(f"[DRY RUN] Title: {issue_title}")
        print(f"[DRY RUN] Labels: {labels}")
        print(f"[DRY RUN] Body length: {len(issue_body)} chars")
        return 0

    token = os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        print("Error: GITHUB_TOKEN and GITHUB_REPOSITORY must be set.", file=sys.stderr)
        return 1

    issue = create_issue(repo, token, issue_title, issue_body, labels)
    beijing_tz = dt.timezone(dt.timedelta(hours=8))
    today_str = dt.datetime.now(beijing_tz).strftime("%Y-%m-%d")

    state["last_published_day"] = max(state.get("last_published_day", 0), next_day)
    state.setdefault("published", [])
    state["published"] = [p for p in state["published"] if p["day"] != next_day]
    state["published"].append(
        {
            "day": next_day,
            "date": today_str,
            "issue_number": issue["number"],
            "issue_url": issue["html_url"],
        }
    )
    state["published"].sort(key=lambda x: x["day"])

    save_json(STATE_PATH, state)
    update_readme(curriculum, state)
    print(f"Published Day {next_day:02d}: {issue['html_url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
