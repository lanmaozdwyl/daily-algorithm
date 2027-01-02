# Day 27：最短路径：Dijkstra 算法

> 分类：`图论` · 语言：`Python` · 预计学习时间：25 分钟

---

## 1. 为什么 BFS 算不准地图导航？

第 15 课和第 25 课说过，BFS 能找到“**边数最少**”的路径。但地图导航关心的是“**总耗时最短**”或“**总里程最少**”——每条道路都有不同的权重（例如堵车路段 10 分钟，高架路段 2 分钟）：

- 直接走 `0 → 1`：只要 **1 条边**，但耗时 `10` 分钟；
- 绕道 `0 → 2 → 1`：要走 **2 条边**，但耗时 `3 + 2 = 5` 分钟！

BFS 按边数选出直达路线 `0 → 1`，耗时 `10` 分钟。要用最短的时间到达，就该走 `0 → 2 → 1`，只需 `5` 分钟。在**边权非负**的图中，可以用 **Dijkstra（迪杰斯特拉）算法**求从一个起点到各个节点的最短路径。

---

## 2. 核心思想：每次确定“目前离起点最近”的未锁定节点

把从起点 `start` 到各节点的当前已知最短距离记在 `dist` 数组里，初始时 `dist[start] = 0`，其余全部为 `inf`（无穷大）。维护一个最小堆 `heap`，存放 `(当前距离, 节点)`。

算法像水波一样按“累计耗时”由近及远扩散：
1. 从最小堆弹出距离最小的 `(d, u)`；
2. 如果 `d > dist[u]`，说明这是堆里留下的**过期旧记录**（以前找到过一条更短的路径并已更新过 `dist[u]`），直接跳过；
3. 否则，`u` 的最短距离 `dist[u] = d` 已经**永久确定**！检查 `u` 的每条出边 `u → v`（权重 `w`）：如果 `d + w < dist[v]`，就用更短的耗时更新 `dist[v] = d + w`，记录前驱 `parent[v] = u`，并把 `(d + w, v)` 压入堆中（这一步叫**松弛 Relaxation**）。

### 为什么它对非负权边一定正确？

关键前提：**所有边权 `w >= 0`**。当堆顶弹出距离最小的未确定节点 `u`（距离 `d`）时，任何其它尚未确定的路径想要绕到 `u`，必然得先经过堆里的另一个节点 `x`（距离 `>= d`），再加上若干非负边权，总长度只会 `>= d`，不可能比 `d` 更短！

### 负权边为什么会破坏它？

看一个 3 节点反例：`0 → 1`（权 `2`），`0 → 2`（权 `5`），`2 → 1`（权 `-10`）。
先弹出起点 `0`，再弹出 `1`。若此时就把到 `1` 的距离 `2` 定为最终结果，会漏掉经 `2` 绕行、总权重为 `5 + (-10) = -5` 的路径。有负权边时，Dijkstra 无法保证结果正确，可以改用 Bellman-Ford 等算法。本课代码在建图时就会拒绝负权边。

---

## 3. 手推 5 节点导航样例

有向带权边：`(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5), (3, 4, 3)`，起点 `0`。

初始：`dist = [0, inf, inf, inf, inf]`，`heap = [(0, 0)]`。

| 轮次 | 弹出 `(d, u)` | 是否过期 | 松弛操作与更新后的 `dist` | 堆中剩余元素（有序视图） |
| ---: | :--- | :---: | :--- | :--- |
| 1 | `(0, 0)` | 否 | `1: inf→4`, `2: inf→1` | `[(1, 2), (4, 1)]` |
| 2 | `(1, 2)` | 否 | `1: 4→3`, `3: inf→6` | `[(3, 1), (4, 1), (6, 3)]` |
| 3 | `(3, 1)` | 否 | `3: 6→4` | `[(4, 1), (4, 3), (6, 3)]` |
| 4 | `(4, 1)` | **是**（`4 > 3`） | 跳过 | `[(4, 3), (6, 3)]` |
| 5 | `(4, 3)` | 否 | `4: inf→7` | `[(6, 3), (7, 4)]` |
| 6 | `(6, 3)` | **是**（`6 > 4`） | 跳过 | `[(7, 4)]` |
| 7 | `(7, 4)` | 否 | 无出边 | `[]` |

最终距离：`dist = [0, 3, 1, 4, 7]`，从 `0` 到 `4` 的最短路径为 `0 → 2 → 1 → 3 → 4`，总耗时 `1 + 2 + 1 + 3 = 7`。

---

## 4. 用 Python 跑一遍

下面的代码严格校验边权非负，支持返回全部节点的最短距离数组以及指定终点的具体路径：

```python
from __future__ import annotations

import heapq
import math


def _build_weighted_graph(
    num_nodes: int,
    edges: list[tuple[int, int, int]],
) -> list[list[tuple[int, int]]]:
    if num_nodes < 0:
        raise ValueError("num_nodes must be non-negative")
    graph: list[list[tuple[int, int]]] = [[] for _ in range(num_nodes)]
    for u, v, weight in edges:
        if not (0 <= u < num_nodes and 0 <= v < num_nodes):
            raise ValueError(f"edge ({u}, {v}, {weight}) out of range")
        if weight < 0:
            raise ValueError("Dijkstra does not support negative edge weights")
        graph[u].append((v, weight))
    return graph


def _run_dijkstra(
    graph: list[list[tuple[int, int]]],
    start: int,
) -> tuple[list[int | float], list[int]]:
    num_nodes = len(graph)
    if not (0 <= start < num_nodes):
        raise ValueError(f"start {start} out of range")

    dist: list[int | float] = [math.inf] * num_nodes
    parent = [-1] * num_nodes
    dist[start] = 0
    heap: list[tuple[int | float, int]] = [(0, start)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, weight in graph[u]:
            cand = d + weight
            if cand < dist[v]:
                dist[v] = cand
                parent[v] = u
                heapq.heappush(heap, (cand, v))
    return dist, parent


def dijkstra(
    num_nodes: int,
    edges: list[tuple[int, int, int]],
    start: int,
) -> list[int | float]:
    """返回从 start 到所有节点的最短距离（不可达为 math.inf）。"""
    graph = _build_weighted_graph(num_nodes, edges)
    dist, _ = _run_dijkstra(graph, start)
    return dist


def shortest_path(
    num_nodes: int,
    edges: list[tuple[int, int, int]],
    start: int,
    target: int,
) -> tuple[int | float, list[int]]:
    """返回从 start 到 target 的最短距离及路径（不可达返回 (inf, [])）。"""
    if not (0 <= target < num_nodes):
        raise ValueError(f"target {target} out of range")
    graph = _build_weighted_graph(num_nodes, edges)
    dist, parent = _run_dijkstra(graph, start)
    if dist[target] == math.inf:
        return math.inf, []

    path: list[int] = []
    curr = target
    while curr != -1:
        path.append(curr)
        curr = parent[curr]
    path.reverse()
    return dist[target], path


if __name__ == "__main__":
    edges = [
        (0, 1, 4),
        (0, 2, 1),
        (2, 1, 2),
        (1, 3, 1),
        (2, 3, 5),
        (3, 4, 3),
    ]
    print("从 0 出发的最短距离:", dijkstra(5, edges, 0))
    distance, path = shortest_path(5, edges, 0, 4)
    print(f"0 到 4 最短耗时: {distance}, 路径: {path}")
```

**预期结果**

```text
从 0 出发的最短距离: [0, 3, 1, 4, 7]
0 到 4 最短耗时: 7, 路径: [0, 2, 1, 3, 4]
```

---

## 5. 边界与复杂度

- **时间复杂度**：设 `V` 为顶点数，`E` 为输入边数，平行边分别计数。假设加法和比较耗时为常数，初始化邻接表、距离表和前驱表需要 `O(V + E)` 时间。每条边至多触发一次成功松弛，平行边可能让同一节点在堆里留下多条记录。算上起点，入堆的记录至多有 `E + 1` 条。除起点外，所有记录的入堆和出堆共耗时 `O(E log(E + 1))`。总时间为 **`O(V + E log(E + 1))`**，无边时为 `O(V)`。简单图中 `E ≤ V²`，当 `V ≥ 2` 时，可化简为常见的 **`O((V + E) log V)`**。
- **空间复杂度**：邻接表 `O(V + E)`，距离表、前驱表与堆合计 `O(V + E)`。
- **为什么不需要在堆里修改元素（decrease-key）？** Python `heapq` 没有内置的“原地降低键值”操作。工程标准做法是直接压入更小的新 `(dist, node)`，等旧条目被弹出时靠 `if d > dist[u]: continue` 懒惰跳过，代码简洁且效率几乎一致。
- **常见边界**：
  - **不可达节点**：距离保持 `math.inf`，`shortest_path` 返回 `(math.inf, [])`；
  - **零权边**：允许 `weight == 0`，且只有严格变小（`cand < dist[v]`）才入堆，避免在零权环里死循环；
  - **重边**：两条 `0 → 1` 不同权重的边同时保留在邻接表中，堆会自然选出较短的一条；
  - **无向图**：只需将每条 `(u, v, w)` 同时插入 `(u, v, w)` 与 `(v, u, w)` 两条有向边即可。

---

## 6. 今日小练习

1. 上述样例里，如果只删去 `(2, 1, 2)`，其余边保持不变，`0` 到 `3` 的最短距离和路径分别是什么？

   **提示**：手算两条路线 `0 → 1 → 3` 和 `0 → 2 → 3` 的总耗时。

   **参考方向**：`0 → 1 → 3` 耗时 `4 + 1 = 5`，`0 → 2 → 3` 耗时 `1 + 5 = 6`，最短距离为 `5`，路径 `[0, 1, 3]`。

2. 假设所有边的权重都是 `0`，且从起点可以到达零权环 `0 → 1 → 0`。如果把第 4 节代码中 `if cand < dist[v]:` 的 `<` 误写成 `<=`，会发生什么？

   **提示**：追踪 `heap` 会不会变空。

   **参考方向**：会陷入死循环！`0` 和 `1` 的距离都是 `0`，每次 `0 + 0 <= 0` 都会重复入堆，队列永远不会清空。严格小于 `<` 是保证终止的关键细节。
