# Day 29：前缀树（Trie）：搜索引擎自动补全的原理

> 分类：`数据结构` · 语言：`Python` · 预计学习时间：25 分钟

---

## 1. 哈希表能查整词，为什么查前缀很吃力？

打开搜索引擎或 IDE 代码补全，你刚敲下 `"ap"`，下拉框立刻跳出 `"app"`、`"apple"`、`"apt"`。

如果词库里有 `100 万` 个单词，只用第 5 课的哈希表（`set`）：
- 判断 `"apple"` 在不在词库里，只要 `O(len("apple"))`；
- 但问“**哪些词以 `ap` 开头？**”，哈希表把每个词散列到毫无规律的位置，只能把 100 万个词全部扫一遍。

**前缀树（Trie，又称字典树）**把共享相同前缀的单词**合并存储在同一条根到节点的路径上**，让“查整词”、“查前缀是否存在”和“自动补全”都直接顺着字符往下走，无需遍历无关单词。

---

## 2. 结构拆解：每个节点存什么？

前缀树是一棵多叉树，根节点本身不代表任何字符。每个节点通常只包含两个字段：
1. `children`：字典（`dict[str, TrieNode]`），键是下一个字符，值是子节点。使用字典而非固定 26 格数组，既节省稀疏分支空间，也天然兼容中文、数字、下划线等任意 Unicode 字符；
2. `is_end`：布尔值，标记**从根走到当前节点是否恰好是一个完整存入的单词**。

### 手推插入 `"app"`、`"apple"`、`"apt"`、`"bat"`

把这四个词依次插入空 Trie，树形结构如下（`*` 表示 `is_end == True`）：

```text
(root)
 ├── 'a'
 │    └── 'p'
 │         ├── 'p' *        ← "app" 结束处
 │         │    └── 'l'
 │         │         └── 'e' *  ← "apple" 结束处
 │         └── 't' *        ← "apt" 结束处
 └── 'b'
      └── 'a'
           └── 't' *        ← "bat" 结束处
```

注意 `"app"` 既是完整单词，又是 `"apple"` 的前缀。因此**绝不能因为某个节点还有子节点就以为它不是单词**——这正是 `is_end` 存在的意义：
- `search("ap")`：走到了 `'p'`，但它的 `is_end` 是 `False` → 返回 `False`；
- `starts_with("ap")`：只要路径走得通就说明有词以 `"ap"` 开头 → 返回 `True`；
- `search("app")`：走到了第二个 `'p'` 且 `is_end == True` → 返回 `True`；
- `autocomplete("ap")`：先定位到 `"ap"` 对应节点，再对这棵子树按字符排序做 DFS（每遇到 `is_end` 就收集当前路径），得到 `["app", "apple", "apt"]`，完全不会碰 `'b'` 分支下的词！

---

## 3. 用 Python 跑一遍

下面的实现支持插入、整词查询、前缀查询，以及按字典序返回最多 `limit` 条候选的自动补全：

```python
from __future__ import annotations


class TrieNode:
    """前缀树单个节点。"""

    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_end = False


class Trie:
    """支持插入、整词检索、前缀匹配与自动补全的前缀树。"""

    def __init__(self) -> None:
        self.root = TrieNode()

    def _find_node(self, prefix: str) -> TrieNode | None:
        node = self.root
        for ch in prefix:
            nxt = node.children.get(ch)
            if nxt is None:
                return None
            node = nxt
        return node

    def insert(self, word: str) -> None:
        """插入一个单词（可重复插入，幂等）。"""
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_end = True

    def search(self, word: str) -> bool:
        """判断 word 是否作为完整单词存在于词典中。"""
        node = self._find_node(word)
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        """判断词典中是否存在以 prefix 开头的单词。"""
        return self._find_node(prefix) is not None

    def autocomplete(self, prefix: str, limit: int | None = None) -> list[str]:
        """按字典序返回所有以 prefix 开头的单词；可通过 limit 截断数量。"""
        if limit is not None and limit <= 0:
            return []
        start = self._find_node(prefix)
        if start is None:
            return []

        results: list[str] = []
        path = list(prefix)

        def dfs(node: TrieNode) -> None:
            if limit is not None and len(results) >= limit:
                return
            if node.is_end:
                results.append("".join(path))
                if limit is not None and len(results) >= limit:
                    return
            for ch in sorted(node.children):
                path.append(ch)
                dfs(node.children[ch])
                path.pop()
                if limit is not None and len(results) >= limit:
                    return

        dfs(start)
        return results


if __name__ == "__main__":
    trie = Trie()
    for word in ("app", "apple", "apt", "bat", "application"):
        trie.insert(word)

    print("整词查 app:", trie.search("app"))
    print("整词查 ap:", trie.search("ap"))
    print("前缀查 ap:", trie.starts_with("ap"))
    print("自动补全 ap:", trie.autocomplete("ap"))
    print("自动补全 ap (前 2 条):", trie.autocomplete("ap", limit=2))
    print("自动补全 cat:", trie.autocomplete("cat"))
```

**预期结果**

```text
整词查 app: True
整词查 ap: False
前缀查 ap: True
自动补全 ap: ['app', 'apple', 'application', 'apt']
自动补全 ap (前 2 条): ['app', 'apple']
自动补全 cat: []
```

---

## 4. 复杂度、空间权衡与边界

- **时间复杂度**（设目标字符串长度为 `L`，前缀匹配到的子树总节点数为 `K`，字符集平均分支数为 `B`）：
  - `insert`、`search`、`starts_with`：只沿长度为 `L` 的路径走一遍，时间复杂度均为 **`O(L)`**，**与词典里一共有多少万个单词几乎无关**！
  - `autocomplete(prefix)`：先 `O(L)` 定位前缀节点，再在子树内遍历并排序子节点键；若返回 `limit` 条，会在凑满数量后提前剪枝返回。
- **空间复杂度**：最坏情况下所有单词没有任何公共前缀，节点数等于全部单词总字符数 `O(∑|word|)`；公共前缀越多，节省得越多。在内存极其紧张且词典极长无公共前缀时，工程上会使用**压缩前缀树（Radix Tree / Patricia Trie）**，把只有单个子节点的链条合并成一段字符串边。
- **常见边界**：
  - 空字符串 `""`：未插入时 `search("")` 为 `False`，但只要词典非空或有任意节点，`starts_with("")` 一定为 `True`（空串是所有词的前缀）；若显式 `insert("")`，则 `root.is_end` 设为 `True`；
  - 重复插入同一个词是幂等的，不会生成重复补全结果；
  - `limit == 0` 或负数直接返回 `[]`；
  - 由于使用 `dict[str, TrieNode]`，中文前缀（如 `"算法"`、`"算盘"`）也无需改动即可工作。

---

## 5. 今日小练习

1. 如果词库中新增了大量搜索词，你想让自动补全优先返回**历史搜索热度最高**的 5 个词，而不是按字典序返回，你会怎样改造 `TrieNode`？

   **提示**：不需要把所有节点全重排；可以在节点上记录词频，或在每个节点缓存 Top-K 热门候选。

   **参考方向**：至少给结束节点增加 `freq` 计数字段（重复插入时 `freq += 1`），收集候选时按 `(-freq, word)` 排序；如果词库很大且读远多于写，可在每个前缀节点预存热度最高的前 5 个词，把补全降为 `O(len(prefix))`。

2. 如果想在 Trie 中支持一个**删除单词** `delete(word)` 的功能，删掉 `"app"` 时，能直接把第二个 `'p'` 节点从父节点的 `children` 里删掉吗？如果删的是 `"apt"` 呢？

   **提示**：对比两个节点在树里的子节点情况（是否还有别的单词依赖它）。

   **参考方向**：不能删掉 `"app"` 的 `'p'` 节点，因为 `"apple"` 和 `"application"` 还在它下面，只需把 `is_end` 置为 `False`；而 `"apt"` 的 `'t'` 是叶子节点且不再是任何词的前缀，可以在回溯时安全移除（并一直向上清理不再是结尾也没有子节点的空节点）。
