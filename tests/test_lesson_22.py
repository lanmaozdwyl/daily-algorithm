"""只在审阅本课代码并填写其固定摘要后运行。"""
import hashlib
import io
import itertools
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-22-dp-intro.md"
REVIEWED_SHA256 = "f9ee4145fb0cfa27fbc924f3c2eee93765193f3ef0f5c92e55c06f4ce650d8ed"
FENCE = chr(96) * 3


class Day22Tests(unittest.TestCase):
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
        solve = self.ns["climb_stairs"]
        for n in range(13):
            ways = sum(sum(path) == n for size in range(n + 1)
                       for path in itertools.product((1, 2), repeat=size))
            with self.subTest(n=n):
                actual = solve(n)
                self.assertIs(type(actual), int)
                self.assertEqual(actual, ways)

    def test_hand_trace_and_boundary(self):
        solve = self.ns["climb_stairs"]
        for n, expected in enumerate((1, 1, 2, 3, 5, 8, 13)):
            with self.subTest(n=n):
                self.assertEqual(solve(n), expected)

        for n in (-1, -100):
            with self.subTest(n=n), self.assertRaises(ValueError):
                solve(n)

        self.assertEqual(solve(100), 573_147_844_013_817_084_101)
