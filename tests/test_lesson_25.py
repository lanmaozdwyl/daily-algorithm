"""只在审阅本课代码并填写其固定摘要后运行。"""
from __future__ import annotations

import hashlib
import io
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-25-graph-representation.md"
REVIEWED_SHA256 = "9b73628e977e94f892bc609a0129b0a2e846940da95b02427479e903555a6718"
FENCE = chr(96) * 3


class Day25Tests(unittest.TestCase):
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

    def test_list_and_matrix_consistency(self):
        build_list = self.ns["build_adjacency_list"]
        build_matrix = self.ns["build_adjacency_matrix"]
        edges = [(0, 1), (1, 0), (0, 2), (2, 2), (1, 3), (3, 1), (4, 5)]
        for directed in (False, True):
            adj = build_list(6, edges, directed=directed)
            mat = build_matrix(6, edges, directed=directed)
            for u in range(6):
                from_matrix = [v for v in range(6) if mat[u][v] == 1]
                with self.subTest(directed=directed, u=u):
                    self.assertEqual(adj[u], from_matrix)

    def test_traversals_and_components(self):
        build_list = self.ns["build_adjacency_list"]
        bfs = self.ns["bfs_order"]
        dfs = self.ns["dfs_order"]
        count_components = self.ns["count_components"]

        edges = [(0, 1), (0, 2), (1, 3), (2, 3), (4, 5)]
        graph = build_list(6, edges)
        self.assertEqual(bfs(graph, 0), [0, 1, 2, 3])
        self.assertEqual(dfs(graph, 0), [0, 1, 3, 2])
        self.assertEqual(set(bfs(graph, 4)), set(dfs(graph, 4)))
        self.assertEqual(count_components(6, edges), 2)
        self.assertEqual(count_components(0, []), 0)
        self.assertEqual(count_components(4, []), 4)
        self.assertEqual(count_components(3, [(0, 0), (1, 1), (1, 2), (2, 1)]), 2)

        directed = build_list(4, [(0, 1), (1, 2), (2, 0), (3, 2)], directed=True)
        self.assertEqual(bfs(directed, 0), [0, 1, 2])
        self.assertEqual(set(dfs(directed, 3)), {0, 1, 2, 3})

    def test_invalid_inputs(self):
        build_list = self.ns["build_adjacency_list"]
        build_matrix = self.ns["build_adjacency_matrix"]
        bfs = self.ns["bfs_order"]
        dfs = self.ns["dfs_order"]
        with self.assertRaises(ValueError):
            build_list(-1, [])
        with self.assertRaises(ValueError):
            build_matrix(2, [(0, 2)])
        with self.assertRaises(ValueError):
            bfs([[]], 1)
        with self.assertRaises(ValueError):
            dfs([], 0)
