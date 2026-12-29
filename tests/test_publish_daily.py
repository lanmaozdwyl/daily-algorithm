"""Offline publisher tests. The files and all Issue data are disposable fixtures."""

import contextlib
import io
import json
import os
import tempfile
import unittest
import urllib.error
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
        mocks = contextlib.ExitStack()
        self.addCleanup(mocks.close)
        mocks.enter_context(patch.object(publisher, "ROOT", self.root))
        self.clock = mocks.enter_context(patch.object(publisher, "beijing_today", return_value=TODAY))
        mocks.enter_context(patch.dict(os.environ, GITHUB_TOKEN="mock", GITHUB_REPOSITORY=REPO))
        self.network = mocks.enter_context(patch("urllib.request.urlopen", side_effect=AssertionError))
        self.api = mocks.enter_context(patch.object(publisher, "github_request", side_effect=AssertionError))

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

    def test_unfinished_future_metadata_does_not_block_current_lesson(self):
        self.days[7] = {"day": 8}
        self.write_index()
        self.assertIn("Day 07", self.offline("--dry-run"))
        self.assertIn("缺少 title", self.offline("--day", "8", expected=1))
        self.days[7]["title"] = "样本 8"
        self.write_index()
        self.assertIn("缺少 category", self.offline("--day", "8", expected=1))

    def test_invalid_markers_and_missing_readme(self):
        start, end = publisher.PROGRESS_START, publisher.PROGRESS_END
        for text in ("", start, end, end + start, README + end, start + README, "正文" + start + end):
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
        self.assertIn("全部 9 课已发布", self.offline("--dry-run"))
        self.assertIn("已发布 #19", self.offline("--day", "9"))
        for day in ("-1", "0", "10"):
            self.assertIn("课程表中没有", self.offline("--day", day, expected=1))

    def test_sync_readme_updates_table_without_touching_state_or_network(self):
        state_path = self.root / "state.json"
        before_state = state_path.read_bytes()
        with patch.dict(os.environ, clear=True):
            output = self.invoke("--sync-readme")
        self.api.assert_not_called()
        self.assertIn("6 / 9", output)
        self.assertEqual(state_path.read_bytes(), before_state)
        text = self.readme.read_text(encoding="utf-8")
        self.assertIn("已发布 **6 / 9**", text)
        self.assertIn("[样本 7](lessons/7.md)", text)
        self.assertIn("[#16](https://github.com/example/course/issues/16)", text)
        self.assertIn("--sync-readme 不能与", self.offline("--sync-readme", "--dry-run", expected=1))
        self.assertIn("--sync-readme 不能与", self.offline("--sync-readme", "--day", "7", expected=1))

    def test_symlinked_root_is_allowed_while_lesson_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="lanmao-sym-") as symdir:
            link_root = Path(symdir) / "repo-link"
            link_root.symlink_to(self.root, target_is_directory=True)
            resolved = publisher.lesson_path(link_root, self.days[6])
            self.assertIsNotNone(resolved)
            self.assertEqual(resolved, self.lesson.resolve())
            inner_link = self.root / "lessons/inner-link.md"
            inner_link.symlink_to(self.lesson)
            bad_item = dict(self.days[6], file="lessons/inner-link.md")
            self.assertIsNone(publisher.lesson_path(link_root, bad_item))

    def test_history_with_gaps_and_unsorted_index(self):
        self.clock.return_value = "2026-01-10"
        self.write_state(self.history + [record(9)])
        self.assertIn("[Day 07]", self.offline("--dry-run"))


def old_issue(day, number=None):
    number = number or day + 10
    return {
        "number": number,
        "html_url": f"https://github.com/{REPO}/issues/{number}",
        "title": f"[Day {day:02d}] 旧标题",
        "user": {"login": "github-actions[bot]"},
        "body": "历史正文\n- [x] 打卡",
        "labels": [{"name": "daily-algorithm"}, {"name": "测试"}],
        "created_at": record(day)["date"] + "T00:00:00Z",
        "state": "open",
    }


class IssueChecks(PublisherCase):
    def setUp(self):
        super().setUp()
        self.issues = [old_issue(i) for i in range(1, 7)]
        self.created = []
        self.api.side_effect = self.github
        self.base = f"https://api.github.com/repos/{REPO}"
        self.state_path = self.root / "state.json"

    def github(self, method, url, token, payload=None):
        self.assertEqual(token, "mock")
        if method == "GET":
            self.assertTrue(url.startswith(self.base + "/issues?"))
            self.assertIn("state=all", url)
            self.assertIn("per_page=100", url)
            offset = (int(url.rsplit("page=", 1)[1]) - 1) * 100
            return self.issues[offset:offset + 100]
        self.assertEqual(method, "POST")
        if url == self.base + "/labels":
            return {"name": payload["name"]}
        self.assertEqual(url, self.base + "/issues")
        issue = {
            **old_issue(7, 72 + len(self.created)),
            **payload,
            "created_at": self.clock.return_value + "T00:00:00Z",
            "labels": [{"name": label} for label in payload["labels"]],
        }
        self.issues.append(issue)
        self.created.append(issue)
        return issue

    def state(self):
        return json.loads(self.state_path.read_text(encoding="utf-8"))

    def assert_read_only(self, before):
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.created)
        self.assertTrue(self.api.called)
        self.assertTrue(all(c.args[0] == "GET" for c in self.api.call_args_list))

    def test_publish_seven_maintains_history_table_and_one_checklist(self):
        self.assertIn("已创建 Day 07", self.invoke())
        issue, = self.created
        self.assertIn("<!-- daily-algorithm:day=7 -->", issue["body"])
        self.assertEqual(issue["body"].count("### 今日打卡"), 1)
        self.assertIn(LESSON.strip(), issue["body"])
        self.assertEqual(issue["labels"], [{"name": "daily-algorithm"}, {"name": "测试"}])
        self.assertEqual(self.state(), {
            "last_published_day": 7, "extra": "保留",
            "published": self.history + [dict(record(7), issue_number=72, issue_url=issue["html_url"])],
        })
        text = self.readme.read_bytes().decode()
        self.assertTrue(text.startswith("前言\r\n<!-- PROGRESS_START -->\n"))
        self.assertTrue(text.endswith("\n<!-- PROGRESS_END -->\r\n尾注"))
        self.assertIn("已发布 **7 / 9**", text)
        self.assertIn(f"[#72]({issue['html_url']})", text)
        self.assertIn("[样本 7](lessons/7.md)", text)
        self.assertIn("样本 8 | 待发布", text)
        self.assertNotIn("已学习", text)
        self.assertNotIn("✅", text)
        self.assertLess(text.index("Day 01"), text.index("Day 09"))

    def test_first_ever_publication(self):
        self.issues.clear()
        self.write_state([])
        self.write_lesson(1)
        self.assertIn("Day 01", self.invoke())
        self.assertEqual(self.state()["last_published_day"], 1)

    def test_same_day_retries_and_next_day_block_at_first_missing(self):
        self.invoke()
        self.api.reset_mock()
        self.assertIn("跳过自动", self.offline())
        self.assertIn("已发布 #72", self.offline("--day", "7"))
        self.clock.return_value = "2026-01-08"
        self.write_lesson(9)
        self.assertIn("Day 08 缺稿", self.offline(expected=1))
        self.assertEqual(len(self.created), 1)
        self.write_lesson(8)
        self.assertIn("已创建 Day 08", self.invoke())
        self.assertEqual(len(self.created), 2)

    def test_explicit_jump_even_after_today_then_fill_earliest_hole(self):
        self.write_lesson(9)
        self.invoke()
        self.assertIn("Day 09", self.invoke("--day", "9"))
        self.assertEqual(self.state()["last_published_day"], 9)
        self.clock.return_value = "2026-01-08"
        self.write_lesson(8)
        self.assertIn("Day 08", self.invoke())
        self.assertEqual([e["day"] for e in self.state()["published"]], list(range(1, 10)))
        self.assertEqual(self.state()["last_published_day"], 9)
        self.assertEqual(len(self.created), 3)

    def test_closed_legacy_bot_issue_on_page_two_preserves_original_beijing_date(self):
        self.issues += [dict(old_issue(7, n), pull_request={}) for n in range(100, 194)]
        closed = dict(old_issue(7, 207), state="closed", created_at="2026-01-06T16:00:00Z")
        self.issues.append(closed.copy())
        self.clock.return_value = "2026-01-09"
        self.assertIn("复用", self.invoke())
        self.assertEqual(self.api.call_count, 2)
        self.assertEqual(self.issues[-1], closed)
        self.assertFalse(self.created)
        self.assertEqual(self.state()["published"][-1],
                         dict(record(7), issue_number=207, issue_url=closed["html_url"]))

    def test_discarded_commit_reuses_renamed_closed_issue_and_original_date(self):
        original = self.snapshot()
        self.invoke()
        self.assertEqual(len(self.created), 1)
        # Emulate a fresh checkout after the runner lost its commit or could not push.
        for path, (_, content) in original.items():
            path.write_bytes(content)
        issue = self.created[0]
        issue.update(state="closed", title="已完成的课", labels=[], body=issue["body"] + "\n打卡")
        self.clock.return_value = "2026-01-08"
        self.assertIn("复用", self.invoke())
        self.assertEqual(len(self.created), 1)
        self.assertEqual(self.state()["published"][-1]["date"], TODAY)
        self.assertEqual(self.state()["published"][-1]["issue_number"], 72)
        self.assertIn("打卡", issue["body"])
        self.assertEqual(issue["state"], "closed")
        self.write_lesson(8)
        self.assertIn("已创建 Day 08", self.invoke())

    def test_retry_preserves_fresh_checkout_with_newer_progress_and_notes(self):
        self.invoke()
        self.clock.return_value = "2026-01-08"
        self.issues.append(old_issue(8))
        newer = dict(record(8), notes=["新进度"])
        self.write_state(self.history + [newer])
        self.readme.write_bytes(("新增说明\n" + README).encode())
        self.assertIn("复用", self.invoke("--day", "7"))
        entries = self.state()["published"]
        self.assertEqual(entries[-1], newer)
        self.assertEqual(entries[-2]["issue_number"], 72)
        self.assertEqual(self.state()["last_published_day"], 8)
        self.assertEqual(len(self.created), 1)
        self.assertTrue(self.readme.read_bytes().decode().startswith("新增说明\n"))
        self.assertIn("[#18]", self.readme.read_text(encoding="utf-8"))

    def test_a_failed_manual_jump_is_recovered_before_auto_advances(self):
        self.write_lesson(9)
        self.invoke("--day", "9")
        self.write_state(self.history)
        self.assertIn("只恢复进度", self.invoke())
        self.assertEqual(len(self.created), 1)
        self.assertEqual(self.state()["published"][-1]["day"], 9)
        self.clock.return_value = "2026-01-08"
        self.assertIn("已创建 Day 07", self.invoke())
        self.assertEqual([e["day"] for e in self.state()["published"]][-2:], [7, 9])

    def test_timeout_after_create_does_not_retry_post(self):
        def lose_receipt(*args):
            result = self.github(*args)
            if self.created:
                raise TimeoutError("response lost")
            return result

        before = self.snapshot()
        self.api.side_effect = lose_receipt
        self.assertIn("回执不明", self.invoke(expected=1))
        self.assertEqual(before, self.snapshot())
        self.assertEqual(len(self.created), 1)
        self.api.side_effect = self.github
        self.assertIn("复用", self.invoke())
        self.assertIn("跳过", self.invoke())
        self.assertEqual(len(self.created), 1)
        self.assertEqual(self.state()["last_published_day"], 7)
        self.assertEqual(len(self.state()["published"]), 7)

    def test_unconfirmed_receipt_does_not_save_or_attempt_again(self):
        before = self.snapshot()
        for bad in (None, {}, {"number": 72}, dict(old_issue(7), created_at="invalid"),
                    dict(old_issue(7), html_url="wrong"), old_issue(8), old_issue(7, 12)):
            with self.subTest(bad=bad):
                self.api.reset_mock()
                if isinstance(bad, dict):
                    bad["body"] = "<!-- daily-algorithm:day=7 -->"
                self.api.side_effect = [self.issues, {}, {}, bad]
                self.assertIn("核对", self.invoke(expected=1))
                self.assertEqual(before, self.snapshot())
                self.assertEqual(self.api.call_count, 4)

    def test_failure_between_readme_and_state_leaves_recoverable_history(self):
        original = self.state_path.read_bytes()
        original_replace = Path.replace

        def fail_state(path, target):
            if target == self.state_path:
                raise OSError("disk full")
            return original_replace(path, target)

        with patch.object(Path, "replace", fail_state):
            self.assertIn("进度保存失败", self.invoke(expected=1))
        self.assertEqual(original, self.state_path.read_bytes())
        self.assertIn("复用", self.invoke())
        self.assertEqual(len(self.created), 1)
        self.assertEqual(self.state()["published"][-1]["issue_number"], 72)
        self.assertEqual(self.readme.read_text(encoding="utf-8").count("[#72]"), 1)

    def test_multiple_matches_across_pages_stop_before_any_writes(self):
        before = self.snapshot()
        self.issues.append(old_issue(7))
        self.issues += [dict(old_issue(7, n), pull_request={}) for n in range(100, 193)]
        self.issues.append(dict(old_issue(7, 312), state="closed"))
        self.assertIn("多个 Issue", self.invoke(expected=1))
        self.assert_read_only(before)

    def test_legacy_course_with_edited_title_stops_for_review(self):
        before = self.snapshot()
        self.issues.append(dict(old_issue(7), title="已改标题"))
        self.assertIn("人工核对", self.invoke(expected=1))
        self.assert_read_only(before)

    def test_publication_ignores_incomplete_later_entry_in_the_progress_table(self):
        self.days[7] = {"day": 8}
        self.write_index()
        self.assertIn("已创建 Day 07", self.invoke())
        self.assertIn("| Day 08 | - | - | 待发布 | - |", self.readme.read_text(encoding="utf-8"))

    def test_an_unrelated_human_title_is_not_legacy_evidence(self):
        self.issues.append(dict(old_issue(7, 311), user={"login": "a-learner"}))
        self.assertIn("已创建 Day 07", self.invoke())
        self.assertEqual(len(self.created), 1)

    def test_history_disagrees_with_remote_or_marker_conflicts(self):
        before = self.snapshot()
        for bad in [old_issue(6, 22), dict(old_issue(6), created_at="2026-01-01T00:00:00Z"),
                    dict(old_issue(6), labels=[]), dict(old_issue(6), created_at="bad"),
                    dict(old_issue(6), user=None), dict(old_issue(6), created_at="2026-01-12T00:00Z"),
                    dict(old_issue(6), body="<!-- daily-algorithm:day=7 -->")]:
            with self.subTest(bad=bad):
                self.issues[5] = bad
                self.assertIn("人工核对", self.invoke(expected=1))
                self.assert_read_only(before)
        self.issues.pop()
        self.assertIn("不一致", self.invoke(expected=1))
        self.assert_read_only(before)

    def test_failed_or_incomplete_pagination_cannot_prove_absence(self):
        before = self.snapshot()
        page = self.issues + [dict(old_issue(7, n), pull_request={}) for n in range(100, 194)]
        for responses in ([TimeoutError()], [None], [[None]], [page, page], [page, {}], [page, OSError()]):
            self.api.side_effect = responses
            self.assertIn("查询或比对失败", self.invoke(expected=1))
            self.assert_read_only(before)

    def test_only_already_existing_label_is_ignored(self):
        def label_error(code):
            content = json.dumps({"errors": [{"code": code}]}).encode()
            return urllib.error.HTTPError(self.base, 422, "Validation Failed", {}, io.BytesIO(content))

        before = self.snapshot()
        self.api.side_effect = [self.issues, label_error("invalid")]
        self.assertIn("422", self.invoke(expected=1))
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.api.call_count, 2)

        def existing_label(*args):
            if args[1].endswith("/labels"):
                raise label_error("already_exists")
            return self.github(*args)

        self.api.side_effect = existing_label
        self.assertIn("已创建 Day 07", self.invoke())
        self.assertEqual(len(self.created), 1)

    def test_unexpected_author_or_malformed_marker_does_not_trigger_a_new_post(self):
        before = self.snapshot()
        marker = "<!-- daily-algorithm:day=7 -->"
        for marked in (
            dict(old_issue(7), body=marker + marker),
            dict(old_issue(7), body="<!-- daily-algorithm:day=wrong -->"),
            dict(old_issue(7), user=None, body=marker),
        ):
            self.api.side_effect = [self.issues + [marked]]
            self.assertIn("歧义" if marked["user"] else "缺少作者", self.invoke(expected=1))
            self.assert_read_only(before)

    def test_untrusted_issue_with_marker_is_ignored(self):
        marker = "<!-- daily-algorithm:day=7 -->"
        self.issues.append(dict(old_issue(7, 301), user={"login": "stranger"}, body=marker))
        self.issues.append(dict(
            old_issue(7, 302),
            user={"login": "another-user"},
            body="<!-- daily-algorithm:day=broken -->" + marker,
        ))
        self.assertIn("已创建 Day 07", self.invoke())
        self.assertEqual(len(self.created), 1)

    def test_repo_owner_issue_is_trusted_only_when_marked_or_labeled(self):
        marker = "<!-- daily-algorithm:day=7 -->"
        self.issues.append(dict(
            old_issue(7, 303),
            title="普通讨论帖",
            labels=[],
            user={"login": "example"},
            body="没有课程标记的讨论",
        ))
        owner_course = dict(
            old_issue(7, 304),
            user={"login": "example"},
            body=marker,
            created_at="2026-01-07T00:00:00Z",
        )
        self.issues.append(owner_course)
        self.assertIn("复用", self.invoke())
        self.assertFalse(self.created)
        self.assertEqual(self.state()["published"][-1]["issue_number"], 304)
