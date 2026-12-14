"""专项测试第 8、9 课的课文代码和边界。"""

from __future__ import annotations

import contextlib
import hashlib
import io
import random
import re
import unittest
from pathlib import Path


LESSONS = Path(__file__).resolve().parents[1] / "lessons"
CODE_DIGESTS = {
    "day-08-sliding-window.md":
        "59013151c27e92769a3fd7be57211acb435e25373d7c89eaa01dccf906254199",
    "day-09-prefix-sum.md":
        "2fbf7ffb50785d168ed3e8f35a8e8d2d5d2953df4616c37565594445b64c0cee",
}


def read_block(markdown: str, language: str) -> str:
    fence = chr(96) * 3
    blocks = re.findall(
        rf"^{fence}{language}\n(.*?)^{fence}$",
        markdown,
        re.MULTILINE | re.DOTALL,
    )
    if len(blocks) != 1:
        raise ValueError(f"{language} 代码块数量应为 1，实际为 {len(blocks)}")
    return blocks[0]


class SlidingWindowPrefixLessonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.functions = {}
        cls.outputs = {}
        for filename, digest in CODE_DIGESTS.items():
            path = LESSONS / filename
            markdown = path.read_text(encoding="utf-8")
            code = read_block(markdown, "python")
            cls.assert_digest(filename, code, digest)
            expected = read_block(markdown, "text")
            namespace = {"__name__": "__main__"}
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exec(compile(code, str(path), "exec"), namespace)
            cls.outputs[filename] = (output.getvalue(), expected)
            cls.functions.update(namespace)

    @staticmethod
    def assert_digest(filename: str, code: str, expected: str) -> None:
        actual = hashlib.sha256(code.encode("utf-8")).hexdigest()
        if actual != expected:
            raise ValueError(f"{filename} 示例已变化，请先审阅代码")

    def test_lesson_titles_summaries_and_outputs(self):
        expected_titles = {
            "day-08-sliding-window.md": "# Day 08：滑动窗口：高效处理连续子数组与子串",
            "day-09-prefix-sum.md": "# Day 09：前缀和与差分数组",
        }
        expected_phrases = {
            "day-08-sliding-window.md": ("半开区间", "定长窗口", "最长无重复子串", "O(n)"),
            "day-09-prefix-sum.md": ("半开区间", "区间和", "差分", "O(1)"),
        }
        for filename in CODE_DIGESTS:
            with self.subTest(lesson=filename):
                markdown = (LESSONS / filename).read_text(encoding="utf-8")
                self.assertEqual(markdown.splitlines()[0], expected_titles[filename])
                self.assertNotIn("### 今日打卡", markdown)
                self.assertNotIn("<!-- daily-algorithm:", markdown)
                for phrase in expected_phrases[filename]:
                    self.assertIn(phrase, markdown)
                actual, expected = self.outputs[filename]
                self.assertEqual(actual, expected)

    def test_fixed_window_matches_brute_force(self):
        maximum = self.functions["max_window_sum"]
        self.assertEqual(maximum([7], 1), 7)
        self.assertEqual(maximum([-5, -2, -4, -1], 2), -5)
        self.assertEqual(maximum([2, 2, 2], 1), 2)

        randomizer = random.Random(808)
        for _ in range(160):
            length = randomizer.randrange(1, 15)
            values = [randomizer.randint(-20, 20) for _ in range(length)]
            for k in range(1, length + 1):
                expected = max(
                    sum(values[start:start + k])
                    for start in range(length - k + 1)
                )
                with self.subTest(values=values, k=k):
                    self.assertEqual(maximum(values, k), expected)

    def test_fixed_window_rejects_invalid_k(self):
        maximum = self.functions["max_window_sum"]
        for values, k in (
            ([], 1), ([4], 0), ([4], -1), ([4], 2),
            ([4], True), ([4], 1.0),
        ):
            with self.subTest(values=values, k=k):
                with self.assertRaises(ValueError):
                    maximum(values, k)

    def test_longest_unique_matches_brute_force_and_preserves_earliest_tie(self):
        longest = self.functions["longest_unique_substring"]

        def brute(text: str) -> str:
            best = ""
            for left in range(len(text)):
                seen = set()
                for right in range(left, len(text)):
                    if text[right] in seen:
                        break
                    seen.add(text[right])
                    candidate = text[left:right + 1]
                    if len(candidate) > len(best):
                        best = candidate
            return best

        for text in ("", "a", "aaaa", "abba", "dvdf", "桃梨梨桃橙"):
            with self.subTest(text=text):
                self.assertEqual(longest(text), brute(text))
        randomizer = random.Random(809)
        alphabet = "abca"
        for _ in range(140):
            text = "".join(randomizer.choice(alphabet) for _ in range(randomizer.randrange(13)))
            with self.subTest(text=text):
                self.assertEqual(longest(text), brute(text))

    def test_range_sums_matches_direct_sums(self):
        range_sums = self.functions["range_sums"]
        self.assertEqual(range_sums([], [(0, 0)]), [0])
        self.assertEqual(range_sums([9], [(0, 0), (0, 1), (1, 1)]), [0, 9, 0])

        randomizer = random.Random(910)
        for _ in range(120):
            length = randomizer.randrange(0, 16)
            values = [randomizer.randint(-20, 20) for _ in range(length)]
            queries = []
            for _ in range(randomizer.randrange(1, 18)):
                left = randomizer.randrange(length + 1)
                right = randomizer.randrange(left, length + 1)
                queries.append((left, right))
            expected = [sum(values[left:right]) for left, right in queries]
            with self.subTest(values=values, queries=queries):
                self.assertEqual(range_sums(values, queries), expected)

    def test_range_sums_rejects_invalid_boundaries(self):
        range_sums = self.functions["range_sums"]
        values = [4, -2, 3]
        for query in ((-1, 2), (2, 1), (0, 4), (0.0, 2), (False, 2)):
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    range_sums(values, [query])

    def test_range_adds_matches_direct_updates_and_keeps_input(self):
        apply = self.functions["apply_range_adds"]
        values = [4, -2, 3, 5, -1, 2]
        updates = [(1, 4, 2), (3, 6, -1)]
        self.assertEqual(apply(values, updates), [4, 0, 5, 6, -2, 1])
        self.assertEqual(values, [4, -2, 3, 5, -1, 2])
        self.assertIsNot(apply(values, []), values)
        self.assertEqual(apply([], [(0, 0, 9)]), [])

        randomizer = random.Random(911)
        for _ in range(120):
            length = randomizer.randrange(0, 16)
            original = [randomizer.randint(-20, 20) for _ in range(length)]
            updates = []
            for _ in range(randomizer.randrange(0, 16)):
                left = randomizer.randrange(length + 1)
                right = randomizer.randrange(left, length + 1)
                delta = randomizer.randint(-10, 10)
                updates.append((left, right, delta))
            expected = original.copy()
            for left, right, delta in updates:
                for index in range(left, right):
                    expected[index] += delta
            before = original.copy()
            actual = apply(original, updates)
            with self.subTest(original=original, updates=updates):
                self.assertEqual(actual, expected)
                self.assertEqual(original, before)

    def test_range_adds_rejects_invalid_boundaries(self):
        apply = self.functions["apply_range_adds"]
        values = [4, -2, 3]
        for update in (
            (-1, 2, 1), (2, 1, 1), (0, 4, 1),
            (0.0, 2, 1), (False, 2, 1),
        ):
            with self.subTest(update=update):
                with self.assertRaises(ValueError):
                    apply(values, [update])


if __name__ == "__main__":
    unittest.main()
