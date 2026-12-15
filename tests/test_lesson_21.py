"""只在审阅本课代码并填写其固定摘要后运行。"""
import hashlib
import io
import itertools
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-21-greedy-basics.md"
REVIEWED_SHA256 = "ebecdc3cca1b9c6d510838f022ea2e012ddd13054f094b4f6da07bd939a2c735"
FENCE = chr(96) * 3


class Day21Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = LESSON.read_text(encoding="utf-8")
        code, = re.findall(rf"^{FENCE}python\n(.*?)^{FENCE}$", text, re.M | re.S)
        if hashlib.sha256(code.encode()).hexdigest() != REVIEWED_SHA256:
            raise ValueError("先审阅代码再填写固定摘要，摘要包括末尾换行")
        cls.expected, = re.findall(
            rf"^\*\*预期结果\*\*\s*^{FENCE}text\n(.*?)^{FENCE}$", text, re.M | re.S
        )
        cls.ns = {"__name__": "__main__"}
        output = io.StringIO()
        with redirect_stdout(output):
            exec(compile(code, str(LESSON), "exec", dont_inherit=True), cls.ns)
        cls.actual = output.getvalue()

    def test_output(self):
        self.assertEqual(self.actual, self.expected)

    def test_against_reference(self):
        solve = self.ns["max_meetings"]
        pool = [(0, 2), (2, 3), (1, 4), (0, 1), (1, 2), (1, 2)]
        for n in range(len(pool) + 1):
            for sample in itertools.combinations(pool, n):
                best = 0
                for k in range(n + 1):
                    for chosen in itertools.combinations(sample, k):
                        if all(b <= c or d <= a
                               for (a, b), (c, d) in itertools.combinations(chosen, 2)):
                            best = k
                with self.subTest(sample=sample):
                    intervals = list(reversed(sample))
                    actual = solve(intervals)
                    self.assertIs(type(actual), int)
                    self.assertEqual(actual, best)
                    self.assertEqual(intervals, list(reversed(sample)))

    def test_hand_trace_and_boundary(self):
        solve = self.ns["max_meetings"]
        trace = [(9, 10), (9, 11), (10, 12), (8, 13), (12, 14)]
        for row, count in enumerate([1, 1, 2, 2, 3], start=1):
            with self.subTest(row=row):
                self.assertEqual(solve(trace[:row]), count)

        cases = [
            ("先选最早开始的培训只能排一场", sorted(trace), 3),
            ("首尾相接", [(0, 2), (-4, -2), (-2, 0)], 3),
            ("同一时间结束，均可接上", [(9, 10), (11, 12), (10, 12), (12, 14)], 3),
            ("同一时间结束，只有访谈能接上", [(9, 10), (8, 12), (10, 12), (12, 14)], 3),
            ("全重叠", [(8, 13), (10, 12), (9, 11)], 1),
            ("重复申请", [(9, 10), (9, 10), (10, 12)], 2),
            ("空列表", [], 0),
        ]
        for case, intervals, expected in cases:
            with self.subTest(case=case):
                before = intervals.copy()
                self.assertEqual(solve(intervals), expected)
                self.assertEqual(intervals, before)
