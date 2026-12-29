"""校验 Day 16 示例的固定摘要、运行输出、岛屿数量和根到叶路径和。"""

import hashlib
import io
import re
import unittest
from collections import deque
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-16-dfs-and-tree-problems.md"
REVIEWED_SHA256 = "83de2c0c105a2c55abced50010c57b5cec0709bd3b3507582d77734abcc01d36"
FENCE = chr(96) * 3


def islands_by_queue(grid):
    """从剩余陆地中取一个起点，用队列移除与它连通的所有格子。"""
    land = {
        (r, c)
        for r, row in enumerate(grid)
        for c, value in enumerate(row)
        if value == 1
    }
    count = 0
    while land:
        count += 1
        queue = deque([land.pop()])
        while queue:
            r, c = queue.popleft()
            for neighbor in ((r, c - 1), (r, c + 1), (r - 1, c), (r + 1, c)):
                if neighbor in land:
                    land.remove(neighbor)
                    queue.append(neighbor)
    return count


class Day16Tests(unittest.TestCase):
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

    def assert_islands(self, grid, expected):
        original = [row[:] for row in grid]
        self.assertEqual(self.ns["count_islands"](grid), expected)
        self.assertEqual(grid, original)

    def test_grid_boundaries(self):
        self.assert_islands([], 0)
        self.assert_islands([[]], 0)
        self.assert_islands([[0, 0], [0, 0]], 0)
        self.assert_islands([[1]], 1)
        self.assert_islands([[1, 0], [0, 1]], 2)
        self.assert_islands([[1, 0, 1]], 2)
        self.assert_islands([[1], [0], [1]], 2)
        # 外圈自身连通，水面把中心的陆地与外圈隔开。
        ring = [
            [1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1],
            [1, 0, 1, 0, 1],
            [1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1],
        ]
        self.assert_islands(ring, 2)

    def test_small_grids_against_queue(self):
        for rows, cols in product(range(1, 4), repeat=2):
            for cells in product((0, 1), repeat=rows * cols):
                grid = [list(cells[i:i + cols]) for i in range(0, len(cells), cols)]
                with self.subTest(grid=grid):
                    self.assert_islands(grid, islands_by_queue(grid))

    def test_path_sum_requires_a_leaf(self):
        Node = self.ns["TreeNode"]
        has_path_sum = self.ns["has_path_sum"]
        self.assertIs(has_path_sum(None, 0), False)
        self.assertIs(has_path_sum(Node(0), 0), True)
        self.assertIs(has_path_sum(Node(3), 0), False)

        # 唯一的完整路径为 3 → -5 → 1，前两个节点的和 -2 不算。
        chain = Node(3, left=Node(-5, right=Node(1)))
        self.assertIs(has_path_sum(chain, 3), False)
        self.assertIs(has_path_sum(chain, -2), False)
        self.assertIs(has_path_sum(chain, -1), True)

        tree = Node(2, left=Node(-2), right=Node(6))
        self.assertIs(has_path_sum(tree, 0), True)
        self.assertIs(has_path_sum(tree, 8), True)
        self.assertIs(has_path_sum(tree, 6), False)
