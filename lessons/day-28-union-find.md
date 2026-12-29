# Day 28：并查集（Union-Find）：高效维护连通性

> 分类：`数据结构` · 语言：`Python` · 预计学习时间：25 分钟

---

## 1. 什么问题需要并查集？

设想你在运维一个 6 台服务器的集群（编号 `0` 到 `5`）。网络拓扑会**不断动态变化**：管理员时不时接上一条网线“把服务器 `a` 和 `b` 连起来”，然后马上问你：“现在 `x` 和 `y` 是不是在同一个局域网里？”以及“目前一共剩几个互不连通的集群？”

如果每次查询都从头跑一遍 BFS/DFS（第 25 课），单次查询要 `O(V + E)`，面对几十万次动态连接和查询就会超时。**并查集（Disjoint Set Union / Union-Find）**专门用来高效维护“**不相交集合的合并与归属查询**”，均摊单次操作接近 **`O(1)`**！

---

## 2. 核心思想：每个集合选一个“老大（根节点）”

用数组 `parent` 记录每个节点的上级，初始化时**每个人都是自己的老大**：`parent[i] = i`，独立集合数 `count = n`。

- **查（`find(x)`）**：沿着 `parent` 一路往上找，直到遇到 `parent[r] == r`，这个 `r` 就是集合的代表元（根节点）；
- **并（`union(x, y)`）**：先找到各自的根 `rx = find(x)` 与 `ry = find(y)`。如果 `rx == ry`，说明已在同一集合，无需改动；否则把其中一个根挂到另一个根下面，并把 `count -= 1`；
- **连通判断（`connected(x, y)`）**：直接比较 `find(x) == find(y)`。

### 两项让它飞起来的优化

如果随便把大树挂到小树下面，树可能退化成一条长链，`find` 又会慢回 `O(n)`。工程上只需加两行优化：

1. **按秩合并（Union by Rank）**：维护一个 `rank` 数组近似表示树高。合并时始终让 **矮树（rank 小）挂到高树（rank 大）下面**；只有两棵树一样高时，新根的 `rank` 才加 `1`。这保证树高始终不超过 `O(log n)`。
2. **路径压缩（Path Compression）**：每次调用 `find(x)` 找到根 `root` 后，顺手把沿途经过的每个节点的 `parent` **直接改成 `root`**，把查询路径拍平！这样下一次再查这些节点时，只需一步就到根。为了避免极端深树触发递归栈上限，下面的代码采用**两遍迭代路径压缩**。

> 按秩合并 + 路径压缩合用时，`m` 次操作的均摊时间复杂度为 `O(α(n))`——`α` 是反阿克曼函数，对于宇宙中原子数量级以内的 `n`，`α(n) ≤ 4`，完全可以视作常数 `O(1)`！

---

## 3. 手推 6 节点集群演进表

初始状态（`n = 6`）：
`parent = [0, 1, 2, 3, 4, 5]`，`rank = [0, 0, 0, 0, 0, 0]`，`count = 6`。

按顺序执行合并操作：

| 步骤 | 操作 | 查找根 | 决策（谁挂谁） | `parent` | `rank` | `count` |
| ---: | :--- | :--- | :--- | :--- | :--- | ---: |
| 1 | `union(0, 1)` | `0, 1` | 同秩，1 挂 0，`rank[0] += 1` | `[0, 0, 2, 3, 4, 5]` | `[1, 0, 0, 0, 0, 0]` | 5 |
| 2 | `union(2, 3)` | `2, 3` | 同秩，3 挂 2，`rank[2] += 1` | `[0, 0, 2, 2, 4, 5]` | `[1, 0, 1, 0, 0, 0]` | 4 |
| 3 | `union(1, 3)` | `find(1)=0`, `find(3)=2` | 同秩，2 挂 0，`rank[0] += 1` | `[0, 0, 0, 2, 4, 5]` | `[2, 0, 1, 0, 0, 0]` | 3 |
| 4 | `connected(0, 3)` | `find(3)` 经 `2 → 0` | 触发路径压缩，`parent[3] = 0` | `[0, 0, 0, 0, 4, 5]` | `[2, 0, 1, 0, 0, 0]` | 3 |
| 5 | `union(0, 2)` | `0, 0` | 已在同一集合，返回 `False` | `[0, 0, 0, 0, 4, 5]` | `[2, 0, 1, 0, 0, 0]` | 3 |
| 6 | `union(4, 5)` | `4, 5` | 同秩，5 挂 4，`rank[4] += 1` | `[0, 0, 0, 0, 4, 4]` | `[2, 0, 1, 0, 1, 0]` | 2 |

注意第 4 步：查完 `connected(0, 3)` 之后，节点 `3` 的父指针已经直接指向根 `0`，以后再查 `find(3)` 只需 1 跳。

---

## 4. 用 Python 跑一遍

下面是带边界校验、按秩合并与迭代路径压缩的 `UnionFind` 模板，并附上一个典型应用 `count_provinces`（等价于无向图连通分量数）：

```python
from __future__ import annotations


class UnionFind:
    """支持路径压缩与按秩合并的并查集。"""

    def __init__(self, size: int) -> None:
        if size < 0:
            raise ValueError("size must be non-negative")
        self.parent = list(range(size))
        self.rank = [0] * size
        self._count = size

    def _validate(self, x: int) -> None:
        if not (0 <= x < len(self.parent)):
            raise ValueError(f"index {x} out of range")

    @property
    def count(self) -> int:
        """返回当前互不连通的集合数量。"""
        return self._count

    def find(self, x: int) -> int:
        """查找元素 x 所在集合的代表元，并对查询路径做迭代压缩。"""
        self._validate(x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, x: int, y: int) -> bool:
        """合并 x 与 y 所在集合；若原本不在同一集合则返回 True。"""
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            rx, ry = ry, rx
        self.parent[ry] = rx
        if self.rank[rx] == self.rank[ry]:
            self.rank[rx] += 1
        self._count -= 1
        return True

    def connected(self, x: int, y: int) -> bool:
        """判断 x 与 y 是否属于同一个集合。"""
        return self.find(x) == self.find(y)


def count_provinces(num_nodes: int, edges: list[tuple[int, int]]) -> int:
    """统计给定连接关系下的连通分组（省份）数量。"""
    uf = UnionFind(num_nodes)
    for u, v in edges:
        uf.union(u, v)
    return uf.count


if __name__ == "__main__":
    uf = UnionFind(6)
    print("合并 (0, 1):", uf.union(0, 1), "剩余组数:", uf.count)
    print("合并 (2, 3):", uf.union(2, 3), "剩余组数:", uf.count)
    print("合并 (1, 3):", uf.union(1, 3), "剩余组数:", uf.count)
    print("0 与 3 是否连通:", uf.connected(0, 3))
    print("压缩后 parent[3]:", uf.parent[3])
    print("重复合并 (0, 2):", uf.union(0, 2), "剩余组数:", uf.count)
    print("合并 (4, 5):", uf.union(4, 5), "剩余组数:", uf.count)
    print("省份数量:", count_provinces(6, [(0, 1), (2, 3), (1, 3), (4, 5)]))
```

**预期结果**

```text
合并 (0, 1): True 剩余组数: 5
合并 (2, 3): True 剩余组数: 4
合并 (1, 3): True 剩余组数: 3
0 与 3 是否连通: True
压缩后 parent[3]: 0
重复合并 (0, 2): False 剩余组数: 3
合并 (4, 5): True 剩余组数: 2
省份数量: 2
```

---

## 5. 边界、常见用途与复杂度

- **时间复杂度**：初始化 `O(n)`；`find`、`union`、`connected` 均摊 `O(α(n))`（工程视作近似 `O(1)`）；`count` 为 `O(1)`。
- **空间复杂度**：`parent` 与 `rank` 共 `O(n)`。
- **常见边界**：
  - `size == 0` 合法，`count` 为 `0`；负数 `size` 或越界下标抛出 `ValueError`；
  - 自己合并自己 `union(x, x)`：`rx == ry`，直接返回 `False`，`count` 不减少；
  - **重要限制**：标准并查集只擅长**合并**，**不支持直接拆边**（撤销合并）；如果业务要求动态删边，需要更高级的数据结构（如按时间离线分治）。
- **典型应用**：用 `union(u, v)` 返回 `False` 可以瞬间发现**无向图加边成环**（在 Kruskal 最小生成树算法里正是这么用！）。

---

## 6. 今日小练习

1. 在向无向图一条条添加边的过程中，如果 `uf.union(u, v)` 返回 `False`，这说明了什么？

   **提示**：连接前 `u` 和 `v` 已经属于同一个集合意味着它们之间本来就有一条路径。

   **参考方向**：说明新加的这条边 `(u, v)` 形成了**环**（冗余连接）。这正是判断无向图环和 Kruskal 算法跳过成环边的核心技巧。

2. 第 4 节的 `UnionFind` 没有保存“每个集合有多少个元素”。如果要新增一个 `O(1)` 查询的 `group_size(x)` 方法，只需多维护哪个数组，并在 `union` 里补哪一行？

   **提示**：初始化每个集合大小为 `1`，合并时把被挂接的子根大小累加到新根上。

   **参考方向**：新增 `self.size = [1] * size`，在 `union` 中执行 `self.parent[ry] = rx` 后补 `self.size[rx] += self.size[ry]`；查询 `group_size(x)` 返回 `self.size[self.find(x)]`。
