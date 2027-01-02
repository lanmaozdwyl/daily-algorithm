"""只在审阅本课代码并填写其固定摘要后运行。"""
from __future__ import annotations

import hashlib
import io
import math
import random
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-27-dijkstra.md"
REVIEWED_SHA256 = "9ecc5edddb67fe00f3d2a28f3a035fc4e3b70402d7930101e19c8ca3fac2bf93"
FENCE = chr(96) * 3


def bellman_ford(num_nodes: int, edges: list[tuple[int, int, int]], start: int) -> list[int | float]:
    dist: list[int | float] = [math.inf] * num_nodes
    dist[start] = 0
    for _ in range(max(0, num_nodes - 1)):
        updated = False
        for u, v, w in edges:
            if dist[u] != math.inf and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                updated = True
        if not updated:
            break
    return dist


class Day27Tests(unittest.TestCase):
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

    def test_against_bellman_ford_and_path_validity(self):
        dijkstra = self.ns["dijkstra"]
        shortest_path = self.ns["shortest_path"]
        cases = [
            (1, [], 0),
            (5, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5), (3, 4, 3)], 0),
            # 含零权环与重边
            (3, [(0, 1, 0), (1, 0, 0), (0, 1, 5), (1, 2, 2), (0, 2, 7)], 0),
            # 含不可达节点
            (4, [(0, 1, 2), (2, 3, 1)], 0),
            # 单条边或多条边的总权重可能超过浮点数范围
            (2, [(0, 1, 10**309)], 0),
            (4, [(0, 1, 10**308), (1, 2, 10**308)], 0),
        ]
        rng = random.Random(2701)
        for _ in range(40):
            n = rng.randint(1, 10)
            edges = [
                (rng.randrange(n), rng.randrange(n), rng.randint(0, 9))
                for _ in range(rng.randrange(n * 3 + 1))
            ]
            cases.append((n, edges, rng.randrange(n)))

        for n, edges, start in cases:
            with self.subTest(n=n, edges=edges, start=start):
                expected = bellman_ford(n, edges, start)
                actual = dijkstra(n, edges, start)
                self.assertEqual(actual, expected)
                edge_min: dict[tuple[int, int], int] = {}
                for u, v, w in edges:
                    edge_min[(u, v)] = min(edge_min.get((u, v), w), w)
                for target in range(n):
                    dist, path = shortest_path(n, edges, start, target)
                    self.assertEqual(dist, expected[target])
                    if expected[target] == math.inf:
                        self.assertEqual(path, [])
                    else:
                        self.assertEqual(path[0], start)
                        self.assertEqual(path[-1], target)
                        total = sum(edge_min[(a, b)] for a, b in zip(path, path[1:]))
                        self.assertEqual(total, expected[target])

    def test_single_large_integer_edge(self):
        weight = 10**309
        edges = [(0, 1, weight)]
        self.assertEqual(self.ns["dijkstra"](2, edges, 0), [0, weight])
        self.assertEqual(self.ns["shortest_path"](2, edges, 0, 1), (weight, [0, 1]))

    def test_large_integer_path_sum(self):
        weight = 10**308
        edges = [(0, 1, weight), (1, 2, weight)]
        self.assertEqual(self.ns["dijkstra"](3, edges, 0), [0, weight, 2 * weight])
        self.assertEqual(self.ns["shortest_path"](3, edges, 0, 2), (2 * weight, [0, 1, 2]))

    def test_unreachable_in_large_integer_graph(self):
        weight = 10**308
        edges = [(0, 1, weight), (1, 2, weight)]
        self.assertEqual(self.ns["dijkstra"](4, edges, 0), [0, weight, 2 * weight, math.inf])
        self.assertEqual(self.ns["shortest_path"](4, edges, 0, 3), (math.inf, []))

    def test_negative_weight_and_bounds(self):
        dijkstra = self.ns["dijkstra"]
        shortest_path = self.ns["shortest_path"]
        with self.assertRaises(ValueError):
            dijkstra(3, [(0, 1, 2), (0, 2, 5), (2, 1, -10)], 0)
        with self.assertRaises(ValueError):
            dijkstra(2, [(0, 2, 1)], 0)
        with self.assertRaises(ValueError):
            shortest_path(2, [], 0, 2)
