"""直接执行 Day 14、15 中已审阅的 Python 示例并覆盖边界。"""

from __future__ import annotations

import hashlib
import io
import re
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path


LESSONS = Path(__file__).resolve().parents[1] / "lessons"
FENCE = chr(96) * 3
EXAMPLES = {
    "day-14-binary-tree-traversal.md": {
        "digest": "fd46aca56f73fe926be95e57611d96eb96927e51ee272fe9c051083dbb5d1fc1",
        "functions": ("preorder", "inorder", "postorder"),
    },
    "day-15-bfs-level-order.md": {
        "digest": "b955b61921d7cf8984c7eabe92632790463562b2b11d46a09b760c7cd43b928d",
        "functions": ("level_order",),
    },
}


def fenced_blocks(markdown: str, language: str) -> list[str]:
    opening = FENCE + language
    blocks = []
    current = None
    for line in markdown.splitlines():
        if current is None:
            if line == opening:
                current = []
        elif line == FENCE:
            blocks.append("\n".join(current) + "\n")
            current = None
        else:
            current.append(line)
    if current is not None:
        raise ValueError(f"{language} 代码围栏未闭合")
    return blocks


def run_example(filename: str) -> tuple[dict, str, str]:
    path = LESSONS / filename
    markdown = path.read_text(encoding="utf-8")
    spec = EXAMPLES[filename]
    python_blocks = fenced_blocks(markdown, "python")
    if len(python_blocks) != 1:
        raise ValueError(f"{filename} 应有一个 Python 示例")
    code = python_blocks[0]
    if hashlib.sha256(code.encode("utf-8")).hexdigest() != spec["digest"]:
        raise ValueError(f"{filename} 示例已变化，请重新审阅后更新摘要")
    expected = re.search(
        r"\*\*预期结果\*\*\s*\n+\s*" + re.escape(FENCE) + r"text\n(.*?)^"
        + re.escape(FENCE) + r"$",
        markdown,
        re.MULTILINE | re.DOTALL,
    )
    if expected is None:
        raise ValueError(f"{filename} 缺少预期输出")
    output = io.StringIO()
    namespace = {"__name__": "__main__"}
    with redirect_stdout(output):
        exec(compile(code, str(path), "exec"), namespace)
    return namespace, output.getvalue(), expected.group(1)


class LessonExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.namespaces = {}
        cls.outputs = {}
        for filename in EXAMPLES:
            namespace, output, expected = run_example(filename)
            cls.namespaces[filename] = namespace
            cls.outputs[filename] = (output, expected)

    def test_examples_print_the_documented_output(self):
        for filename, (actual, expected) in self.outputs.items():
            with self.subTest(lesson=filename):
                self.assertEqual(actual, expected)

    def test_traversals_match_an_independent_iterative_reference(self):
        namespace = self.namespaces["day-14-binary-tree-traversal.md"]
        Node = namespace["TreeNode"]

        def shapes(size):
            if size == 0:
                yield None
                return
            for left_size in range(size):
                right_size = size - 1 - left_size
                for left in shapes(left_size):
                    for right in shapes(right_size):
                        yield (left, right)

        def build(shape, values):
            iterator = iter(values)

            def visit(form):
                if form is None:
                    return None
                node = Node(next(iterator))
                node.left = visit(form[0])
                node.right = visit(form[1])
                return node

            return visit(shape)

        def reference(root, order):
            if root is None:
                return []
            if order == "preorder":
                result, stack = [], [root]
                while stack:
                    node = stack.pop()
                    result.append(node.value)
                    if node.right is not None:
                        stack.append(node.right)
                    if node.left is not None:
                        stack.append(node.left)
                return result
            if order == "inorder":
                result, stack, node = [], [], root
                while stack or node is not None:
                    while node is not None:
                        stack.append(node)
                        node = node.left
                    node = stack.pop()
                    result.append(node.value)
                    node = node.right
                return result
            result, stack = [], [(root, False)]
            while stack:
                node, expanded = stack.pop()
                if expanded:
                    result.append(node.value)
                    continue
                stack.append((node, True))
                if node.right is not None:
                    stack.append((node.right, False))
                if node.left is not None:
                    stack.append((node.left, False))
            return result

        for size in range(4):
            for shape in shapes(size):
                for values in product((-1, 0, 1), repeat=size):
                    root = build(shape, values)
                    for name in EXAMPLES["day-14-binary-tree-traversal.md"]["functions"]:
                        with self.subTest(size=size, values=values, order=name):
                            self.assertEqual(namespace[name](root), reference(root, name))

        root = Node(10**9, Node(-10**9), Node(10**9))
        self.assertEqual(namespace["preorder"](root), [10**9, -10**9, 10**9])

    def test_level_order_defers_children_until_both_parents_are_processed(self):
        example = self.namespaces["day-15-bfs-level-order.md"]
        Node = example["TreeNode"]
        # After B leaves the queue, C waits in front of D and E.
        root = Node("A", Node("B", Node("D"), Node("E")), Node("C"))
        self.assertEqual(example["level_order"](root), [["A"], ["B", "C"], ["D", "E"]])

    def test_level_order_matches_depth_reference_and_boundaries(self):
        namespace = self.namespaces["day-15-bfs-level-order.md"]
        Node = namespace["TreeNode"]
        level_order = namespace["level_order"]

        def expected_levels(root):
            levels = []

            def visit(node, depth):
                if node is None:
                    return
                if depth == len(levels):
                    levels.append([])
                levels[depth].append(node.value)
                visit(node.left, depth + 1)
                visit(node.right, depth + 1)

            visit(root, 0)
            return levels

        def shapes(size):
            if size == 0:
                yield None
                return
            for left_size in range(size):
                right_size = size - 1 - left_size
                for left in shapes(left_size):
                    for right in shapes(right_size):
                        yield (left, right)

        def build(shape, values):
            iterator = iter(values)

            def visit(form):
                if form is None:
                    return None
                node = Node(next(iterator))
                node.left = visit(form[0])
                node.right = visit(form[1])
                return node

            return visit(shape)

        for size in range(4):
            for shape in shapes(size):
                for values in product((-1, 0, 1), repeat=size):
                    root = build(shape, values)
                    with self.subTest(size=size, values=values, order="level_order"):
                        self.assertEqual(level_order(root), expected_levels(root))

        self.assertEqual(level_order(None), [])
        single = Node(7)
        self.assertEqual(level_order(single), [[7]])

        repeated = Node(0, Node(0, Node(0)), Node(0, right=Node(0)))
        self.assertEqual(level_order(repeated), expected_levels(repeated))

        skewed = Node(10**9, right=Node(-10**9, right=Node(10**9)))
        self.assertEqual(level_order(skewed), [[10**9], [-10**9], [10**9]])

        root = Node(10, Node(5, right=Node(7)), Node(12))
        self.assertEqual(level_order(root), expected_levels(root))


if __name__ == "__main__":
    unittest.main()
