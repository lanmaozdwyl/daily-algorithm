"""只在审阅本课代码并填写其固定摘要后运行。"""
from __future__ import annotations

import hashlib
import io
import random
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-26-topological-sort.md"
REVIEWED_SHA256 = "5def42ba0d7d35d263d353cf6487ef2918fb9f80522235b2f052dd9008aa566b"
FENCE = chr(96) * 3


def has_cycle_dfs(num_nodes: int, edges: list[tuple[int, int]]) -> bool:
    graph: list[list[int]] = [[] for _ in range(num_nodes)]
    for u, v in set(edges):
        graph[u].append(v)
    color = [0] * num_nodes  # 0=未访问, 1=访问中, 2=已完成

    def dfs(u: int) -> bool:
        color[u] = 1
        for v in graph[u]:
            if color[v] == 1:
                return True
            if color[v] == 0 and dfs(v):
                return True
        color[u] = 2
        return False

    return any(color[i] == 0 and dfs(i) for i in range(num_nodes))


class Day26Tests(unittest.TestCase):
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

    def test_against_three_color_dfs(self):
        topo = self.ns["topological_sort"]
        can_finish = self.ns["can_finish"]
        cases = [
            (0, []),
            (4, []),
            (1, [(0, 0)]),
            (3, [(0, 1), (1, 2), (2, 0)]),
            (4, [(3, 0), (0, 1), (1, 2), (2, 0)]),
            (4, [(0, 1), (0, 1), (1, 2), (2, 3), (0, 3)]),
            (6, [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5)]),
        ]
        rng = random.Random(2601)
        for _ in range(50):
            n = rng.randint(1, 10)
            edges = [
                (rng.randrange(n), rng.randrange(n))
                for _ in range(rng.randrange(n * 2 + 1))
            ]
            cases.append((n, edges))

        for n, edges in cases:
            with self.subTest(n=n, edges=edges):
                cyclic = has_cycle_dfs(n, edges)
                order = topo(n, edges)
                self.assertEqual(can_finish(n, edges), not cyclic)
                if cyclic:
                    self.assertEqual(order, [])
                else:
                    self.assertEqual(sorted(order), list(range(n)))
                    pos = {node: idx for idx, node in enumerate(order)}
                    for u, v in edges:
                        self.assertLess(pos[u], pos[v])

    def test_invalid_inputs(self):
        topo = self.ns["topological_sort"]
        with self.assertRaises(ValueError):
            topo(-1, [])
        with self.assertRaises(ValueError):
            topo(2, [(0, 2)])
