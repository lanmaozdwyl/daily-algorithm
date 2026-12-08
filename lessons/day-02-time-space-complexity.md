# Day 02：时间复杂度与空间复杂度（大 O 表示法）

> 分类：`基础入门` · 语言：`Python` · 预计学习时间：20 分钟

---

## 1. 为什么不能只用“运行秒数”衡量算法？

同一段代码：
- 在新电脑上跑 0.1 秒，在旧电脑上可能跑 0.5 秒；
- 用 100 条数据跑很快，用 1000 万条数据可能直接卡死。

所以我们需要一个**不依赖硬件**、只关注**随着数据规模 $n$ 增长，操作次数增长趋势**的指标——这就是**大 O 表示法（Big-O Notation）**。

---

## 2. 常见时间复杂度从快到慢

| 复杂度 | 名称 | 直观例子 | $n = 1000$ 时的操作量级 |
| :---: | :--- | :--- | :---: |
| $O(1)$ | 常数阶 | 按下标访问数组 `nums[5]` | 1 |
| $O(\log n)$ | 对数阶 | 二分查找（每次减半） | ~10 |
| $O(n)$ | 线性阶 | 遍历数组一次 | 1,000 |
| $O(n \log n)$ | 线性对数阶 | 归并排序、快速排序、`sorted()` | ~10,000 |
| $O(n^2)$ | 平方阶 | 两层嵌套循环（冒泡排序） | 1,000,000 |
| $O(2^n)$ | 指数阶 | 暴力递归求斐波那契 | 天文数字 |

### 计算大 O 的三条简化规则
1. **只保留最高阶项**：$n^2 + 100n + 50 \rightarrow O(n^2)$
2. **去掉常数系数**：$3n \rightarrow O(n)$
3. **默认看最坏情况**：保证算法在任何输入下都不会比这个更慢。

---

## 3. Python 代码示例对比

```python
def get_first(nums: list[int]) -> int:
    """O(1)：无论列表多长，只做 1 次操作"""
    return nums[0]


def sum_all(nums: list[int]) -> int:
    """O(n)：遍历一次列表"""
    total = 0
    for x in nums:
        total += x
    return total


def has_duplicate_slow(nums: list[int]) -> bool:
    """O(n^2) 时间，O(1) 空间：两两比较"""
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] == nums[j]:
                return True
    return False


def has_duplicate_fast(nums: list[int]) -> bool:
    """O(n) 时间，O(n) 空间：用集合记录已见过的元素（空间换时间）"""
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False


if __name__ == "__main__":
    sample = [1, 2, 3, 4, 2]
    print(has_duplicate_slow(sample), has_duplicate_fast(sample))
```

---

## 4. 空间复杂度（Space Complexity）

空间复杂度衡量的是算法运行过程中**额外占用的内存**随输入规模 $n$ 的增长趋势：
- 只用了几个变量（如 `i`, `total`）：$O(1)$
- 开了一个长度与输入相当的列表或集合（如 `seen`）：$O(n)$

很多算法优化的本质，就是在**时间复杂度**和**空间复杂度**之间做权衡（最常见的就是“空间换时间”）。

---

## 5. 今日小练习

判断下面这段代码的时间复杂度和空间复杂度：
```python
def demo(n: int) -> int:
    i = 1
    steps = 0
    while i < n:
        i *= 2
        steps += 1
    return steps
```
（提示：每次循环 `i` 翻倍，需要多少次才能达到 `n`？）
