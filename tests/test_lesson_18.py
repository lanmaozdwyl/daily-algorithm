"""校验第 18 课已审阅的 Top K 示例、边界和排序结果。"""

import hashlib
import io
import re
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-18-heap-and-priority-queue.md"
REVIEWED_SHA256 = "6e339b183b23d6976c5b47034be62f9fb1d30077151f85f87adcc7ecd5f92cd9"
FENCE = chr(96) * 3


class Day18Tests(unittest.TestCase):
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

    def test_boundary_cases(self):
        top_k = self.ns["top_k"]
        cases = [
            ([], 0, []),
            ([4, 2], 0, []),
            ([-8, -2, -9], 1, [-2]),
            ([-4, -7, -1, -4], 3, [-1, -4, -4]),
            ([5, 1, 5, 5], 2, [5, 5]),
            ([2, 4, 1, 4], 4, [4, 4, 2, 1]),
        ]
        for values, k, expected in cases:
            with self.subTest(values=values, k=k):
                original = values.copy()
                self.assertEqual(top_k(values, k), expected)
                self.assertEqual(values, original)

    def test_invalid_k(self):
        top_k = self.ns["top_k"]
        for k in (True, False, 0.0, 1.5, "1", None):
            with self.subTest(k=k):
                values = [3, 1]
                with self.assertRaises(TypeError):
                    top_k(values, k)
                self.assertEqual(values, [3, 1])

        for values, k in [([], 1), ([3, 1], -1), ([3, 1], 3)]:
            with self.subTest(values=values, k=k):
                original = values.copy()
                with self.assertRaises(ValueError):
                    top_k(values, k)
                self.assertEqual(values, original)

    def test_against_reference(self):
        top_k = self.ns["top_k"]
        for n in range(6):
            for sample in product((-2, 0, 3), repeat=n):
                descending = sorted(sample, reverse=True)
                for k in range(n + 1):
                    with self.subTest(sample=sample, k=k):
                        values = list(sample)
                        self.assertEqual(top_k(values, k), descending[:k])
                        self.assertEqual(tuple(values), sample)
