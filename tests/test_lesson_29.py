"""只在审阅本课代码并填写其固定摘要后运行。"""
from __future__ import annotations

import hashlib
import io
import re
import unittest
from contextlib import redirect_stdout
from pathlib import Path


LESSON = Path(__file__).resolve().parents[1] / "lessons/day-29-trie.md"
REVIEWED_SHA256 = "53afad8143a2b92db1e17e1ca2f404810c6e0221949fdcdcc9452c9aba88ee6f"
FENCE = chr(96) * 3


class Day29Tests(unittest.TestCase):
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

    def test_against_set_reference(self):
        Trie = self.ns["Trie"]
        trie = Trie()
        vocab: set[str] = set()
        self.assertFalse(trie.search(""))
        self.assertTrue(trie.starts_with(""))
        self.assertEqual(trie.autocomplete(""), [])

        words = ["app", "apple", "app", "apt", "application", "bat", "算法", "算盘", ""]
        for word in words:
            trie.insert(word)
            vocab.add(word)

        queries = ["", "a", "ap", "app", "appl", "apple", "apt", "b", "bat", "cat", "算", "算法", "算术"]
        for q in queries:
            with self.subTest(query=q):
                self.assertEqual(trie.search(q), q in vocab)
                self.assertEqual(trie.starts_with(q), any(w.startswith(q) for w in vocab))
                expected = sorted(w for w in vocab if w.startswith(q))
                self.assertEqual(trie.autocomplete(q), expected)
                for limit in (-1, 0, 1, 2, 10):
                    capped = [] if limit <= 0 else expected[:limit]
                    self.assertEqual(trie.autocomplete(q, limit=limit), capped)
