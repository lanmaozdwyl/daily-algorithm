# 窗口 A · Day 08、09 滑动窗口、前缀和与差分

本窗口从固定验收提交 `2ef1bb482d7bb63192f0f096bfc6e91febe03d83` 建立，分支为 `codex/lanmao-r2-08-09`，独立工作树为 `/Users/lanmao/.codex/worktrees/lanmao-r2-08-09/daily-algorithm`。范围只包含第 8、9 课正文、窗口专项测试和本报告。主目录、第一轮工作树及其他窗口文件未修改，没有推送、发布或远端写入。

## 课程内容

- [Day 08](../../lessons/day-08-sliding-window.md) 用水果店每小时订单净增量 `[4, -2, 3, 5, -1, 2]` 推导定长窗口的移出和移入。代码实现 `max_window_sum`，拒绝空窗口、越界的 `k` 和布尔值。短应用实现 `longest_unique_substring`，说明半开区间、左端只向右移动，以及重复字符导致的边界更新。
- [Day 09](../../lessons/day-09-prefix-sum.md) 延续订单记录，使用 `prefix[right] - prefix[left]` 查询静态半开区间。差分示例用 `diff[left] += delta` 和 `diff[right] -= delta` 登记两笔重叠更正，再通过一次累加恢复新账。代码实现 `range_sums` 和 `apply_range_adds`，明确空区间、空列表和无效端点。

两课都包含一个主要订单例子、手推表、正确性关键、边界、复杂度、完整 Python 围栏、可复现输出和两道带提示的练习。课程围栏没有打卡标记，打卡清单由发布器追加。

## 保存点

| 保存点 | 提交 |
| --- | --- |
| Day 08 正文 | `8b2f40a9d3c4ac65b4bda8c5bd8243c710f469e0` |
| Day 09 正文 | `72479266cfe33fefecb7a2b2a48ccd687decd209` |
| 窗口专项测试 | `cae7b1109a2840ba7682e65fcf2efa5a8be775c3` |
| 本报告 | `7851b993c444106b022ab1c2860a580cf289bbd4`（本次修订后以最终 HEAD 为准） |

## 本地验证

环境为 Python 3.12.16、macOS arm64 和 Git 2.50.1。测试只使用标准库，并从两篇 Markdown 读取唯一的 Python 围栏。围栏摘要用于提示代码需要重新审阅后才能更新测试。

| 命令 | 结果 | 退出码 |
| --- | --- | --- |
| `python3 -B -m unittest discover -s tests -p 'test_lessons_08_09.py' -v` | 8 项通过，0 失败，0 错误，0 跳过 | 0 |
| `python3 -B scripts/publish_daily.py --day 8 --dry-run` | 标题为 Day 08，标签为 `daily-algorithm` 和 `线性结构` | 0 |
| `python3 -B scripts/publish_daily.py --day 9 --dry-run` | 标题为 Day 09，标签为 `daily-algorithm` 和 `线性结构` | 0 |
| `git diff --check 2ef1bb482d7bb63192f0f096bfc6e91febe03d83...HEAD` | 无空白错误 | 0 |

专项测试用固定种子与直接求和、直接逐项更新的参照算法比对。第 8 课覆盖 160 组随机数组的全部合法窗口长度，另测全负数、空串、全重复、重复字符左端不得回退和并列时保留最早子串。第 9 课覆盖 120 组随机查询和 120 组随机批量更新，另测空列表、单项、空区间、重叠更正、输入保持以及负数、反向、越界、浮点端点和布尔端点。

课文围栏直接执行的标准输出分别为

```text
三小时最大净增量 7
最长无重复子串 梨桃橙 3
```

```text
各段净增量 [7, 10, 1, 0]
更正后 [4, 0, 5, 6, -2, 1]
原记录 [4, -2, 3, 5, -1, 2]
```

最终文件范围为两篇课文、`tests/test_lessons_08_09.py` 和本报告。基线到当前提交的 README、`state.json`、`curriculum.json` 与 `scripts/` 差异为空。

## 复验命令

在本窗口工作树根目录使用 Python 3.12，可重复运行以下命令

```sh
python3 -B -m unittest discover -s tests -p 'test_lessons_08_09.py' -v
python3 -B scripts/publish_daily.py --day 8 --dry-run
python3 -B scripts/publish_daily.py --day 9 --dry-run
git diff --check 2ef1bb482d7bb63192f0f096bfc6e91febe03d83...HEAD
git diff --name-status 2ef1bb482d7bb63192f0f096bfc6e91febe03d83...HEAD
git status --short --branch
git rev-parse HEAD
```

## 限制与回退

本窗口只完成本地课文、专项测试和离线预览，没有创建或修改 Issue，也没有验证远端状态。前缀和表适用于数据不变的静态查询，数据更正后需重新建表。差分登记便宜，但要得到完整新列表仍需一次 O(n) 恢复。

回退时可保留固定基线并删除本窗口提交，或在总控合并提交后使用对应的合并提交回退。不要重置其他窗口或修改真实发布历史。
