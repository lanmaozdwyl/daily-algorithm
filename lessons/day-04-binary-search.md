# Day 04：二分查找——每次排除一半的威力

> 分类：`查找算法` · 语言：`Python` · 预计学习时间：20 分钟

---

## 1. 核心思想与前提条件

二分查找（Binary Search）的思想非常简单：
在**有序**数据中查找目标值时，每次直接检查中间位置：
- 如果正好等于目标值 → 找到！
- 如果中间值小于目标值 → 目标只可能在右半边，直接扔掉左半边！
- 如果中间值大于目标值 → 目标只可能在左半边，直接扔掉右半边！

**前提条件**：数据必须具备**单调性**（最常见的是已排序的数组），且支持按索引随机访问。

---

## 2. Python 标准模板（闭区间 `[left, right]`）

```python
def binary_search(nums: list[int], target: int) -> int:
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1


def lower_bound(nums: list[int], target: int) -> int:
    """寻找第一个 >= target 的元素下标（不存在则返回 len(nums)）"""
    left, right = 0, len(nums)
    while left < right:
        mid = left + (right - left) // 2
        if nums[mid] < target:
            left = mid + 1
        else:
            right = mid
    return left


if __name__ == "__main__":
    arr = [1, 3, 5, 7, 9, 11]
    print("查找 7 的下标:", binary_search(arr, 7))
    print("第一个 >= 6 的下标:", lower_bound(arr, 6))
```

- **时间复杂度**：$O(\log n)$
- **空间复杂度**：$O(1)$

---

## 3. 常见易错点

1. `while left <= right` 还是 `while left < right`？
   - 闭区间 `[left, right]` 用 `<=`，更新时 `left = mid + 1`、`right = mid - 1`。
   - 左闭右开 `[left, right)` 用 `<`，更新时 `left = mid + 1`、`right = mid`。
2. 避免死循环：确保每轮循环搜索区间都在严格缩小。

---

## 4. 今日小练习

在包含重复元素的升序数组 `nums` 中（如 `[1, 2, 2, 2, 3, 4]`），尝试分别找出目标值 `2` 的**第一次出现位置**和**最后一次出现位置**。
