"""只在审阅本课代码并填写其固定摘要后运行。"""
import hashlib
import io
import itertools
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-23-dp-knapsack.md"
REVIEWED_SHA256 = "0e85935d67cc7ebbbba5163eec34fa0046cff886adb0bd0df6d21e564c168b66"
FENCE = chr(96) * 3


class Day23Tests(unittest.TestCase):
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
        solve = self.ns["knapsack"]
        pool = [(1, 2), (2, 3), (2, 3), (3, 0), (4, 9)]
        for n in range(len(pool) + 1):
            for sample in itertools.combinations(pool, n):
                for capacity in range(9):
                    best = max(
                        sum(v for _, v in chosen)
                        for size in range(n + 1)
                        for chosen in itertools.combinations(sample, size)
                        if sum(w for w, _ in chosen) <= capacity
                    )
                    with self.subTest(sample=sample, capacity=capacity):
                        items = list(sample)
                        actual = solve(items, capacity)
                        self.assertIs(type(actual), int)
                        self.assertEqual(actual, best)
                        self.assertEqual(items, list(sample))

    def test_hand_trace_and_boundary(self):
        solve = self.ns["knapsack"]
        items = [(4, 5), (2, 3), (3, 4)]
        for n, row in (
            (2, [0, 0, 3, 3, 5, 5]),
            (3, [0, 0, 3, 4, 5, 7]),
        ):
            for capacity, expected in enumerate(row):
                with self.subTest(n=n, capacity=capacity):
                    sample = items[:n]
                    self.assertEqual(solve(sample, capacity), expected)
                    self.assertEqual(sample, items[:n])

        self.assertEqual(solve([], 5), 0)
        self.assertEqual(solve(items, 0), 0)
        self.assertEqual(solve([(2, 3)], 4), 3)
        self.assertEqual(solve([(2, 3), (2, 3)], 4), 6)
