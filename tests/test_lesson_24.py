"""只在审阅本课代码并填写其固定摘要后运行。"""
from __future__ import annotations

import functools
import hashlib
import io
import itertools
import random
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-24-dp-subsequence.md"
REVIEWED_SHA256 = "ca3fbbd0a3223449680be96f208297743d146d8b446c49cb4aa5ecccbd3a4ea1"
FENCE = chr(96) * 3


class Day24Tests(unittest.TestCase):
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

    def test_lis_against_bruteforce_and_fast(self):
        lis_dp = self.ns["longest_increasing_subsequence"]
        lis_fast = self.ns["longest_increasing_subsequence_fast"]
        rng = random.Random(2401)
        samples = [
            [],
            [7],
            [5, 5, 5, 5],
            [9, 7, 5, 3, 1],
            [1, 2, 3, 4, 5],
            [10, 9, 2, 5, 3, 7, 101, 18],
            [-3, -2, -2, 0, -1, 4],
        ]
        for _ in range(40):
            samples.append([rng.randint(-5, 6) for _ in range(rng.randrange(11))])
        for sample in samples:
            best = 0
            for mask in range(1, 1 << len(sample)):
                subseq = [sample[i] for i in range(len(sample)) if mask & (1 << i)]
                if all(subseq[i] < subseq[i + 1] for i in range(len(subseq) - 1)):
                    best = max(best, len(subseq))
            with self.subTest(sample=sample):
                original = sample.copy()
                self.assertEqual(lis_dp(sample), best)
                self.assertEqual(lis_fast(sample), best)
                self.assertEqual(sample, original)

    def test_edit_distance_against_memoized_recursion(self):
        distance = self.ns["edit_distance"]

        def reference(a: str, b: str) -> int:
            @functools.lru_cache(maxsize=None)
            def solve(i: int, j: int) -> int:
                if i == 0:
                    return j
                if j == 0:
                    return i
                if a[i - 1] == b[j - 1]:
                    return solve(i - 1, j - 1)
                return 1 + min(solve(i - 1, j), solve(i, j - 1), solve(i - 1, j - 1))

            return solve(len(a), len(b))

        pairs = [
            ("", ""),
            ("abc", ""),
            ("", "xyz"),
            ("same", "same"),
            ("cat", "cut"),
            ("horse", "ros"),
            ("intention", "execution"),
            ("算法", "算盘法"),
        ]
        for a, b in itertools.product(("", "a", "ab", "ba", "aba"), repeat=2):
            pairs.append((a, b))
        for a, b in pairs:
            with self.subTest(a=a, b=b):
                self.assertEqual(distance(a, b), reference(a, b))
                self.assertEqual(distance(a, b), distance(b, a))
