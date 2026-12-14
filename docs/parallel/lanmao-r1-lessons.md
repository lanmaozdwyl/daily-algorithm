# 窗口 A · Day 06、07 排序课程与示例测试

任务 `lanmao-r1-lessons` 在分支 `codex/lanmao-r1-lessons` 上从 `75f0874ad6a22272bff1ab5e33d796f63030c392` 开始。范围仅含课程表指定的两份 Markdown、`tests/test_sorting_lessons.py` 和本报告。

## 基线复现

课程表共 30 天，文件只到 Day 05。发布记录已有 6 条，第 6 条关联 Issue #6。缺稿时基线脚本会使用通用模板，两次离线预览都退出 0，Day 06 和 07 的正文含清单分别为 374 和 379 个字符。预览只显示标题、标签和长度，验收还要核对实际拼接的全文。预览前后 `README.md` 和 `state.json` 的 SHA-256 一致。

## 阶段记录

1. 已补齐 [Day 06](../../lessons/day-06-sorting-basics.md)。用工单优先级 `[3, 4, 3, 1, 2]` 逐轮推演三种原地排序。直接运行围栏代码得到预期输出，三者均返回传入列表。跟踪两个 3 的身份，确认冒泡、插入保序，交换式选择排序在该例换序。实测练习中的冒泡比较 7 次，等值插入保序。阶段检查退出 0。
2. 已补齐 [Day 07](../../lessons/day-07-merge-and-quick-sort.md)。按位置拆分后归并与按值三路分组后拼接都稳定、保留输入并返回新列表。围栏输出和同级顺序检查通过。跟踪快排调用，确认全等时两个子组均空，`[5, 3, 1, 2, 4]` 依次以 1、2、3、4 为基准，练习中的首次划分和结果一致。阶段检查退出 0。
3. 待用 unittest 测试两课审阅过的示例、输出和边界行为，核对离线正文、打卡清单和只读性。

首次复现与计划见 `d3edc845088e0861afed833e84e8519833910d14`。Day 06 实现见 `34869c33957af5d71a58ed59ea1377bc212e1332`。

## 复验命令

在仓库根目录使用 Python 3.12 和标准库，保留首次校验值用于前后比较。

```sh
before=$(shasum -a 256 README.md state.json)
python3 -B -m unittest discover -s tests -p 'test_sorting_lessons.py' -v
python3 -B scripts/publish_daily.py --day 6 --dry-run
python3 -B scripts/publish_daily.py --day 7 --dry-run
test "$before" = "$(shasum -a 256 README.md state.json)"
git diff --exit-code 75f0874ad6a22272bff1ab5e33d796f63030c392 -- README.md state.json
```

## 限制与回退

本地补稿不会改写已发布 Issue。Day 08–30 仍待编写，发布校验与跨分支联合试跑另行验收。未合入时保留本分支并沿用固定基线即可。若已集成，按提交的倒序撤销本窗口的改动，保持发布记录和线上互动不变。
