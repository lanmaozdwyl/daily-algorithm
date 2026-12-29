"""只校验并执行 Day 10、11 经审阅的 Python 围栏。"""

import hashlib
import io
import re
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path


LESSONS = Path(__file__).resolve().parents[1] / "lessons"
# 摘要包含代码最后的换行。更新示例后须先审阅再替换摘要。
EXAMPLES = {
    10: (
        "day-10-linked-list.md",
        "271c8511b1ebeeb38b3d55011399847f20a931f8f9bd79b746fdb01ede48a000",
    ),
    11: (
        "day-11-stack-and-queue.md",
        "7bc93d3bf252e91b6d00711a57d29cb253c1ebf26349cd6ed09bf0419db588cd",
    ),
}


def read_block(markdown, language):
    blocks = re.findall(rf"^```{language}\n(.*?)^```$", markdown, re.MULTILINE | re.DOTALL)
    if len(blocks) != 1:
        raise ValueError(f"需要一个 {language} 围栏，实际找到 {len(blocks)} 个")
    return blocks[0]


def short_inputs(alphabet, max_length):
    for length in range(max_length + 1):
        yield from product(alphabet, repeat=length)


def reduce_pairs(text):
    """参照算法每轮消去相邻的合法括号对，直到没有变化。"""
    while text:
        rest = text.replace("()", "").replace("[]", "").replace("{}", "")
        if rest == text:
            return False
        text = rest
    return True


def list_queue(events):
    """短序列用普通列表从下标 0 取件。"""
    waiting, results = [], []
    for event in events:
        if event is None:
            results.append(waiting.pop(0) if waiting else None)
        else:
            waiting.append(event)
    return results, waiting


class LinkedListStackQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = {}
        cls.outputs = {}
        for day, (filename, digest) in EXAMPLES.items():
            path = LESSONS / filename
            markdown = path.read_text(encoding="utf-8")
            code = read_block(markdown, "python")
            expected = read_block(markdown, "text")
            if hashlib.sha256(code.encode("utf-8")).hexdigest() != digest:
                raise ValueError(f"{filename} 示例已变更，请先审阅再更新摘要")
            namespace = {"__name__": "__main__"}
            output = io.StringIO()
            with redirect_stdout(output):
                exec(compile(code, str(path), "exec"), namespace)
            cls.examples[day] = namespace
            cls.outputs[day] = (output.getvalue(), expected)

    def test_printed_examples_match_lessons(self):
        for day, (actual, expected) in self.outputs.items():
            with self.subTest(day=day):
                self.assertEqual(actual, expected)

    def build_chain(self, values):
        nodes = [self.examples[10]["Node"](value) for value in values]
        for current, following in zip(nodes, nodes[1:]):
            current.next = following
        return (nodes[0] if nodes else None), nodes

    def assert_chain(self, head, expected):
        # 只走预期步数，最后再查链尾，若误连成环也能报错。
        for node in expected:
            self.assertIs(head, node)
            head = head.next
        self.assertIsNone(head)

    def test_reverse_preserves_identity_and_reverses_back(self):
        reverse = self.examples[10]["reverse_list"]
        for values in short_inputs((-1, 0, 1), 6):
            with self.subTest(values=values):
                head, nodes = self.build_chain(values)
                result = reverse(head)
                self.assert_chain(result, reversed(nodes))
                self.assertEqual(tuple(node.value for node in nodes), values)
                self.assert_chain(reverse(result), nodes)
                self.assertEqual(tuple(node.value for node in nodes), values)

    def test_delete_only_first_matching_node_and_detach_it(self):
        delete = self.examples[10]["delete_first"]
        for values in short_inputs((-1, 0, 1), 6):
            for target in (-1, 0, 1, 2):
                with self.subTest(values=values, target=target):
                    head, nodes = self.build_chain(values)
                    expected = nodes.copy()
                    removed = None
                    if target in values:
                        removed = expected.pop(values.index(target))
                    result = delete(head, target)
                    self.assert_chain(result, expected)
                    self.assertEqual(tuple(node.value for node in nodes), values)
                    if removed is not None:
                        self.assertIsNone(removed.next)

    def test_delete_two_equal_heads_in_succession(self):
        delete = self.examples[10]["delete_first"]
        head, (first, second, last) = self.build_chain([7, 7, 5])
        head = delete(head, 7)
        self.assert_chain(head, [second, last])
        self.assertIsNone(first.next)
        self.assert_chain(delete(head, 7), [last])
        self.assertIsNone(second.next)

    def test_reverse_long_chain_then_remove_first_extreme_value(self):
        huge = 10**100
        head, nodes = self.build_chain([huge, -huge] + [0] * 2048 + [huge, 1])
        head = self.examples[10]["reverse_list"](head)
        self.assert_chain(head, reversed(nodes))
        head = self.examples[10]["delete_first"](head, huge)
        self.assert_chain(head, [nodes[-1], *reversed(nodes[:-2])])
        self.assertIsNone(nodes[-2].next)

    def test_all_short_bracket_strings(self):
        match = self.examples[11]["brackets_match"]
        for chars in short_inputs("()[]{}", 6):
            text = "".join(chars)
            self.assertIs(match(text), reduce_pairs(text), text)

    def test_bracket_nesting_and_invalid_characters(self):
        match = self.examples[11]["brackets_match"]
        self.assertTrue(match("(" * 2048 + ")" * 2048))
        for text in ("{[(])}", " [()]", "(2)", "a", "（）", "[]\n"):
            with self.subTest(text=text):
                self.assertIs(match(text), False)

    def test_all_short_queue_histories(self):
        simulate = self.examples[11]["simulate_queue"]
        for events in short_inputs(("甲", "乙", None), 7):
            with self.subTest(events=events):
                data = list(events)
                self.assertEqual(simulate(data), list_queue(events))
                self.assertEqual(data, list(events))

    def test_only_none_requests_service(self):
        simulate = self.examples[11]["simulate_queue"]
        events = [None, "", "None", None, None, None, "甲", "甲"]
        self.assertEqual(simulate(events), ([None, "", "None", None], ["甲", "甲"]))
