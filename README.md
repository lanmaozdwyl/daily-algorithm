# 每日一算法

30 天 Python 入门课程。先看 [课程表](#课程发布进度)，打开课文运行示例，做完练习后在对应 Issue 下打卡。关闭 Issue 可用来标记自己完成了这一课。

- **课稿**　[第 1 课](lessons/day-01-what-is-algorithm.md)到[第 30 课](lessons/day-30-review-and-roadmap.md)全部 30 课均已完稿，可直接阅读和运行。
- **发布**　以表中的北京时间日期和原 Issue 为准。待发布的课文也可以先学。
- **学习**　进度由你在原帖的勾选和留言记录。课程发布后不会自动计为学完。
- **协作**　多模型协作规则与交接快照见 [AGENTS.md](AGENTS.md)。

## 接收与补读

- 在 GitHub 仓库选择 **Watch → Custom → Issues** 或 **All Activity**，按需要开启邮件或移动通知。
- 工作流计划在北京时间每天 08:00 触发，GitHub 排队可能延迟。当天已有发布时，自动运行会跳过。
- 第 6–22 期原 Issue 为提纲，可直接点击下表链接阅读完整课稿，并继续在原帖打卡。

## 预览与测试

在仓库根目录使用 Python 3.9+（GitHub Actions 使用 Python 3.12）。以下命令在本地运行，无需 GitHub 登录。预览会显示课程正文和打卡清单，包含已经发布的课程；`--sync-readme` 仅按当前 `state.json` 重新渲染下方进度表，不修改 `state.json` 也不调用网络。

```sh
python3 -B scripts/publish_daily.py --day 23 --dry-run
python3 -B scripts/publish_daily.py --sync-readme
python3 -B -m unittest discover -s tests -v
```

第 1–30 课的每一个 Python 代码块均可独立复制运行（第 10、11、13、24–30 课已内置 `from __future__ import annotations`，兼容 Python 3.9+）。第 16 课的递归适合小网格和浅树。第 19 课会保存所有排列，请从三张车票开始。第 20 课可以先试 4 皇后，在纸上找出两种布局，再用代码核对计数。

发布器只检查示例语法。专项测试会核对第 6–30 课代码摘要、运行示例并检查输出，`tests/test_all_lessons_smoke.py` 覆盖第 1–30 课全量校验与独立运行。更新代码时先审阅变动，再更新测试摘要。GitHub 定时工作流只执行发布器测试。

## 维护发布进度

- `curriculum.json` 决定课程编号和路径，正文在 `lessons/`。发布前检查对应 Day 标题、具体讲解、Python 示例和练习。题目质量仍需人工审阅。缺稿或校验失败会停止，待补好该课后重试。后面的缺稿不影响当前课。
- 计划任务与手动入口共用一个并发组。手动运行 **Actions → Daily Algorithm Lesson** 会产生真实发布。留空按北京时间选择最早未发课程，显式编号允许单独发布尚未发布的课程，同一天也可以补发。对于已发布的编号直接跳过。
- `state.json` 中的 published 保存每课的日期、Issue 编号和链接。last_published_day 表示最高已发编号。按最早缺项补课，保留中间的空缺。
- 创建前核对机器人创建的公开及已关闭课程 Issue。创建回执或进度推送失败时，先核对仓库最新进度以及已开、已关的 Issue。确认唯一匹配后再重跑，程序可复用原编号、链接和日期。匹配歧义、状态冲突或查询失败时先人工核实，保留评论和打卡。旧课若同时失去标题编号和标签，可能无法自动找回。

## 课程发布进度

<!-- PROGRESS_START -->
已发布 **26 / 30** 课。学习完成情况请查看各期 Issue 的打卡记录。

| 天数 | 分类 | 主题 | 发布状态（北京时间） | Issue |
| :---: | :---: | :--- | :---: | :---: |
| Day 01 | 基础入门 | [什么是算法？为什么要用算法？它能干什么？](lessons/day-01-what-is-algorithm.md) | 已发布 2026-12-08 | [#1](https://github.com/lanmaozdwyl/daily-algorithm/issues/1) |
| Day 02 | 基础入门 | [时间复杂度与空间复杂度（大 O 表示法）](lessons/day-02-time-space-complexity.md) | 已发布 2026-12-09 | [#2](https://github.com/lanmaozdwyl/daily-algorithm/issues/2) |
| Day 03 | 线性结构 | [数组与双指针技巧](lessons/day-03-array-and-two-pointers.md) | 已发布 2026-12-10 | [#3](https://github.com/lanmaozdwyl/daily-algorithm/issues/3) |
| Day 04 | 查找算法 | [二分查找：每次排除一半的威力](lessons/day-04-binary-search.md) | 已发布 2026-12-11 | [#4](https://github.com/lanmaozdwyl/daily-algorithm/issues/4) |
| Day 05 | 数据结构 | [哈希表：用空间换时间的经典思想](lessons/day-05-hash-table.md) | 已发布 2026-12-12 | [#5](https://github.com/lanmaozdwyl/daily-algorithm/issues/5) |
| Day 06 | 排序算法 | [基础排序：冒泡、选择与插入排序](lessons/day-06-sorting-basics.md) | 已发布 2026-12-13 | [#6](https://github.com/lanmaozdwyl/daily-algorithm/issues/6) |
| Day 07 | 排序算法 | [分治思想：归并排序与快速排序](lessons/day-07-merge-and-quick-sort.md) | 已发布 2026-12-14 | [#7](https://github.com/lanmaozdwyl/daily-algorithm/issues/7) |
| Day 08 | 线性结构 | [滑动窗口：高效处理连续子数组与子串](lessons/day-08-sliding-window.md) | 已发布 2026-12-16 | [#8](https://github.com/lanmaozdwyl/daily-algorithm/issues/8) |
| Day 09 | 线性结构 | [前缀和与差分数组](lessons/day-09-prefix-sum.md) | 已发布 2026-12-16 | [#9](https://github.com/lanmaozdwyl/daily-algorithm/issues/9) |
| Day 10 | 线性结构 | [链表基础与反转链表](lessons/day-10-linked-list.md) | 已发布 2026-12-17 | [#10](https://github.com/lanmaozdwyl/daily-algorithm/issues/10) |
| Day 11 | 数据结构 | [栈与队列：先进后出与先进先出](lessons/day-11-stack-and-queue.md) | 已发布 2026-12-18 | [#11](https://github.com/lanmaozdwyl/daily-algorithm/issues/11) |
| Day 12 | 数据结构 | [单调栈：快速寻找下一个更大元素](lessons/day-12-monotonic-stack.md) | 已发布 2026-12-19 | [#12](https://github.com/lanmaozdwyl/daily-algorithm/issues/12) |
| Day 13 | 核心思想 | [递归思维：把大问题拆成相同的小问题](lessons/day-13-recursion.md) | 已发布 2026-12-20 | [#13](https://github.com/lanmaozdwyl/daily-algorithm/issues/13) |
| Day 14 | 树结构 | [二叉树与前中后序遍历](lessons/day-14-binary-tree-traversal.md) | 已发布 2026-12-21 | [#14](https://github.com/lanmaozdwyl/daily-algorithm/issues/14) |
| Day 15 | 搜索算法 | [广度优先搜索（BFS）与层序遍历](lessons/day-15-bfs-level-order.md) | 已发布 2026-12-22 | [#15](https://github.com/lanmaozdwyl/daily-algorithm/issues/15) |
| Day 16 | 搜索算法 | [深度优先搜索（DFS）](lessons/day-16-dfs-and-tree-problems.md) | 已发布 2026-12-23 | [#16](https://github.com/lanmaozdwyl/daily-algorithm/issues/16) |
| Day 17 | 树结构 | [二叉搜索树（BST）](lessons/day-17-bst.md) | 已发布 2026-12-24 | [#17](https://github.com/lanmaozdwyl/daily-algorithm/issues/17) |
| Day 18 | 数据结构 | [堆与优先队列（Top K 问题）](lessons/day-18-heap-and-priority-queue.md) | 已发布 2026-12-25 | [#18](https://github.com/lanmaozdwyl/daily-algorithm/issues/18) |
| Day 19 | 核心思想 | [回溯算法（上）：排列、组合与子集](lessons/day-19-backtracking-subsets.md) | 已发布 2026-12-26 | [#19](https://github.com/lanmaozdwyl/daily-algorithm/issues/19) |
| Day 20 | 核心思想 | [回溯算法（下）：剪枝优化与 N 皇后](lessons/day-20-backtracking-pruning.md) | 已发布 2026-12-27 | [#20](https://github.com/lanmaozdwyl/daily-algorithm/issues/20) |
| Day 21 | 核心思想 | [贪心算法：每一步都选当前最优](lessons/day-21-greedy-basics.md) | 已发布 2026-12-28 | [#21](https://github.com/lanmaozdwyl/daily-algorithm/issues/21) |
| Day 22 | 动态规划 | [动态规划入门：从爬楼梯到状态转移方程](lessons/day-22-dp-intro.md) | 已发布 2026-12-29 | [#22](https://github.com/lanmaozdwyl/daily-algorithm/issues/22) |
| Day 23 | 动态规划 | [动态规划经典：0-1 背包问题](lessons/day-23-dp-knapsack.md) | 已发布 2026-12-30 | [#23](https://github.com/lanmaozdwyl/daily-algorithm/issues/23) |
| Day 24 | 动态规划 | [动态规划进阶：最长递增子序列与编辑距离](lessons/day-24-dp-subsequence.md) | 已发布 2026-12-31 | [#24](https://github.com/lanmaozdwyl/daily-algorithm/issues/24) |
| Day 25 | 图论 | [图论基础：邻接表、邻接矩阵与遍历](lessons/day-25-graph-representation.md) | 已发布 2027-01-01 | [#25](https://github.com/lanmaozdwyl/daily-algorithm/issues/25) |
| Day 26 | 图论 | [拓扑排序：解决任务依赖与课程表问题](lessons/day-26-topological-sort.md) | 已发布 2027-01-02 | [#26](https://github.com/lanmaozdwyl/daily-algorithm/issues/26) |
| Day 27 | 图论 | [最短路径：Dijkstra 算法](lessons/day-27-dijkstra.md) | 待发布 | - |
| Day 28 | 数据结构 | [并查集（Union-Find）：高效维护连通性](lessons/day-28-union-find.md) | 待发布 | - |
| Day 29 | 数据结构 | [前缀树（Trie）：搜索引擎自动补全的原理](lessons/day-29-trie.md) | 待发布 | - |
| Day 30 | 总结提升 | [30 天复盘与算法实战方法论](lessons/day-30-review-and-roadmap.md) | 待发布 | - |
<!-- PROGRESS_END -->
