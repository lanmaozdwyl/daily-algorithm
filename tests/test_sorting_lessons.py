"""只运行 Day 06、07 已审阅的 Python 围栏，直接验证读者复制的代码。"""

import hashlib
import io
import random
import re
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path
from unittest.mock import Mock, patch


LESSONS = Path(__file__).resolve().parents[1] / "lessons"
IN_PLACE = ("bubble_sort", "selection_sort", "insertion_sort")
NEW_LIST = ("merge_sort", "quick_sort")

# 只对代码块计算 SHA-256。改动示例时先审阅代码，再更新对应摘要。
EXAMPLES = (
    (
        "day-06-sorting-basics.md",
        "c7ad933cb05285c796f07226e439914fd306f27bfc55ff4e3d1b8eede7feff9a",
        IN_PLACE,
    ),
    (
        "day-07-merge-and-quick-sort.md",
        "66ef8c8081f2d8fe05575478e6a977f87b8b79da1dba7093f4855536522c421d",
        NEW_LIST,
    ),
)


def read_block(markdown, language):
    blocks = re.findall(rf"^```{language}\n(.*?)^```$", markdown, re.MULTILINE | re.DOTALL)
    if len(blocks) != 1:
        raise ValueError(f"应有一个 {language} 代码块，实际找到 {len(blocks)} 个")
    return blocks[0]


class Ticket(int):
    """数值相同的两张工单可用对象身份区分，比较只看优先级。"""


class SortingLessonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sorts = {}
        cls.outputs = {}
        for filename, digest, names in EXAMPLES:
            path = LESSONS / filename
            markdown = path.read_text(encoding="utf-8")
            code = read_block(markdown, "python")
            if hashlib.sha256(code.encode("utf-8")).hexdigest() != digest:
                raise ValueError(f"{filename} 示例已变化，请重新审阅后更新摘要")
            namespace = {"__name__": "__main__"}
            output = io.StringIO()
            with redirect_stdout(output):
                exec(compile(code, str(path), "exec"), namespace)
            cls.outputs[filename] = (output.getvalue(), read_block(markdown, "text"))
            for name in names:
                cls.sorts[name] = namespace[name]

    def test_printed_examples_match_lessons(self):
        for filename, (actual, expected) in self.outputs.items():
            with self.subTest(lesson=filename):
                self.assertEqual(actual, expected)

    def check_sorts(self, values):
        expected = sorted(values)
        for name, sort in self.sorts.items():
            with self.subTest(algorithm=name, values=values):
                data = values.copy()
                result = sort(data)
                self.assertListEqual(result, expected)
                if name in IN_PLACE:
                    self.assertIs(result, data)
                else:
                    self.assertIsNot(result, data)
                    self.assertEqual(data, values)

    def test_boundaries_and_order(self):
        for values in (
            [], [7], [2, 1], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1],
            [3, 4, 3, 1, 2], [2] * 32, [-4, -9, -1, -4], [0, -3, 8, -3, 0],
        ):
            self.check_sorts(values)

    def test_all_short_lists_with_repeats(self):
        for length in range(7):
            for values in product((-1, 0, 1), repeat=length):
                self.check_sorts(list(values))

    def test_seeded_random_lists(self):
        rng = random.Random(607)
        for _ in range(100):
            self.check_sorts([rng.randint(-12, 12) for _ in range(rng.randrange(65))])

    def test_equal_priority_order(self):
        for values in ([3, 4, 3, 1, 2], [1, 3, 3, 5, 3], [4, 2, 1, 2, 3]):
            tickets = list(map(Ticket, values))
            for name in ("bubble_sort", "insertion_sort", "merge_sort", "quick_sort"):
                with self.subTest(algorithm=name, values=values):
                    result = self.sorts[name](tickets.copy())
                    self.assertEqual(list(map(id, result)), list(map(id, sorted(tickets))))

    def test_selection_sort_reverses_the_two_threes(self):
        first, second = Ticket(3), Ticket(3)
        result = self.sorts["selection_sort"]([first, 4, second, 1, 2])
        self.assertIs(result[2], second)
        self.assertIs(result[3], first)

    def test_bubble_sort_stops_after_a_full_pass_without_swaps(self):
        class Counted(int):
            comparisons = 0

            def __gt__(self, other):
                Counted.comparisons += 1
                return int.__gt__(self, other)

        for values, count in (
            ([1, 2, 3, 4, 5], 4),
            ([1, 2, 4, 3, 5], 7),
            ([5, 4, 3, 2, 1], 10),
        ):
            with self.subTest(values=values):
                Counted.comparisons = 0
                result = self.sorts["bubble_sort"](list(map(Counted, values)))
                self.assertEqual(result, sorted(values))
                self.assertEqual(Counted.comparisons, count)

    def check_recursive_groups(self, name, values, groups):
        # 只记录子调用的实参，每一层仍运行课文中的函数。
        sort = self.sorts[name]
        recurse = Mock(wraps=sort)
        with patch.dict(sort.__globals__, {name: recurse}):
            self.assertEqual(sort(values), sorted(values))
        self.assertEqual([call.args[0] for call in recurse.call_args_list], groups)

    def test_merge_sort_splits_at_the_middle(self):
        self.check_recursive_groups(
            "merge_sort",
            [3, 4, 3, 1, 2],
            [[3, 4], [3], [4], [3, 1, 2], [3], [1, 2], [1], [2]],
        )

    def test_quick_sort_recursive_groups(self):
        for values, groups in (
            ([2] * 5, [[], []]),
            ([3, 4, 3, 1, 2], [[1, 2], [1], [], [4]]),
            ([4, 2, 1, 2, 3], [[], [4, 2, 2, 3], [], [4, 3], [], [4]]),
            ([5, 3, 1, 2, 4], [[], [5, 3, 2, 4], [], [5, 3, 4], [], [5, 4], [], [5]]),
        ):
            with self.subTest(values=values):
                self.check_recursive_groups("quick_sort", values, groups)
