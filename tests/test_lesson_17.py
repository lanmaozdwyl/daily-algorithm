"""验证第 17 课的示例输出、节点查找和严格有序性。"""

import hashlib
import io
import re
import unittest
from contextlib import redirect_stdout
from itertools import pairwise
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-17-bst.md"
REVIEWED_SHA256 = "284d149b5f373143e21d3df15546263884808c40b06403a546b66f6398658252"
FENCE = chr(96) * 3


class Day17Tests(unittest.TestCase):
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
        search = self.ns["search_bst"]
        valid = self.ns["is_valid_bst"]
        self.assertIs(valid(None), True)
        self.assertIsNone(search(None, 0))

        single = self.ns["TreeNode"](0)
        self.assertIs(valid(single), True)
        self.assertIs(search(single, 0), single)
        self.assertIsNone(search(single, -1))
        self.assertIsNone(search(single, 1))

    def test_skewed_trees(self):
        Node = self.ns["TreeNode"]
        search = self.ns["search_bst"]
        low, high = Node(-4), Node(4)
        cases = [
            (Node(0, left=Node(-2, left=low)), low, -3),
            (Node(0, right=Node(2, right=high)), high, 3),
        ]
        for root, leaf, missing in cases:
            with self.subTest(target=leaf.value):
                self.assertIs(self.ns["is_valid_bst"](root), True)
                self.assertIs(search(root, leaf.value), leaf)
                self.assertIsNone(search(root, missing))

    def test_duplicates_and_ancestor_bounds(self):
        Node = self.ns["TreeNode"]
        invalid = {
            "左孩子重复": Node(5, left=Node(5)),
            "右孩子重复": Node(5, right=Node(5)),
            "等于祖先上界": Node(40, left=Node(20, right=Node(40))),
            "等于祖先下界": Node(40, right=Node(60, left=Node(40))),
            "超过上界 0": Node(0, left=Node(-4, right=Node(-2, right=Node(1)))),
            "低于下界 0": Node(0, right=Node(4, left=Node(2, left=Node(-1)))),
        }
        for case, root in invalid.items():
            with self.subTest(case=case):
                self.assertIs(self.ns["is_valid_bst"](root), False)

    def test_against_reference(self):
        Node = self.ns["TreeNode"]
        search = self.ns["search_bst"]
        valid = self.ns["is_valid_bst"]

        def inorder(node):
            if node is not None:
                yield from inorder(node.left)
                yield node
                yield from inorder(node.right)

        trees = [
            self.ns["root"],
            self.ns["wrong"],
            Node(0, Node(-4, right=Node(-2)), Node(5, left=Node(1))),
            Node(3, right=Node(7, left=Node(2))),
            Node(-1, left=Node(-3, right=Node(-1))),
        ]
        for root in trees:
            nodes = list(inorder(root))
            keys = [node.value for node in nodes]
            with self.subTest(inorder=keys):
                ordered = all(a < b for a, b in pairwise(keys))
                self.assertIs(valid(root), ordered)
                if ordered:
                    by_key = {node.value: node for node in nodes}
                    for target in [*keys, -5, 2, 25, 55, 61]:
                        with self.subTest(target=target):
                            self.assertIs(search(root, target), by_key.get(target))
