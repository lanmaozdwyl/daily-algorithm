#!/usr/bin/env python3
"""Check one lesson, publish it once and project publication history into README."""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
from collections.abc import Iterator
from http.client import HTTPException
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEIJING = dt.timezone(dt.timedelta(hours=8))
PROGRESS_START = "<!-- PROGRESS_START -->"
PROGRESS_END = "<!-- PROGRESS_END -->"
FOOTER = """

---
### 今日打卡
- [ ] 看完概念与代码示例
- [ ] 亲手运行或默写一遍代码
- [ ] 在下方评论区写下今天的一句话总结，并关闭本 Issue 完成打卡
"""


def beijing_today() -> str:
    return dt.datetime.now(BEIJING).date().isoformat()


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"{path.name} 格式错误：{exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} 应为 JSON 对象")
    return data


def course_index(curriculum: dict) -> dict[int, dict]:
    days = curriculum.get("days")
    if not isinstance(days, list) or not days:
        raise ValueError("curriculum.json 缺少课程列表")
    courses = {}
    for item in days:
        day = item.get("day") if isinstance(item, dict) else None
        if type(day) is not int or day <= 0 or day in courses:
            raise ValueError(f"curriculum.json 课程编号无效或重复：{day}")
        courses[day] = item
    return dict(sorted(courses.items()))


def validate_state(state: dict, courses: dict, today: str) -> dict[int, dict]:
    records = state.get("published")
    if not isinstance(records, list):
        raise ValueError("state.json 缺少 published 数组")
    published = {}
    numbers = set()
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("state.json 发布记录格式错误")
        day, number = record.get("day"), record.get("issue_number")
        if type(day) is not int or day not in courses or day in published:
            raise ValueError(f"state.json 课程编号无效或重复：{day}")
        if type(number) is not int or number <= 0 or number in numbers:
            raise ValueError(f"state.json Issue 编号无效或重复：{number}")
        url, date = record.get("issue_url"), record.get("date")
        if not isinstance(url, str) or not re.fullmatch(
            rf"https://github\.com/[\w.-]+/[\w.-]+/issues/{number}", url
        ):
            raise ValueError(f"state.json Day {day:02d} 的 Issue 链接与编号不符")
        if (not isinstance(date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date)
                or date > today):
            raise ValueError(f"state.json Day {day:02d} 的北京时间日期无效")
        try:
            dt.date.fromisoformat(date)
        except ValueError as exc:
            raise ValueError(f"state.json Day {day:02d} 的日期无效") from exc
        published[day] = record
        numbers.add(number)

    highest = max(published, default=0)
    last = state.get("last_published_day", highest)
    if type(last) is not int or last != highest:
        raise ValueError("state.json 的 last_published_day 与 published 矛盾，请核对")
    return published


def select_day(courses: dict, published: dict, requested: int | None) -> int | None:
    if requested is not None:
        if requested not in courses:
            raise ValueError(f"课程表中没有 Day {requested}")
        return requested
    return min(courses.keys() - published.keys(), default=None)


def lesson_path(root: Path, item: dict) -> Path | None:
    """Unwritten lessons should have plain titles in the table."""
    name = item.get("file")
    if not isinstance(name, str) or not name.startswith("lessons/") or "\\" in name or "\0" in name:
        return None
    rel = Path(name)
    if rel.is_absolute() or rel.suffix != ".md" or ".." in rel.parts:
        return None
    try:
        resolved_root = root.resolve()
        expected = resolved_root / rel
        if expected.resolve() == expected and expected.is_file():
            return expected
    except (OSError, RuntimeError):
        return None
    return None


def check_python(source: str, label: str) -> None:
    try:
        tree = ast.parse(source)
        compile(tree, label, "exec", dont_inherit=True)  # Compile only. Never execute a lesson.
    except SyntaxError as exc:
        raise ValueError(f"{label} Python 示例语法错误（块内第 {exc.lineno} 行）：{exc.msg}") from exc
    if all(isinstance(node, ast.Pass) or
           (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant))
           for node in tree.body):
        raise ValueError(f"{label} Python 示例为空或仅有占位内容")


def validate_lesson(body: str, day: int) -> None:
    label = f"Day {day:02d}"
    if not body:
        raise ValueError(f"{label} 正文为空")
    heading, _, text = body.partition("\n")
    title = re.fullmatch(r"#\s+Day\s+(\d+)(?:[：:—–-]|\s)+\s*\S.*", heading, re.I)
    if not title or int(title[1]) != day:
        raise ValueError(f"{label} 缺少对应的 Day 标题或编号不符")
    if "搞清楚这个算法/数据结构解决什么问题" in text or "不看答案，自己写一遍基础模板" in text:
        raise ValueError(f"{label} 仍是通用占位模板")
    if "### 今日打卡" in text or "<!-- daily-algorithm:" in text:
        raise ValueError(f"{label} 的打卡清单和课程标记由发布程序统一追加")

    # Check every Python fence. Code and comments cannot serve as prose or exercises.
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    prose = []
    block = None
    has_python = False
    for line in text.splitlines():
        if block is None:
            if line.strip().startswith("```"):
                language = line.strip()[3:].strip().lower()
                block = []
            elif not line.lstrip().startswith(">"):
                prose.append(line)
        elif line.strip() == "```":
            if language == "python":
                check_python("\n".join(block), label)
                has_python = True
            block = None
        else:
            block.append(line)
    if block is not None or not has_python:
        raise ValueError(f"{label} 需要完整的 Python 围栏代码块")

    text = "\n".join(prose)
    exercise = re.search(r"^#{2,6}[ \t]+[^\n]*(?:练习|思考)[^\n]*$", text, re.M)
    if not exercise or not re.search(r"^(?!#).*\w", text[exercise.end():], re.M):
        raise ValueError(f"{label} 缺少练习或思考题正文")
    explanation = re.sub(r"^#.*$", "", text[:exercise.start()], flags=re.M)
    if len(re.findall(r"\w", explanation)) < 12:
        raise ValueError(f"{label} 需要具体概念讲解及例子")


def read_lesson(root: Path, item: dict) -> str:
    for key in ("title", "category"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise ValueError(f"Day {item['day']:02d} 缺少 {key}")
    path = lesson_path(root, item)
    if not path:
        raise ValueError(f"Day {item['day']:02d} 缺稿或课程路径无效：{item.get('file')}")
    body = path.read_text(encoding="utf-8-sig").strip()
    validate_lesson(body, item["day"])
    return body


def issue_marker(day: int) -> str:
    return f"<!-- daily-algorithm:day={day} -->"


def render_issue(item: dict, body: str) -> dict:
    return {
        "title": f"[Day {item['day']:02d}] {item['title']}",
        "labels": ["daily-algorithm", item["category"]],
        "body": issue_marker(item["day"]) + "\n\n" + body + FOOTER,
    }


def read_progress(path: Path) -> tuple[str, str]:
    content = path.read_bytes().decode("utf-8")
    lines = {line.strip() for line in content.splitlines()}
    if (any(content.count(mark) != 1 or mark not in lines for mark in (PROGRESS_START, PROGRESS_END))
            or content.index(PROGRESS_START) >= content.index(PROGRESS_END)):
        raise ValueError("README.md 需要唯一、独立成行且顺序正确的 PROGRESS_START / PROGRESS_END 标记")
    before, rest = content.split(PROGRESS_START)
    _, after = rest.split(PROGRESS_END)
    return before, after


def render_progress_table(root: Path, courses: dict, published: dict) -> str:
    lines = [
        f"已发布 **{len(published)} / {len(courses)}** 课。学习完成情况请查看各期 Issue 的打卡记录。",
        "",
        "| 天数 | 分类 | 主题 | 发布状态（北京时间） | Issue |",
        "| :---: | :---: | :--- | :---: | :---: |",
    ]
    for day, item in courses.items():
        title = item.get("title") or "-"
        category = item.get("category") or "-"
        if lesson_path(root, item):
            title = f"[{title}]({item['file']})"
        status, issue = "待发布", "-"
        if entry := published.get(day):
            status = f"已发布 {entry['date']}"
            issue = f"[#{entry['issue_number']}]({entry['issue_url']})"
        lines.append(f"| Day {day:02d} | {category} | {title} | {status} | {issue} |")
    return "\n".join(lines)


def replace_file(path: Path, content: str) -> None:
    # Replace each file atomically so an interruption cannot truncate the history.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(content.encode("utf-8"))
            stream.close()
            tmp.chmod(path.stat().st_mode)
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def sync_readme(root: Path, courses: dict, published: dict, progress: tuple[str, str]) -> None:
    before, after = progress
    table = render_progress_table(root, courses, published)
    readme = f"{before}{PROGRESS_START}\n{table}\n{PROGRESS_END}{after}"
    replace_file(root / "README.md", readme)


def save_progress(root: Path, courses: dict, state: dict, published: dict,
                  progress: tuple[str, str]) -> None:
    current = {**state, "last_published_day": max(published, default=0),
               "published": [published[day] for day in sorted(published)]}
    data = json.dumps(current, ensure_ascii=False, indent=2) + "\n"
    # Save the source of truth last. A failed second replace will still trigger reconciliation.
    sync_readme(root, courses, published, progress)
    replace_file(root / "state.json", data)


def github_request(method: str, url: str, token: str, payload: dict | None = None) -> dict | list:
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
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def ensure_label(repo: str, token: str, name: str) -> None:
    try:
        github_request("POST", f"https://api.github.com/repos/{repo}/labels", token,
                       {"name": name, "color": "0e8a16"})
    except urllib.error.HTTPError as exc:
        if exc.code == 422:
            response = json.load(exc)
            errors = response.get("errors") if isinstance(response, dict) else None
            if isinstance(errors, list) and any(
                isinstance(err, dict) and err.get("code") == "already_exists" for err in errors
            ):
                return
        raise


def list_issues(repo: str, token: str) -> Iterator[dict]:
    # Use the full repository list, not a search index or an open-only label filter.
    url = f"https://api.github.com/repos/{repo}/issues?state=all&sort=created&direction=asc"
    page = 1
    seen = set()
    while True:
        batch = github_request("GET", f"{url}&per_page=100&page={page}", token)
        if not isinstance(batch, list) or len(batch) > 100:
            raise ValueError("Issue 列表格式错误")
        for issue in batch:
            if not isinstance(issue, dict):
                raise ValueError("Issue 分页结果包含非对象")
            number = issue.get("number")
            if type(number) is not int or number <= 0 or number in seen:
                raise ValueError("Issue 分页结果无效或重复")
            seen.add(number)
            if "pull_request" not in issue:
                yield issue
        if len(batch) < 100:
            return
        page += 1


def trusted_authors(repo: str | None = None) -> set[str]:
    authors = {"github-actions[bot]"}
    if isinstance(repo, str) and re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        authors.add(repo.split("/", 1)[0])
    return authors


def issue_day(issue: dict, trusted: set[str] | None = None) -> int | None:
    """Identify official issues from trusted publishers; ignore unrelated third-party issues."""
    title, body = issue.get("title"), issue.get("body") or ""
    if not isinstance(title, str) or not isinstance(body, str):
        raise ValueError("Issue 标题或正文格式错误")
    prefix = re.match(r"^\[Day (\d+)\](?:\s|$)", title)
    markers = re.findall(r"<!-- daily-algorithm:day=(\d+) -->", body)
    has_marker = "<!-- daily-algorithm:" in body
    author = issue.get("user")
    login = author.get("login") if isinstance(author, dict) else None
    number = issue.get("number", "?")
    if not login:
        if prefix or has_marker:
            raise ValueError(f"Issue #{number} 缺少作者信息")
        return None
    allowed = trusted_authors() if trusted is None else trusted
    if login not in allowed:
        return None
    if has_marker:
        if (body.count("<!-- daily-algorithm:") != 1 or len(markers) != 1
                or (prefix and int(prefix[1]) != int(markers[0]))):
            raise ValueError(f"Issue #{number} 的课程标记或作者有歧义")
        return int(markers[0])
    labels = issue.get("labels")
    tagged = isinstance(labels, list) and any(
        isinstance(label, dict) and label.get("name") == "daily-algorithm" for label in labels
    )
    if login == "github-actions[bot]":
        if tagged != bool(prefix):
            raise ValueError(f"机器人 Issue #{number} 的编号标题和课程标签不一致")
        return int(prefix[1]) if prefix else None
    if tagged and prefix:
        return int(prefix[1])
    return None


def issue_record(repo: str, day: int, issue: dict) -> dict:
    number, url = issue.get("number"), issue.get("html_url")
    if (type(number) is not int or number <= 0 or "pull_request" in issue
            or url != f"https://github.com/{repo}/issues/{number}"):
        raise ValueError(f"Day {day:02d} 的 Issue 编号或链接无效")
    created = issue.get("created_at")
    if not isinstance(created, str):
        raise ValueError(f"Issue #{number} 缺少创建时间")
    # Python before 3.11 expects a numeric UTC offset instead of GitHub's trailing Z.
    timestamp = dt.datetime.fromisoformat(created.replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError(f"Issue #{number} 的创建时间缺少时区")
    date = timestamp.astimezone(BEIJING).date().isoformat()
    if date > beijing_today():
        raise ValueError(f"Issue #{number} 的创建时间晚于今天")
    return {"day": day, "date": date, "issue_number": number, "issue_url": url}


def recover_history(repo: str, token: str, courses: dict, published: dict) -> dict[int, dict]:
    """Build a complete candidate snapshot before allowing any local or remote write."""
    allowed = trusted_authors(repo)
    remote = {}
    for issue in list_issues(repo, token):
        day = issue_day(issue, allowed)
        if day is None:
            continue
        if day not in courses:
            raise ValueError(f"Issue #{issue['number']} 的 Day {day} 不在课程表中")
        if day in remote:
            raise ValueError(
                f"Day {day:02d} 匹配多个 Issue：#{remote[day]['issue_number']} 和 #{issue['number']}"
            )
        remote[day] = issue_record(repo, day, issue)
    for day, entry in published.items():
        found = remote.get(day)
        if not found or any(entry[k] != value for k, value in found.items()):
            raise ValueError(f"Day {day:02d} 的历史记录与仓库 Issue 不一致")
    return {day: entry for day, entry in remote.items() if day not in published}


def create_issue(repo: str, token: str, day: int, payload: dict) -> dict:
    for label in payload["labels"]:
        ensure_label(repo, token, label)
    allowed = trusted_authors(repo)
    try:
        issue = github_request("POST", f"https://api.github.com/repos/{repo}/issues", token, payload)
        if (not isinstance(issue, dict) or issue_day(issue, allowed) != day
                or issue_marker(day) not in (issue.get("body") or "")):
            raise ValueError("回执缺少对应课程标识")
        return issue_record(repo, day, issue)
    except (OSError, ValueError, RuntimeError, HTTPException) as exc:
        raise RuntimeError(
            f"Day {day:02d} Issue 创建回执不明，请先核对仓库中已开和已关的 Issue，勿直接重发：{exc}"
        ) from exc


def publish(repo: str, token: str, day: int, payload: dict, automatic: bool,
            courses: dict, published: dict) -> dict[int, dict]:
    try:
        recovered = recover_history(repo, token, courses, published)
    except (OSError, ValueError, RuntimeError, HTTPException) as exc:
        raise RuntimeError(f"Issue 查询或比对失败，请人工核对：{exc}") from exc

    for entry in recovered.values():
        print(f"找到 Day {entry['day']:02d} 已有 Issue #{entry['issue_number']}，复用原记录。")
    if day in recovered:
        return recovered
    # The last push might have failed after a different, manually selected day.
    today = beijing_today()
    if automatic and any(entry["date"] == today for entry in recovered.values()):
        print(f"北京时间 {today} 已有发布，只恢复进度。")
        return recovered

    entry = create_issue(repo, token, day, payload)
    if any(old["issue_number"] == entry["issue_number"]
           for old in (*published.values(), *recovered.values())):
        raise ValueError("创建回执中的 Issue 编号与历史重复，请人工核对")
    print(f"已创建 Day {day:02d}：{entry['issue_url']}")
    return {**recovered, day: entry}


def run(root: Path, requested: int | None, dry_run: bool, sync_readme_only: bool = False) -> None:
    if sync_readme_only and (requested is not None or dry_run):
        raise ValueError("--sync-readme 不能与 --day 或 --dry-run 同时使用")
    today = beijing_today()
    courses = course_index(load_json(root / "curriculum.json"))
    state = load_json(root / "state.json")
    published = validate_state(state, courses, today)
    progress = read_progress(root / "README.md")
    if sync_readme_only:
        sync_readme(root, courses, published, progress)
        print(f"已同步 README 进度表（{len(published)} / {len(courses)} 课）。")
        return
    day = select_day(courses, published, requested)
    if day is None:
        print(f"全部 {len(courses)} 课已发布。")
        return
    if not dry_run:
        if day in published:
            print(f"Day {day:02d} 已发布 #{published[day]['issue_number']}，跳过。")
            return
        if requested is None and any(p["date"] == today for p in published.values()):
            print(f"北京时间 {today} 已有发布，跳过自动推进。")
            return

    item = courses[day]
    payload = render_issue(item, read_lesson(root, item))
    if dry_run:
        print(f"[DRY RUN] Title: {payload['title']}")
        print(f"[DRY RUN] Labels: {payload['labels']}")
        print(payload["body"])
        return

    token = os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("需要 GITHUB_TOKEN 和有效的 GITHUB_REPOSITORY")
    changes = publish(repo, token, day, payload, requested is None, courses, published)
    try:
        save_progress(root, courses, state, {**published, **changes}, progress)
    except OSError as exc:
        raise RuntimeError(f"进度保存失败，请核对已有 Issue 后重跑恢复：{exc}") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="发布每日算法课，默认按北京时间每天补最早一课")
    parser.add_argument("--day", type=int, help="单独发布指定课，已发则跳过")
    parser.add_argument("--dry-run", action="store_true", help="仅离线检查并预览，包括已发课程")
    parser.add_argument("--sync-readme", action="store_true", help="仅根据当前 state.json 重建 README 进度表")
    args = parser.parse_args(argv)
    try:
        run(ROOT, args.day, args.dry_run, sync_readme_only=args.sync_readme)
    except (ValueError, OSError, RuntimeError, HTTPException) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
