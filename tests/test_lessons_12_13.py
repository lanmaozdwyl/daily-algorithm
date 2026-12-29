"""直接读取 Day 12、13 课文中的示例并验证四个核心函数。"""

import contextlib
import hashlib
import io
import random
import re
import unittest
from itertools import product
from pathlib import Path


LESSONS = Path(__file__).resolve().parents[1] / "lessons"
EXAMPLES = (
    (
        "day-12-monotonic-stack.md",
        "d93cf0c738f44c20551581d2060359f9d576e699d0d2efb9c407be63eed76884",
        ("next_greater_values", "daily_temperatures"),
    ),
    (
        "day-13-recursion.md",
        "b898242b4fa6823b71af643871d1a639d0fb38e7ffd5316fc1dfe6dae2bfb034",
        ("climb_stairs_recursive", "climb_stairs_memoized"),
    ),
)


def read_block(markdown: str, language: str) -> str:
    mark = chr(96)
    pattern = rf"^{mark * 3}{re.escape(language)}\n(.*?)^{mark * 3}$"
    blocks = re.findall(pattern, markdown, re.MULTILINE | re.DOTALL)
    if len(blocks) != 1:
        raise ValueError(f"应有一个 {language} 代码块，实际找到 {len(blocks)} 个")
    return blocks[0]


def reference_next_greater(values: list[int]) -> list[int]:
    result = []
    for index, value in enumerate(values):
        result.append(next(
            (candidate for candidate in values[index + 1:] if candidate > value),
            -1,
        ))
    return result


def reference_daily_temperatures(temperatures: list[int]) -> list[int]:
    result = [0] * len(temperatures)
    for index, temperature in enumerate(temperatures):
        for later, candidate in enumerate(temperatures[index + 1:], index + 1):
            if candidate > temperature:
                result[index] = later - index
                break
    return result


def reference_climb_stairs(steps: int) -> int:
    if steps < 0:
        raise ValueError("steps must be non-negative")
    previous, current = 1, 1
    for _ in range(steps):
        previous, current = current, previous + current
    return previous


class MonotonicStackAndRecursionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.functions = {}
        cls.outputs = {}
        cls.sources = {}
        for filename, digest, names in EXAMPLES:
            path = LESSONS / filename
            markdown = path.read_text(encoding="utf-8")
            code = read_block(markdown, "python")
            if hashlib.sha256(code.encode("utf-8")).hexdigest() != digest:
                raise ValueError(f"{filename} 示例已变化，请重新审阅后更新摘要")
            expected = read_block(markdown, "text")
            namespace = {"__name__": "__main__"}
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                exec(compile(code, str(path), "exec"), namespace)
            cls.sources[filename] = markdown
            cls.outputs[filename] = (output.getvalue(), expected)
            for name in names:
                cls.functions[name] = namespace[name]

    def test_printed_examples_match_lessons(self):
        for filename, (actual, expected) in self.outputs.items():
            with self.subTest(lesson=filename):
                self.assertEqual(actual, expected)

    def test_next_greater_handles_boundaries_repeats_and_extreme_integers(self):
        function = self.functions["next_greater_values"]
        cases = (
            [],
            [7],
            [7, 7],
            [2, 1, 2, 4, 3],
            [5, 5, 6, 4],
            [-10**100, -10**100 - 1, 10**100],
            [10**100, 10**100, -10**100],
        )
        for values in cases:
            with self.subTest(values=values):
                original = values.copy()
                result = function(values)
                self.assertListEqual(result, reference_next_greater(original))
                self.assertIsNot(result, values)
                self.assertListEqual(values, original)

    def test_daily_temperatures_handles_boundaries_repeats_and_extreme_integers(self):
        function = self.functions["daily_temperatures"]
        cases = (
            [],
            [7],
            [7, 7],
            [73, 74, 74, 75],
            [5, 4, 3, 2],
            [-10**100, -10**100 - 1, 10**100],
            [10**100, 10**100, -10**100],
        )
        for temperatures in cases:
            with self.subTest(temperatures=temperatures):
                original = temperatures.copy()
                result = function(temperatures)
                self.assertListEqual(result, reference_daily_temperatures(original))
                self.assertIsNot(result, temperatures)
                self.assertListEqual(temperatures, original)

    def test_monotonic_stack_matches_reference_on_exhaustive_small_lists(self):
        next_greater = self.functions["next_greater_values"]
        daily = self.functions["daily_temperatures"]
        for length in range(6):
            for values in product((-1, 0, 1), repeat=length):
                values = list(values)
                with self.subTest(values=values):
                    self.assertListEqual(next_greater(values), reference_next_greater(values))
                    self.assertListEqual(daily(values), reference_daily_temperatures(values))

    def test_daily_temperatures_matches_seeded_random_reference(self):
        rng = random.Random(12013)
        function = self.functions["daily_temperatures"]
        for _ in range(100):
            temperatures = [
                rng.randint(-30, 45)
                for _ in range(rng.randrange(25))
            ]
            with self.subTest(temperatures=temperatures):
                self.assertListEqual(function(temperatures),
                                     reference_daily_temperatures(temperatures))

    def test_equal_values_are_not_treated_as_strictly_greater(self):
        self.assertEqual(
            self.functions["next_greater_values"]([5, 5, 6]),
            [6, 6, -1],
        )
        self.assertEqual(
            self.functions["daily_temperatures"]([5, 5, 6]),
            [2, 1, 0],
        )

    def test_values_and_waits_distinguish_found_minus_one_and_missing(self):
        greater = self.functions["next_greater_values"]
        waits = self.functions["daily_temperatures"]
        self.assertEqual(greater([-2, -1]), [-1, -1])
        self.assertEqual(waits([-2, -1]), [1, 0])
        self.assertEqual(waits([20, 18, 18, 19]), [0, 2, 1, 0])

    def test_climb_stairs_matches_reference_for_small_samples(self):
        naive = self.functions["climb_stairs_recursive"]
        memoized = self.functions["climb_stairs_memoized"]
        for steps in range(13):
            with self.subTest(steps=steps):
                naive_calls = [0]
                memo_calls = [0]
                expected = reference_climb_stairs(steps)
                self.assertEqual(naive(steps, naive_calls), expected)
                self.assertEqual(memoized(steps, memo_calls), expected)
                self.assertGreaterEqual(naive_calls[0], 1)
                self.assertGreaterEqual(memo_calls[0], 1)

    def test_climb_stairs_rejects_negative_steps(self):
        for name in ("climb_stairs_recursive", "climb_stairs_memoized"):
            with self.subTest(function=name):
                with self.assertRaises(ValueError):
                    self.functions[name](-1)

    def test_memoization_reduces_small_sample_call_counts(self):
        naive = self.functions["climb_stairs_recursive"]
        memoized = self.functions["climb_stairs_memoized"]
        for steps, expected, naive_expected, memo_expected in (
            (5, 8, 15, 9),
            (6, 13, 25, 11),
        ):
            with self.subTest(steps=steps):
                naive_calls = [0]
                memo_calls = [0]
                self.assertEqual(naive(steps, naive_calls), expected)
                self.assertEqual(memoized(steps, memo_calls), expected)
                self.assertEqual(naive_calls[0], naive_expected)
                self.assertEqual(memo_calls[0], memo_expected)
                self.assertLess(memo_calls[0], naive_calls[0])

    def test_memoization_call_count_stays_linear_on_small_range(self):
        memoized = self.functions["climb_stairs_memoized"]
        for steps in range(2, 10):
            calls = [0]
            memoized(steps, calls)
            self.assertEqual(calls[0], 2 * steps - 1)

    def test_memoized_version_handles_a_larger_but_safe_sample(self):
        calls = [0]
        result = self.functions["climb_stairs_memoized"](20, calls)
        self.assertEqual(result, reference_climb_stairs(20))
        self.assertEqual(calls[0], 39)

    def test_lessons_explain_strict_rule_and_stack_depth(self):
        day12 = self.sources["day-12-monotonic-stack.md"]
        day13 = self.sources["day-13-recursion.md"]
        self.assertIn("单调不增", day12)
        self.assertIn("最多出栈一次", day12)
        self.assertIn("栈深度是 " + chr(96) + "O(n)" + chr(96), day13)
        self.assertIn("递归限制", day13)


if __name__ == "__main__":
    unittest.main()
