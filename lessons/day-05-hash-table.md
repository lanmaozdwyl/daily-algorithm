# Day 05：哈希表——用空间换时间的经典思想

> 分类：`数据结构` · 语言：`Python` · 预计学习时间：20 分钟

---

## 1. 什么是哈希表（Hash Table）？

哈希表是一种支持**按“键（Key）”近乎 $O(1)$ 快速查找“值（Value）”**的数据结构。
在 Python 中，你最常用的 `dict`（字典）和 `set`（集合）底层就是哈希表。

它的原理类似于“带编号的储物柜”：
- 通过**哈希函数**把键（比如字符串 `"apple"` 或整数 `42`）转换成一个数组下标；
- 直接去对应格子里存/取数据，不需要从头遍历！

---

## 2. 经典例题：两数之和（Two Sum）

给定一个无序整数数组 `nums` 和一个目标值 `target`，找出和为 `target` 的两个数的下标。

- **暴力做法**：两层循环枚举所有组合，时间复杂度 $O(n^2)$。
- **哈希表做法**：遍历每个数 `x` 时，去哈希表里查 `target - x` 是否出现过，时间复杂度降到 $O(n)$！

```python
def two_sum(nums: list[int], target: int) -> list[int]:
    seen: dict[int, int] = {}  # 值 -> 下标
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            return [seen[need], i]
        seen[x] = i
    return []


def count_chars(text: str) -> dict[str, int]:
    """统计每个字符出现的次数"""
    freq: dict[str, int] = {}
    for ch in text:
        freq[ch] = freq.get(ch, 0) + 1
    return freq


if __name__ == "__main__":
    print("两数之和:", two_sum([2, 7, 11, 15], 9))
    print("字符频次:", count_chars("algorithm"))
```

- **时间复杂度**：平均 $O(n)$
- **空间复杂度**：$O(n)$

---

## 3. 什么时候该想到哈希表？

只要题目中出现以下信号，优先考虑哈希表：
- “快速判断某个元素是否出现过” → 用 `set`
- “统计元素出现次数” → 用 `dict` 或 `collections.Counter`
- “需要记录某个值对应的下标/位置” → 用 `dict`

---

## 4. 今日小练习

判断两个字符串 `s` 和 `t` 是否为**字母异位词**（包含的每个字母及出现次数完全相同，例如 `"anagram"` 和 `"nagaram"`）。尝试用 Python `dict` 实现。
