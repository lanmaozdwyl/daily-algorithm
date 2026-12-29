"""Smoke-test all 30 lessons in curriculum order on the active Python interpreter."""
from __future__ import annotations

import io
import json
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts import publish_daily as publisher


ROOT = Path(__file__).resolve().parents[1]
FENCE = chr(96) * 3


class AllLessonsSmokeTests(unittest.TestCase):
    def test_all_30_lessons_exist_validate_and_execute_independently(self):
        curriculum = json.loads((ROOT / "curriculum.json").read_text(encoding="utf-8"))
        days = curriculum["days"]
        self.assertEqual(len(days), 30)

        for item in days:
            day = item["day"]
            with self.subTest(day=day, file=item["file"]):
                body = publisher.read_lesson(ROOT, item)
                heading = body.splitlines()[0]
                self.assertEqual(heading, f"# Day {day:02d}：{item['title']}")

                py_blocks = re.findall(rf"^{FENCE}python\n(.*?)^{FENCE}$", body, re.M | re.S)
                self.assertGreaterEqual(len(py_blocks), 1)
                outputs = []
                for idx, code in enumerate(py_blocks, start=1):
                    ns = {"__name__": "__main__"}
                    buf = io.StringIO()
                    with redirect_stdout(buf):
                        exec(compile(code, f"{item['file']}#block{idx}", "exec", dont_inherit=True), ns)
                    outputs.append(buf.getvalue())

                expected_blocks = re.findall(
                    rf"^\*\*预期结果\*\*\s*^{FENCE}text\n(.*?)^{FENCE}$", body, re.M | re.S
                )
                if day >= 6:
                    self.assertEqual(len(py_blocks), 1)
                    self.assertEqual(len(expected_blocks), 1)
                    self.assertEqual(outputs[0], expected_blocks[0])
