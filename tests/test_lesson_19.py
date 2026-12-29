"""核对第 19 课已审阅的示例输出、回溯结果与路径独立性。"""

import hashlib
import io
import itertools
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-19-backtracking-subsets.md"
REVIEWED_SHA256 = "f68a15f90aed4c86308003034d3c70ad81e5525ed80e8a9c83d60c33b681ffa4"
FENCE = chr(96) * 3


class Day19Tests(unittest.TestCase):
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
        subsets = self.ns["subsets"]
        permutations = self.ns["permutations"]
        self.assertEqual(subsets([]), [[]])
        self.assertEqual(permutations([]), [[]])
        self.assertEqual(subsets(["A"]), [[], ["A"]])
        self.assertEqual(permutations(["A"]), [["A"]])

    def test_against_reference(self):
        sample = [3, -1, 0, 7, 2]
        for n in range(6):
            original = sample[:n]
            references = {
                "subsets": {
                    group
                    for k in range(n + 1)
                    for group in itertools.combinations(original, k)
                },
                "permutations": set(itertools.permutations(original)),
            }
            for name, expected in references.items():
                with self.subTest(function=name, n=n):
                    items = original.copy()
                    paths = self.ns[name](items)
                    self.assertEqual(items, original)
                    self.assertEqual(len({id(path) for path in paths}), len(paths))
                    for path in paths:
                        self.assertIsInstance(path, list)
                        self.assertIsNot(path, items)
                    actual = [tuple(path) for path in paths]
                    self.assertEqual(len(actual), len(set(actual)))
                    self.assertEqual(set(actual), expected)

    def test_editing_one_path_leaves_other_paths_and_input_unchanged(self):
        for name in ("subsets", "permutations"):
            with self.subTest(function=name):
                items = ["A", "B", "C"]
                paths = self.ns[name](items)
                before = [path.copy() for path in paths]
                paths[0].append("D")
                self.assertEqual(paths[1:], before[1:])
                self.assertEqual(items, ["A", "B", "C"])
                self.assertEqual(self.ns[name](items), before)
