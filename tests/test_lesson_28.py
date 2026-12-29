"""只在审阅本课代码并填写其固定摘要后运行。"""
from __future__ import annotations

import hashlib
import io
import random
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-28-union-find.md"
REVIEWED_SHA256 = "468b8e809f41699c999c45bc05785cc8b187ef33e8bcf9c7240bbae34a6ed306"
FENCE = chr(96) * 3


class Day28Tests(unittest.TestCase):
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

    def test_against_naive_groups_and_compression(self):
        UnionFind = self.ns["UnionFind"]
        count_provinces = self.ns["count_provinces"]
        rng = random.Random(2801)
        for trial in range(20):
            n = rng.randint(1, 20)
            uf = UnionFind(n)
            groups = [{i} for i in range(n)]
            edges = []
            for _ in range(n * 3):
                a, b = rng.randrange(n), rng.randrange(n)
                ga = next(g for g in groups if a in g)
                gb = next(g for g in groups if b in g)
                with self.subTest(trial=trial, op=("connected", a, b)):
                    self.assertEqual(uf.connected(a, b), ga is gb)
                merged_expected = ga is not gb
                if merged_expected:
                    ga |= gb
                    groups.remove(gb)
                edges.append((a, b))
                self.assertEqual(uf.union(a, b), merged_expected)
                self.assertEqual(uf.count, len(groups))
            roots = [uf.find(i) for i in range(n)]
            for i, root in enumerate(roots):
                self.assertEqual(uf.parent[i], root)
            self.assertEqual(count_provinces(n, edges), len(groups))

    def test_boundaries_and_invalid_inputs(self):
        UnionFind = self.ns["UnionFind"]
        empty = UnionFind(0)
        self.assertEqual(empty.count, 0)
        with self.assertRaises(ValueError):
            UnionFind(-1)
        uf = UnionFind(3)
        self.assertFalse(uf.union(1, 1))
        self.assertEqual(uf.count, 3)
        with self.assertRaises(ValueError):
            uf.find(3)
        with self.assertRaises(ValueError):
            uf.union(-1, 0)
