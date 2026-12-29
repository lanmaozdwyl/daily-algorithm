"""只在审阅本课代码并填写其固定摘要后运行。"""
import hashlib
import io
import itertools
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-20-backtracking-pruning.md"
REVIEWED_SHA256 = "cabc8adbec5487c36b8180925ec9030b5be8878cc2b7f72a7e1fd17f1fb4773f"
FENCE = chr(96) * 3


class Day20Tests(unittest.TestCase):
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
        solve = self.ns["count_queens"]
        for n in range(8):
            expected = 0
            for cols in itertools.permutations(range(n)):
                if (len({r - c for r, c in enumerate(cols)}) == n
                        and len({r + c for r, c in enumerate(cols)}) == n):
                    expected += 1
            with self.subTest(n=n):
                actual = solve(n)
                self.assertIs(type(actual), int)
                self.assertEqual(actual, expected)

    def test_hand_trace_and_boundary(self):
        solve = self.ns["count_queens"]
        self.assertEqual(solve(0), 1)
        self.assertEqual(solve(1), 1)
        self.assertEqual(solve(2), 0)
        self.assertEqual(solve(3), 0)
        # 手推的 [1, 3, 0, 2] 和镜像 [2, 0, 3, 1] 各计一次。
        self.assertEqual(solve(4), 2)
        # 连续调用并穿插无解和空棋盘，回到 4 阶时计数仍应为 2。
        self.assertEqual([solve(n) for n in (4, 3, 0, 4)], [2, 0, 1, 2])
