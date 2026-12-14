# Day 17：二叉搜索树（BST）

> 分类 `树结构` · 语言 `Python` · 预计学习时间 25 分钟

---

## 1. 拿着 30 号寄存牌来取包

寄存处用一棵树记录还没取走的包。你拿着 `30` 号牌，值班员先看根节点 `40`。他为什么敢跳过右边的整棵子树？

```text
         40
       /    \
     20      60
       \    /
       30  50
```

每个寄存号就是一个**键**。在二叉搜索树（Binary Search Tree，BST）中，对每个节点来说，**左子树的所有键都严格小于当前键，右子树的所有键都严格大于当前键**。本课用整数作键，重复键无效。既然 `40` 右边全是比它大的号，`30` 只能去左边找。

## 2. 手推查找路径

从根到当前节点的路径上，除当前节点外，其余节点都是它的祖先。每走一步，祖先的比较结果都会限制下一棵子树里的号码。

| 当前节点 | 祖先给当前位置的范围 | 查找 30 号时的决定 |
| --- | --- | --- |
| `40` | 无限制 | `30 < 40`，往左走 |
| `20` | `键 < 40` | `30 > 20`，往右走 |
| `30` | `20 < 键 < 40` | 相等，返回这个节点 |

如果查 `25`，也会经过 `40 → 20 → 30`。下一步该往左走，但 `30` 没有左孩子，查找就以 `None` 结束。每次转向都只排除了不可能含有目标的那一侧，所以走到空位置就能确定目标缺失。

## 3. 交班时检查登记表

沿用第 14 课的中序遍历，按“左子树 → 当前节点 → 右子树”读号。左边先读出 `20` 和 `30`，接着读根 `40`，右边先读 `50` 再读 `60`，合起来是 `[20, 30, 40, 50, 60]`。

每棵子树都遵守左小右大，所以中序序列**严格递增**。反过来也成立。选定任意节点，它的左子树都排在它之前，右子树都排在它之后。只要序列严格递增，左边的键就一定比它小，右边的键就一定比它大。

假如交班时把 `30` 抄成 `45`，它仍比父节点 `20` 大，却违反了祖先 `40` 给出的上限。中序序列变成 `[20, 45, 40, 50, 60]`，从 `45` 到 `40` 出现了下降。此时按查找规则去找 `45`，第一步就会走向右边，错过左边的记录。

因此，接手一份新表时可以先验证一次，确认合法后再反复查号。验证时给每棵子树带上上下界。向左走时用当前键收紧上界，向右走时用当前键收紧下界，另一端的限制原样保留。两端都不能取等号。

## 4. 用 Python 查找和验证

沿用第 14 课的 `TreeNode`。`search_bst` 在合法的 BST 中查找，返回原节点或 `None`。`is_valid_bst` 用栈保存待检查的节点和范围，边界里的 `None` 表示这一端没有限制。

```python
class TreeNode:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


def search_bst(root, target):
    node = root
    while node is not None:
        if target == node.value:
            return node
        if target < node.value:
            node = node.left
        else:
            node = node.right
    return None


def is_valid_bst(root):
    stack = [(root, None, None)]
    while stack:
        node, lower, upper = stack.pop()
        if node is None:
            continue
        if lower is not None and node.value <= lower:
            return False
        if upper is not None and node.value >= upper:
            return False
        stack.append((node.right, node.value, upper))
        stack.append((node.left, lower, node.value))
    return True


root = TreeNode(
    40,
    left=TreeNode(20, right=TreeNode(30)),
    right=TreeNode(60, left=TreeNode(50)),
)
wrong = TreeNode(
    40,
    left=TreeNode(20, right=TreeNode(45)),
    right=TreeNode(60, left=TreeNode(50)),
)

print("原表合法", is_valid_bst(root))
found = search_bst(root, 30)
print("查 30 号", found.value if found is not None else None)
print("查 25 号", search_bst(root, 25))
print("抄错后合法", is_valid_bst(wrong))
```

**预期结果**

```text
原表合法 True
查 30 号 30
查 25 号 None
抄错后合法 False
```

## 5. 为什么上下界足够？要花多少时间？

看看错表里的 `45` 是怎么被发现的。根没有限制。从 `40` 向左，`20` 的范围是 `(None, 40)`。再往右，`45` 的范围是 `(20, 40)`。弹出这个节点时，`45 >= 40`，函数立即返回 `False`。

每次检查通过后，当前键都在已有范围内。用它替换一端、保留另一端，孩子的范围就同时满足父节点和更早祖先的要求。若所有节点都通过，每个节点相对它的每位祖先都在正确的一侧，整棵树就合法。

空树合法，查任何号都返回 `None`。单节点树也合法，只有查它自己的键才会命中。即使某一端的界限是 `0`，也要照常比较，所以代码用 `is not None` 判断界限是否存在。

设树有 `n` 个节点，高度 `h` 按最长根到叶路径上的节点数计算。

- 查找每层最多看一个节点，最坏时间为 O(h)，辅助空间为 O(1)。左右子树的大小可能相差很大，一步未必能排除一半节点。树平衡时查找最多花 O(log n) 时间，退化成一条链时可能要 O(n) 时间。
- 验证最坏要检查全部节点，时间为 O(n)。沿一条路径向下检查时，栈中每层最多留下一个待查的兄弟分支，辅助空间为 O(h)。两段代码都不依赖递归调用。

## 6. 今日小练习

1. 在原表中分别查 `50` 和 `55`，写出经过的节点和最终返回值。

   **提示**　两次查找都会经过 `60`，在哪个节点做出的决定不同？

2. 把原表里的 `50` 抄成 `40`，它仍小于父节点 `60`。这棵树还合法吗？写出该位置的取值范围和整棵树的中序序列。

   **提示**　从根往右再往左，看看哪一个端点被取到了。
