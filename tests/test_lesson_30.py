"""只在审阅本课代码并填写其固定摘要后运行。"""
from __future__ import annotations

import hashlib
import io
import random
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-30-review-and-roadmap.md"
REVIEWED_SHA256 = "9647c81ce1ca0c1f321b3b0ed404afe4497f7b114f7d6da104811745ac27cf55"
FENCE = chr(96) * 3


class Day30Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = LESSON.read_text(encoding="utf-8")
        code, = re.findall(rf"^{FENCE}python\n(.*?)^{FENCE}$", text, re.M | re.S)
        if hashlib.sha256(code.encode("utf-8")).hexdigest() != REVIEWED_SHA256:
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

    def test_subarray_sum_against_bruteforce(self):
        brute = self.ns["count_subarrays_bruteforce"]
        fast = self.ns["count_subarrays_prefix_hash"]
        cases = [
            ([], 0),
            ([0, 0, 0], 0),
            ([1, 2], 3),
            ([1, -1, 1, 1], 1),
            ([-1, -1, 1], 0),
        ]
        rng = random.Random(3001)
        for _ in range(60):
            nums = [rng.randint(-4, 4) for _ in range(rng.randrange(25))]
            cases.append((nums, rng.randint(-6, 6)))
        for nums, target in cases:
            with self.subTest(nums=nums, target=target):
                original = nums.copy()
                self.assertEqual(fast(nums, target), brute(nums, target))
                self.assertEqual(nums, original)

    def test_complexity_bands_and_invalid_input(self):
        suggest = self.ns["suggest_complexity"]
        self.assertIn("O(2^n)", suggest(0))
        self.assertIn("O(2^n)", suggest(20))
        self.assertIn("O(n^3)", suggest(500))
        self.assertIn("O(n^2)", suggest(5_000))
        self.assertIn("O(n log n)", suggest(200_000))
        self.assertIn("O(n)", suggest(2_000_000))
        self.assertIn("O(log n)", suggest(2_000_001))
        with self.assertRaises(ValueError):
            suggest(-1)
