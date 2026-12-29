# Day 26：拓扑排序：解决任务依赖与课程表问题

> 分类：`图论` · 语言：`Python` · 预计学习时间：25 分钟

---

## 1. 先修课程为什么需要拓扑排序？

大学选课时，想修《深度学习》得先修《微积分》和《线性代数》；工程构建时，想打包前端应用得先编译 TypeScript 和 CSS。我们可以用**有向边 `(u, v)`** 表示“必须先完成 `u`，才能开始 `v`”。

把所有节点排成一行线性顺序，使得**对于每一条有向边 `(u, v)`，`u` 都排在 `v` 的前面**——这就是**拓扑排序（Topological Sort）**。

注意一个关键事实：**只有有向无环图（DAG，Directed Acyclic Graph）才存在拓扑排序**。如果课程 A 依赖 B，B 又依赖 A，形成了环（循环依赖），那谁也开不了头，拓扑排序必然不存在。

---

## 2. Kahn 算法直觉：每次剥掉“没有前置依赖”的课

把依赖问题想象成撕日历任务：
- 统计每个节点当前还差几门先修课未完成——这就是该节点的**入度（in-degree）**；
- 任何入度为 `0` 的节点，说明它现在**可以直接开始**，放进队列 `queue`；
- 每从队列取出并“修完”一个节点 `u`，就把它指向的所有后续节点 `v` 的入度减 `1`；一旦某个 `v` 的入度降到 `0`，说明它的全部先修条件已满足，立刻入队；
- 重复直到队列为空。

最后只需检查**输出序列的长度是否等于总节点数 `num_nodes`**：
- 如果相等，说明所有任务都已排定，得到的就是一条合法拓扑序（可能有多种合法顺序，队列决定其中一种）；
- 如果**小于 `num_nodes`**，说明剩下的节点入度永远降不到 `0`，图中一定存在**环**（循环依赖）！

---

## 3. 手推课程表样例与有环反例

### 3.1 无环课程表（6 门课）

边列表（表示先修关系 `u → v`）：
`[(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5)]`

初始入度：`in_deg = [0, 1, 1, 2, 1, 1]`（只有 `0` 入度为 0）。

| 轮次 | 出队并修完 `u` | 更新后续节点入度 | 新入队（入度变 0） | 剩余队列 | 已输出 `order` |
| ---: | ---: | :--- | :--- | :--- | :--- |
| 初始 | — | — | `0` | `[0]` | `[]` |
| 1 | 0 | `1: 1→0`, `2: 1→0` | `1, 2` | `[1, 2]` | `[0]` |
| 2 | 1 | `3: 2→1` | 无 | `[2]` | `[0, 1]` |
| 3 | 2 | `3: 1→0` | `3` | `[3]` | `[0, 1, 2]` |
| 4 | 3 | `4: 1→0` | `4` | `[4]` | `[0, 1, 2, 3]` |
| 5 | 4 | `5: 1→0` | `5` | `[5]` | `[0, 1, 2, 3, 4]` |
| 6 | 5 | 无 | 无 | `[]` | `[0, 1, 2, 3, 4, 5]` |

`len(order) == 6 == num_nodes`，存在合法拓扑序 `[0, 1, 2, 3, 4, 5]`。

### 3.2 有环反例（3 门课互锁）

边列表：`[(0, 1), (1, 2), (2, 0)]`。

初始入度为 `[1, 1, 1]`，队列一开始就是空的！循环一次都不会执行，`order = []`，长度 `0 < 3`，立刻判定为**有环、无法完成**。

即使环前面挂着一条正常边 `[(3, 0), (0, 1), (1, 2), (2, 0)]`，`3` 虽然能出队并把 `0` 的入度从 `2` 降到 `1`，但 `0` 仍被 `2` 卡住，最终只输出 `[3]`，长度 `1 < 4`，同样能精准检测出环！

---

## 4. 用 Python 跑一遍

下面的实现会忽略重复边对入度的重复计数（避免重边造成入度多算 1 导致误判成环），并提供 `topological_sort` 和 `can_finish` 两个常用接口：

```python
from __future__ import annotations

from collections import deque


def topological_sort(num_nodes: int, edges: list[tuple[int, int]]) -> list[int]:
    """使用 Kahn 算法返回有向图的一条拓扑序；若存在环则返回空列表。"""
    if num_nodes < 0:
        raise ValueError("num_nodes must be non-negative")
    if num_nodes == 0:
        return []

    graph: list[list[int]] = [[] for _ in range(num_nodes)]
    in_degree = [0] * num_nodes
    seen_edges: set[tuple[int, int]] = set()

    for u, v in edges:
        if not (0 <= u < num_nodes and 0 <= v < num_nodes):
            raise ValueError(f"edge ({u}, {v}) out of range")
        if (u, v) in seen_edges:
            continue
        seen_edges.add((u, v))
        graph[u].append(v)
        in_degree[v] += 1

    queue = deque(node for node in range(num_nodes) if in_degree[node] == 0)
    order: list[int] = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in graph[node]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    return order if len(order) == num_nodes else []


def can_finish(num_nodes: int, edges: list[tuple[int, int]]) -> bool:
    """判断给定依赖关系下是否可以完成全部任务（即图是否为 DAG）。"""
    if num_nodes == 0:
        return True
    return len(topological_sort(num_nodes, edges)) == num_nodes


if __name__ == "__main__":
    dag_edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (4, 5)]
    print("DAG 拓扑序:", topological_sort(6, dag_edges))
    print("DAG 可完成:", can_finish(6, dag_edges))

    cycle_edges = [(0, 1), (1, 2), (2, 0)]
    print("有环拓扑序:", topological_sort(3, cycle_edges))
    print("有环可完成:", can_finish(3, cycle_edges))

    branch_cycle = [(3, 0), (0, 1), (1, 2), (2, 0)]
    print("带前置支路的有环可完成:", can_finish(4, branch_cycle))
```

**预期结果**

```text
DAG 拓扑序: [0, 1, 2, 3, 4, 5]
DAG 可完成: True
有环拓扑序: []
有环可完成: False
带前置支路的有环可完成: False
```

---

## 5. 正确性论证与复杂度

- **为何合法**：节点 `v` 只有在它的每一条入边起点 `u` 都被取出并将 `in_degree[v]` 减过 `1` 之后，入度才可能变为 `0` 并入队，因此每条边 `(u, v)` 都满足 `u` 排在 `v` 之前。
- **为何能判环**：假设算法结束时仍有未输出节点集合 `S`（非空）。对 `S` 中任意节点 `v`，它的入度仍大于 `0`，意味着至少存在一条来自 `S` 内部的入边 `u → v`。在有限集合 `S` 中不断逆着入边回溯，由抽屉原理必然重复访问节点，从而构成有向环。反过来，环上节点永远互等，不可能全部降到入度 `0`。
- **边界情况**：
  - `num_nodes == 0` 时返回 `[]`，`can_finish` 返回 `True`；
  - 自环 `(0, 0)` 会让 `in_degree[0] == 1`，正确判定有环；
  - 重复边用 `seen_edges` 去重，保证即使上游数据重复上报依赖也不会破坏计数；
  - **返回值小提示**：注意 `topological_sort(0, [])` 和“有环”都返回 `[]`，所以 `can_finish` 专门对 `num_nodes == 0` 返回 `True`。
- **复杂度**：设节点数为 `V`，边数为 `E`。每个节点最多入队出队一次，每条边最多处理一次，时间复杂度 `O(V + E)`，辅助空间 `O(V + E)`。

---

## 6. 今日小练习

1. 如果想在“当前所有可以同时修的课程”里，**优先选编号最小的那门课**（得到字典序最小的拓扑序），代码只需把哪个数据结构替换掉？

   **提示**：队列 `deque` 是先进先出，回想第 18 课学过的能每次弹出最小元素的结构。

   **参考方向**：把 `deque` 替换成最小堆 `heapq`（`heappush` / `heappop`），时间复杂度变为 `O((V + E) log V)`。

2. 用第 25 课的 BFS 层序思想想一想：如果大学每学期允许你**同时修任意多门先修条件已满足的课**，如何改写 Kahn 算法求出“修完所有课最少需要几个学期”？

   **提示**：参考第 15 课的层序遍历，每轮开始时记录 `len(queue)`，一次处理完当前层所有入度为 `0` 的课程即为 1 个学期。

   **参考方向**：每轮弹出本学期全部 `size = len(queue)` 门课并 `semesters += 1`，全部结束后若已修课程数等于 `num_nodes` 返回 `semesters`，否则表示有环无法完成。
