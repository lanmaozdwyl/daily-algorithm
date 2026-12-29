# Day 25：图论基础：邻接表、邻接矩阵与遍历

> 分类：`图论` · 语言：`Python` · 预计学习时间：25 分钟

---

## 1. 为什么需要“图”？

前几课学的数组是一条线，链表是一串节点，树是一个只能从父节点走向子节点的层级结构。可现实世界里，很多关系既不是线性的，也不是严格的树：

- **地铁/公交站网**：站与站之间可以互达（**无向边**），而且可能绕成环；
- **社交关系**：关注可以是单向的（**有向边**），好友通常是双向的（无向边）；
- **任务依赖 / 网页超链接**：节点 A 指向节点 B，不代表 B 也指向 A。

**图（Graph）**由**顶点集合 `V`**（也叫节点）和**边集合 `E`** 组成，记作 `G = (V, E)`。遇到可能存在环或孤立节点的网状关系时，图是最通用的建模工具。这一课先掌握图的两种基础存储方式，再把 BFS 与 DFS 从“树和网格”推广到任意一般图。

---

## 2. 邻接表 vs 邻接矩阵

假设有 `V = 6` 个社区站点（编号 `0` 到 `5`），无向边为：
`[(0, 1), (0, 2), (1, 3), (2, 3), (4, 5)]`。

注意站点 `4` 与 `5` 和前面四个站点不连通——整个图由 **2 个连通分量**组成。

### 2.1 邻接矩阵（Adjacency Matrix）

用一个 `V × V` 的二维方阵 `matrix` 表示图，`matrix[u][v] = 1` 表示存在从 `u` 到 `v` 的边，否则为 `0`。对于无向图，矩阵是对称的（`matrix[u][v] == matrix[v][u]`）。

- **优点**：查询“节点 `u` 和 `v` 之间有没有直接边”只需 `O(1)` 下标访问；
- **缺点**：哪怕图里只有几条边（稀疏图），也必须开满 `O(V²)` 空间；遍历一个节点的邻居要扫一整行 `O(V)`。

### 2.2 邻接表（Adjacency List）

给每个节点 `u` 维护一个列表 `graph[u]`，只存与 `u` 直接相连的邻居编号：

| 节点 `u` | 邻居 `graph[u]`（升序） |
| ---: | :--- |
| 0 | `[1, 2]` |
| 1 | `[0, 3]` |
| 2 | `[0, 3]` |
| 3 | `[1, 2]` |
| 4 | `[5]` |
| 5 | `[4]` |

- **优点**：只存真实存在的边，空间复杂度为 `O(V + E)`；在稀疏图（如百万用户的社交网、全国道路网）上远比矩阵省内存，遍历邻居也更快；
- **缺点**：查询两点是否有边需要扫描该节点的邻居列表，最坏 `O(deg(u))`。

> **经验法则**：工程和算法题里，绝大多数图都是稀疏图（`E ≪ V²`），默认优先选用**邻接表**。只有节点很少且边很密（如 `V <= 500`）时，才优先考虑邻接矩阵。

---

## 3. 在一般图上做 BFS 与 DFS（防止死循环）

树没有环，所以从根往下走永远不会回到祖先。**一般图有环**，如果遍历时不记账，会在 `0 → 1 → 3 → 2 → 0` 里无限兜圈！解决办法非常简单：维护一个 `visited` 集合，**确保每个节点只被访问一次**。

从节点 `0` 出发（邻居按升序存放），分别手推 BFS 与 DFS：

### 3.1 BFS（广度优先，使用队列）

关键铁律：**节点一入队就立刻标记 `visited`**，而不是出队时才标记。否则在像 `0 - 1 - 3`、`0 - 2 - 3` 这样的菱形结构中，节点 `3` 会被 `1` 和 `2` 重复入队两次。

| 步骤 | 出队节点 | 未访问邻居（入队并立即标记） | 操作后队列 | 访问顺序 `order` |
| ---: | ---: | :--- | :--- | :--- |
| 初始 | — | `0` 入队 | `[0]` | `[]` |
| 1 | 0 | `1, 2` | `[1, 2]` | `[0]` |
| 2 | 1 | `3`（`0` 已访问） | `[2, 3]` | `[0, 1]` |
| 3 | 2 | 无（`0, 3` 均已访问） | `[3]` | `[0, 1, 2]` |
| 4 | 3 | 无 | `[]` | `[0, 1, 2, 3]` |

可以看到 BFS 按离起点 `0` 的“最少边数层序”推进：先第 0 层 `{0}`，再第 1 层 `{1, 2}`，最后第 2 层 `{3}`。

### 3.2 DFS（深度优先，使用递归或显式栈）

每次沿第一条未访问的邻居一路探到底，无路可走再退回上一层换分支：
`0 → 1 → 3 → 2`（`2` 的邻居 `0, 3` 均已访问，回溯结束），得到 `[0, 1, 3, 2]`。

### 3.3 统计连通分量

从 `0` 出发只覆盖了 `{0, 1, 2, 3}`，没有触达 `{4, 5}`。因此要遍历整个图（或统计有多少个互不相连的“岛屿/子网”），必须在外面加一层 `for node in range(num_nodes):`，每遇到一个未访问节点就启动一次 BFS/DFS，并把分量计数加 `1`。

---

## 4. 用 Python 跑一遍

下面的代码实现了邻接表、邻接矩阵、BFS、DFS（用显式栈避免大图触发递归栈溢出）以及连通分量计数：

```python
from __future__ import annotations

from collections import deque


def build_adjacency_list(
    num_nodes: int,
    edges: list[tuple[int, int]],
    directed: bool = False,
) -> list[list[int]]:
    """构建邻接表并按邻居编号升序排列（保留唯一邻居）。"""
    if num_nodes < 0:
        raise ValueError("num_nodes must be non-negative")
    neighbors: list[set[int]] = [set() for _ in range(num_nodes)]
    for u, v in edges:
        if not (0 <= u < num_nodes and 0 <= v < num_nodes):
            raise ValueError(f"edge ({u}, {v}) out of range")
        neighbors[u].add(v)
        if not directed:
            neighbors[v].add(u)
    return [sorted(items) for items in neighbors]


def build_adjacency_matrix(
    num_nodes: int,
    edges: list[tuple[int, int]],
    directed: bool = False,
) -> list[list[int]]:
    """构建邻接矩阵，有边为 1，无边为 0。"""
    if num_nodes < 0:
        raise ValueError("num_nodes must be non-negative")
    matrix = [[0] * num_nodes for _ in range(num_nodes)]
    for u, v in edges:
        if not (0 <= u < num_nodes and 0 <= v < num_nodes):
            raise ValueError(f"edge ({u}, {v}) out of range")
        matrix[u][v] = 1
        if not directed:
            matrix[v][u] = 1
    return matrix


def bfs_order(graph: list[list[int]], start: int) -> list[int]:
    """从 start 出发返回广度优先访问顺序。"""
    if not (0 <= start < len(graph)):
        raise ValueError(f"start {start} out of range")
    visited = {start}
    queue = deque([start])
    order: list[int] = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in graph[node]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return order


def dfs_order(graph: list[list[int]], start: int) -> list[int]:
    """使用显式栈从 start 出发返回深度优先访问顺序。"""
    if not (0 <= start < len(graph)):
        raise ValueError(f"start {start} out of range")
    visited: set[int] = set()
    stack = [start]
    order: list[int] = []
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        # 逆序入栈，使较小编号的邻居先被弹出访问
        for nxt in reversed(graph[node]):
            if nxt not in visited:
                stack.append(nxt)
    return order


def count_components(num_nodes: int, edges: list[tuple[int, int]]) -> int:
    """统计无向图的连通分量个数。"""
    graph = build_adjacency_list(num_nodes, edges, directed=False)
    visited: set[int] = set()
    components = 0
    for node in range(num_nodes):
        if node in visited:
            continue
        components += 1
        for reached in bfs_order(graph, node):
            visited.add(reached)
    return components


if __name__ == "__main__":
    n = 6
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (4, 5)]
    adj_list = build_adjacency_list(n, edges)
    adj_matrix = build_adjacency_matrix(n, edges)
    print("邻接表:", adj_list)
    print("节点 0 的矩阵行:", adj_matrix[0])
    print("从 0 出发 BFS:", bfs_order(adj_list, 0))
    print("从 0 出发 DFS:", dfs_order(adj_list, 0))
    print("连通分量数:", count_components(n, edges))
```

**预期结果**

```text
邻接表: [[1, 2], [0, 3], [0, 3], [1, 2], [5], [4]]
节点 0 的矩阵行: [0, 1, 1, 0, 0, 0]
从 0 出发 BFS: [0, 1, 2, 3]
从 0 出发 DFS: [0, 1, 3, 2]
连通分量数: 2
```

---

## 5. 边界与复杂度

- **复杂度**（设节点数为 `V`，边数为 `E`）：
  - 构建邻接表（含去重排序）：`O(V + E log V)`，空间 `O(V + E)`；若不去重不排序，则是标准 `O(V + E)`。
  - 构建邻接矩阵：时间与空间均为 `O(V²)`。
  - 基于邻接表的 BFS / DFS：每个可达节点和边最多各处理一次，时间 `O(V + E)`，辅助空间 `O(V)`（最坏情况下队列/栈和 `visited` 同时存满节点）。
- **常见边界**：
  - 空图 `num_nodes = 0`：`count_components(0, [])` 返回 `0`；
  - 孤立节点：没有边的 `k` 个节点各自是一个连通分量，共 `k` 个；
  - 重边与自环：代码里邻接表用 `set` 去重，自环会被 `visited` 安全跳过，不会死循环；
  - 显式栈 DFS 的细节：只有弹出后才标记 `visited` 并做 `if node in visited: continue`，这样既不会漏掉更深的邻居，也不会重复记录同一节点。

---

## 6. 今日小练习

1. 如果把边集合改成有向边 `[(0, 1), (1, 2), (2, 0), (3, 2)]`，邻接表里哪些节点没有出边？从 `0` 出发 BFS 能到达节点 `3` 吗？

   **提示**：有向图只在 `u → v` 方向记录邻居，不反向添加。

   **参考方向**：`0 → [1]`、`1 → [2]`、`2 → [0]`、`3 → [2]`，四个节点都有出边；但从 `0` 出发只能到达 `{0, 1, 2}`，无法到达 `3`（`3` 只有出边没有入边）。

2. 思考一下：如果一个无向图有 `n` 个节点且每条边权重相同，想求从起点 `0` 到节点 `t` 的**最少换乘次数**，应该选 BFS 还是 DFS？为什么？

   **提示**：回顾 BFS 与 DFS 探索邻居的先后顺序差异。

   **参考方向**：应选 BFS。BFS 严格按距离起点的边数一层层展开，第一次碰到 `t` 时的层数必然是最少边数；DFS 可能绕远路先到达 `t`。
