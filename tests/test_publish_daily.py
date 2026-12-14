"""Offline publisher tests. The files and all Issue data are disposable fixtures."""

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import publish_daily as publisher


REPO = "example/course"
TODAY = "2026-01-07"
README = "前言\r\n<!-- PROGRESS_START -->\n旧表格\n<!-- PROGRESS_END -->\r\n尾注"
CONCEPT = "把列表分为两半，分别求和再相加。例如 [1, 2, 3] 可拆成 [1] 和 [2, 3]。"
CODE = "print(sum([1]) + sum([2, 3]))"
LESSON = f"""# Day 07——分解问题

## 概念和例子
{CONCEPT}

```python
{CODE}
```

## 3. 今日小思考
如果列表为空，求和的结果是多少？
"""


def record(day):
    return {
        "day": day,
        "date": f"2026-01-{day:02d}",
        "issue_number": day + 10,
        "issue_url": f"https://github.com/{REPO}/issues/{day + 10}",
    }


class PublisherCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="lanmao-r1-publisher-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        (self.root / "lessons").mkdir()
        self.readme = self.root / "README.md"
        self.readme.write_bytes(README.encode())
        self.days = [
            {"day": d, "title": f"样本 {d}", "category": "测试", "file": f"lessons/{d}.md"}
            for d in range(1, 10)
        ]
        self.write_index()
        self.history = [record(i) for i in range(1, 7)]
        self.history[0]["notes"] = ["保留学习记录"]
        self.write_state(self.history)
        self.lesson = self.write_lesson(7)
        self.enterContext(patch.object(publisher, "ROOT", self.root))
        self.clock = self.enterContext(patch.object(publisher, "beijing_today", return_value=TODAY))
        self.enterContext(patch.dict(os.environ, GITHUB_TOKEN="mock", GITHUB_REPOSITORY=REPO))
        self.network = self.enterContext(patch("urllib.request.urlopen", side_effect=AssertionError))
        self.api = self.enterContext(patch.object(publisher, "github_request", side_effect=AssertionError))

    def write_index(self):
        (self.root / "curriculum.json").write_text(
            json.dumps({"days": self.days[::-1]}), encoding="utf-8"
        )

    def write_state(self, records, last=None):
        data = {
            "last_published_day": max((r["day"] for r in records), default=0) if last is None else last,
            "published": records,
            "extra": "保留",
        }
        (self.root / "state.json").write_text(json.dumps(data), encoding="utf-8")

    def write_lesson(self, day):
        path = self.root / self.days[day - 1]["file"]
        path.write_text(LESSON.replace("Day 07", f"Day {day:02d}"), encoding="utf-8")
        return path

    def snapshot(self):
        return {p: (p.stat().st_mtime_ns, p.read_bytes())
                for p in self.root.rglob("*") if p.is_file()}

    def invoke(self, *args, expected=0):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = publisher.main(list(args))
        self.assertEqual(result, expected, output.getvalue())
        self.network.assert_not_called()
        return output.getvalue()

    def offline(self, *args, expected=0):
        before = self.snapshot()
        result = self.invoke(*args, expected=expected)
        self.api.assert_not_called()
        self.assertEqual(before, self.snapshot())
        return result


class LocalChecks(PublisherCase):
    def test_missing_first_lesson_blocks_even_with_later_draft(self):
        self.lesson.unlink()
        self.write_lesson(8)
        self.assertIn("Day 07 缺稿", self.offline(expected=1))

    def test_preview_uses_full_temporary_lesson_without_credentials_or_writes(self):
        with patch.dict(os.environ, clear=True):
            preview = self.offline("--dry-run")
            self.assertIn("[Day 07]", preview)
            self.assertIn(LESSON.strip(), preview)
            self.assertEqual(preview.count("### 今日打卡"), 1)
            self.assertIn("- [ ]", preview)

    def test_requested_history_skips_but_preview_checks_the_lesson(self):
        self.assertIn("已发布 #16", self.offline("--day", "6"))
        self.assertIn("Day 06 缺稿", self.offline("--day", "6", "--dry-run", expected=1))
        self.write_lesson(6)
        self.assertIn("[Day 06]", self.offline("--day", "6", "--dry-run"))

    def test_python_is_never_executed_and_later_missing_lessons_do_not_block(self):
        self.lesson.write_text(LESSON.replace(CODE, "raise AssertionError()"), encoding="utf-8")
        self.assertIn("raise AssertionError()", self.offline("--day", "7", "--dry-run"))

    def test_invalid_lesson_stops_before_writes(self):
        for reason, invalid in [
            ("正文为空", "\n "),
            ("Day 标题", LESSON.replace("Day 07", "Day 08")),
            ("通用占位", LESSON.replace(CONCEPT, "搞清楚这个算法/数据结构解决什么问题")),
            ("概念讲解", LESSON.replace(CONCEPT, "略")),
            ("概念讲解", LESSON.replace(CONCEPT, f"<!-- {CONCEPT} -->")),
            ("围栏", LESSON.replace("```python", "```text")),
            ("围栏", LESSON + "\n```python\n"),
            ("示例为空", LESSON.replace(CODE, "   ")),
            ("示例为空", LESSON.replace(CODE, "# TODO")),
            ("语法错误", LESSON.replace(CODE, "return 42")),
            ("语法错误", LESSON + "\n```python\ndef bad(\n```"),
            ("练习", LESSON.partition("## 3.")[0]),
            ("练习", LESSON.partition("如果")[0]),
            ("统一追加", LESSON + publisher.FOOTER),
        ]:
            with self.subTest(reason=reason, invalid=invalid[:40]):
                self.lesson.write_text(invalid, encoding="utf-8")
                self.assertIn(reason, self.offline(expected=1))

    def test_disallow_escaping_or_non_markdown_paths(self):
        link = self.root / "lessons/link.md"
        link.symlink_to(self.lesson)
        for name in ("lessons/link.md", "lessons/../lessons/7.md", str(self.lesson),
                     "README.md", "", None):
            with self.subTest(name=name):
                self.days[6]["file"] = name
                self.write_index()
                self.assertIn("路径无效", self.offline(expected=1))

    def test_invalid_markers_and_missing_readme(self):
        start, end = publisher.PROGRESS_START, publisher.PROGRESS_END
        for text in ("", start, end, end + start, README + end, start + README):
            self.readme.write_text(text, encoding="utf-8")
            self.assertIn("PROGRESS", self.offline(expected=1))
        self.readme.unlink()
        self.assertIn("README.md", self.offline(expected=1))

    def test_state_conflicts(self):
        for bad in [record(1), dict(record(2), issue_number=11), dict(record(2), day=10),
                    dict(record(2), day=True), dict(record(2), date="2025-02-30"),
                    dict(record(2), date="2027-01-01"), dict(record(2), issue_url="wrong")]:
            with self.subTest(bad=bad):
                self.write_state([record(1), bad])
                self.assertIn("state.json", self.offline(expected=1))
        self.write_state(self.history, last=7)
        self.assertIn("矛盾", self.offline(expected=1))

    def test_duplicate_curriculum_day(self):
        self.days.append(self.days[0])
        self.write_index()
        self.assertIn("重复", self.offline(expected=1))

    def test_finished_vs_invalid_argument(self):
        self.clock.return_value = "2026-01-10"
        self.write_state([record(i) for i in range(1, 10)])
        self.assertIn("全部 9 课已发布", self.offline())
        for day in ("-1", "0", "10"):
            self.assertIn("课程表中没有", self.offline("--day", day, expected=1))

    def test_history_with_gaps_and_unsorted_index(self):
        self.clock.return_value = "2026-01-10"
        self.write_state(self.history + [record(9)])
        self.assertIn("[Day 07]", self.offline("--dry-run"))
