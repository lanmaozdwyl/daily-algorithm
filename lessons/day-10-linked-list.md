# Day 10：链表基础与反转链表

> 分类 `线性结构` · 语言 `Python` · 预计学习时间 25 分钟

---

## 1. 让歌单倒过来播放

你把编号为 7 的歌加了两次，歌单的顺序是 `7甲 → 2 → 7乙 → 5 → None`。现在想倒着听一遍，还想跳过倒序后第一次遇到的 7。该删甲还是乙？

用**单向链表**保存这份歌单。每次添加都会得到一个独立的**节点**，里面有曲目编号 `value` 和指向下一项的引用 `next`。甲乙是我们给两个节点做的记号，它们的 `value` 都是 7。`head` 指向第一项，最后一项的 `next` 为 `None`。空歌单的 `head` 也是 `None`。

回想 Day 03 的数组。在常用的 CPython 中，列表把对象引用连续存放，可以按下标在 O(1) 时间取到一项。链表节点可以分散在内存中，每个节点多存一个 `next`。只有头节点时，找第 4 项得沿箭头走 3 步。好处是只要拿到了前一个节点，摘下一项就不用搬动后面的所有项。

## 2. 改箭头前，先记住下一首

第一步要让原来的头 `7甲` 变成尾。如果直接写 `curr.next = None`，从它就走不到 2 了。**先用 `after` 保存原来的下一项**，再把箭头转向已经反转的那段。

用 `prev` 指向已反转部分的头，`curr` 指向还没动过的第一项。每轮改完箭头，把 `prev` 移到刚处理的节点，再让 `curr` 移到 `after`。下表每行都从两个新位置开始读，省略链尾的 `None`。

| 本轮改动 | 先保存的 `after` | 从 `prev` 出发 | 从 `curr` 出发 |
| --- | --- | --- | --- |
| 开始 | — | 空 | `7甲 → 2 → 7乙 → 5` |
| `7甲 → None` | 2 | `7甲` | `2 → 7乙 → 5` |
| `2 → 7甲` | 7乙 | `2 → 7甲` | `7乙 → 5` |
| `7乙 → 2` | 5 | `7乙 → 2 → 7甲` | `5` |
| `5 → 7乙` | `None` | `5 → 7乙 → 2 → 7甲` | 空 |

遮住最后两行试试看。第二轮结束时，从 2 可以走到甲，从乙可以走到 5。两段合起来仍有原来的四个节点。每轮都把右段的第一项接到左段最前面，右段余下的箭头保持原样。因此当 `curr` 为空时，`prev` 指向的就是完整的反转结果。

## 3. 短应用 · 只删第一个 7

现在要把 `5 → 7乙 → 2` 接成 `5 → 2`。先让 5 指向乙的下一项，再把乙的 `next` 设为 `None`。这样，即使别处还记着乙，也不能从乙走回歌单。**删一次就停**，末尾的甲仍在。

如果要删的是第一项，谁来改箭头？在头前临时加一个**哑节点**（dummy node），让 `dummy.next` 指向原来的头。每次只检查 `before.next`，跳过的都已确认不匹配，所以第一次命中就找对了。删头时改的是 `dummy.next`，最后统一返回它。哑节点的值不参与比较，填 0 也能正常删除编号 0。

## 4. 用 Python 跑一遍

将整段保存为 `day10.py`，用 Python 3.12 执行 `python3 day10.py`。两个函数都会在原节点上操作，请用返回值更新 `head`。代码中的 `==` 比较编号，`is` 检查两个名字是否指向同一个对象。

`Node(7, two)` 新建一个编号为 7、下一项为 `two` 的节点。`Node | None` 表示可以传节点或空值。定义 `Node` 类时，类名还不能直接使用，所以构造方法里给这段类型标注加了引号。

```python
from __future__ import annotations


class Node:
    def __init__(self, value: int, next_node: "Node | None" = None):
        self.value = value
        self.next = next_node


def reverse_list(head: Node | None) -> Node | None:
    prev = None
    curr = head
    while curr is not None:
        after = curr.next
        curr.next = prev
        prev = curr
        curr = after
    return prev


def delete_first(head: Node | None, target: int) -> Node | None:
    dummy = Node(0, head)
    before = dummy
    while before.next is not None:
        curr = before.next
        if curr.value == target:
            before.next = curr.next
            curr.next = None
            break
        before = curr
    return dummy.next


if __name__ == "__main__":
    seven_b = Node(7, Node(5))
    two = Node(2, seven_b)
    seven_a = Node(7, two)

    head = reverse_list(seven_a)
    order = []
    node = head
    while node is not None:
        order.append(node.value)
        node = node.next
    print("反转后", order)
    print("第一个 7 是乙", head.next is seven_b)

    head = delete_first(head, 7)
    print("5 的下一项是 2", head.next is two)
    print("2 后面保留了甲", two.next is seven_a)
    print("乙已断开", seven_b.next is None)
```

**预期结果**

```text
反转后 [5, 7, 2, 7]
第一个 7 是乙 True
5 的下一项是 2 True
2 后面保留了甲 True
乙已断开 True
```

## 5. 边界和开销

本课假设链表有限、无环，沿 `next` 最终能到达 `None`。空链表做两种操作都返回 `None`。单节点反转后还是原节点，删掉它就得到空链表。目标不存在时，删除函数返回原头，所有连接保持不变。

设有 `n` 个节点，一次编号比较按常数时间算。

| 操作 | 时间 | 额外空间 |
| --- | --- | --- |
| 迭代反转 | 每个节点改一次箭头，O(n) | O(1)，只保存几个引用 |
| 删除首个匹配 | 首项命中 O(1)，最坏查到末尾 O(n)，找到后改链 O(1) | O(1)，含一个哑节点 |

示例里的 `order` 只用来打印，另占 O(n) 空间。反转函数本身不需要这张表。

## 6. 今日小练习

1. 从原歌单开始，画出正确反转两轮后的两段。如果把 `curr = after` 写成 `curr = curr.next`，第一轮结束时 `curr` 指向哪里？函数会返回哪一段？
2. 单独拿出 `7甲 → 7乙 → 5`，连续两次调用 `head = delete_first(head, 7)`。每次的新头是谁？甲和乙分别在什么时候断开？

**提示**　第 1 题先画出改过的箭头，再读 `curr.next`。第 2 题画出哑节点，每次只看它指向的第一项。

**核对**　正确做两轮得到 `2 → 7甲` 和 `7乙 → 5`。写错后第一轮就读到 `None`，只返回甲。第 2 题第一次新头是乙，甲已断开。第二次新头是 5，乙也断开。
