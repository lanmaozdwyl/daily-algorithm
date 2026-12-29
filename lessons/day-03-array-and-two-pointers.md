# Day 03：数组与双指针技巧

> 分类：`线性结构` · 语言：`Python` · 预计学习时间：20 分钟

---

## 1. 什么是双指针？

双指针是指在遍历数组（或字符串）时，同时维护**两个下标变量**（例如 `left` 和 `right`，或者 `slow` 和 `fast`），通过协调移动它们，把原本需要两层循环的 $O(n^2)$ 做法优化成单次扫描的 $O(n)$。

常见的两种模式：
1. **对撞指针**：一左一右向中间靠拢（常用于有序数组、反转、回文判断）。
2. **快慢指针**：一快一慢同向移动（常用于原地去重、移除指定元素）。

---

## 2. 经典例题（Python 实现）

### 例 1：判断回文字符串（对撞指针）
```python
def is_palindrome(s: str) -> bool:
    left, right = 0, len(s) - 1
    while left < right:
        if s[left] != s[right]:
            return False
        left += 1
        right -= 1
    return True


if __name__ == "__main__":
    print("回文:", is_palindrome("level"))
```
- 时间复杂度：$O(n)$
- 空间复杂度：$O(1)$

### 例 2：有序数组的两数之和（对撞指针）
给定升序数组 `nums` 和目标值 `target`，找出和为 `target` 的两个数的下标。
```python
def two_sum_sorted(nums: list[int], target: int) -> list[int]:
    left, right = 0, len(nums) - 1
    while left < right:
        curr = nums[left] + nums[right]
        if curr == target:
            return [left, right]
        elif curr < target:
            left += 1   # 和太小，左指针右移增大
        else:
            right -= 1  # 和太大，右指针左移减小
    return []


if __name__ == "__main__":
    print("两数之和:", two_sum_sorted([2, 7, 11, 15], 9))
```

### 例 3：有序数组原地去重（快慢指针）
```python
def remove_duplicates(nums: list[int]) -> int:
    if not nums:
        return 0
    slow = 0
    for fast in range(1, len(nums)):
        if nums[fast] != nums[slow]:
            slow += 1
            nums[slow] = nums[fast]
    return slow + 1


if __name__ == "__main__":
    arr = [1, 1, 2, 2, 3, 4, 4]
    k = remove_duplicates(arr)
    print("去重后:", arr[:k])
```

---

## 3. 今日小练习

用双指针实现函数 `move_zeroes(nums: list[int]) -> None`：将数组中的所有 `0` 移动到末尾，同时保持非零元素的相对顺序，且要求**原地修改**（空间复杂度 $O(1)$）。
