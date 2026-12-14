# 窗口 A · Day 06、07 排序课程与示例测试

任务 `lanmao-r1-lessons` 在分支 `codex/lanmao-r1-lessons` 上从 `75f0874ad6a22272bff1ab5e33d796f63030c392` 开始。范围仅含课程表指定的两份 Markdown、`tests/test_sorting_lessons.py` 和本报告。

## 基线复现

课程表共 30 天，文件只到 Day 05。发布记录已有 6 条，第 6 条关联 Issue #6。缺稿时基线脚本会使用通用模板，两次离线预览都退出 0，Day 06 和 07 的正文含清单分别为 374 和 379 个字符。预览只显示标题、标签和长度，验收还要核对实际拼接的全文。预览前后 `README.md` 和 `state.json` 的 SHA-256 一致。

## 阶段记录

1. 已补齐 [Day 06](../../lessons/day-06-sorting-basics.md)。用工单优先级 `[3, 4, 3, 1, 2]` 逐轮推演三种原地排序。直接运行围栏代码得到预期输出，三者均返回传入列表。跟踪两个 3 的身份，确认冒泡、插入保序，交换式选择排序在该例换序。实测练习中的冒泡比较 7 次，等值插入保序。阶段检查退出 0。
2. 已补齐 [Day 07](../../lessons/day-07-merge-and-quick-sort.md)。按位置拆分后归并与按值三路分组后拼接都稳定、保留输入并返回新列表。围栏输出和同级顺序检查通过。跟踪快排调用，确认全等时两个子组均空，`[5, 3, 1, 2, 4]` 依次以 1、2、3、4 为基准，练习中的首次划分和结果一致。阶段检查退出 0。
3. [测试](../../tests/test_sorting_lessons.py)只读取这两份 Markdown。以 SHA-256 限定已审阅的 Python 围栏，分别执行整段代码，核对打印结果，再调用五种函数。后续改动围栏需要先审阅并更新摘要。递归用例用 `Mock(wraps=...)` 记录子调用，排序始终由课文实现完成。`sorted` 只作测试参照。

| 保存点 | 提交 |
| --- | --- |
| 复现与计划 | `d3edc845088e0861afed833e84e8519833910d14` |
| Day 06 | `34869c33957af5d71a58ed59ea1377bc212e1332` |
| Day 07 | `5447984b4f5f96712b3a2e3c7bc247d36bbf5d6e` |
| Markdown 示例测试 | `90cdbf2856e44fa875739e3975f6b7c75b183a88` |

## 本地验证

验证环境为 macOS arm64、Python 3.12.16 标准库和 Git 2.50.1。未使用第三方依赖或访问 GitHub。

| 检查 | 结果 | 退出码 |
| --- | --- | --- |
| unittest | 9 项通过，0 失败，0 错误，0 跳过 | 0 |
| 两个 Python 围栏单独保存为脚本并执行 | 两份标准输出与课文的预期结果逐字一致 | 各 0 |
| Day 06 离线预览 | 正文 4,005 字符，附清单后 4,093 字符 | 0 |
| Day 07 离线预览 | 正文 4,546 字符，附清单后 4,634 字符 | 0 |
| 两天离线全文核对 | 标题与课程表一致，去掉尾部清单后与各自课文去首尾空白的结果一致，每篇仅一份清单、三项 | 0 |
| 只读检查 | `README.md`、`state.json` 前后 SHA-256 相同，与固定基线也无差异 | 0 |

每个函数都验证排序结果、输入是否保留及返回值是否为原对象。每种实现使用 9 组指定输入（含空、单项、升序、逆序、重复、负数、全等）、由 −1、0、1 构成的长度 0 至 6 的全部 1,093 个列表，以及种子 607 的 100 组随机输入。另查工单身份顺序、冒泡比较次数、归并拆分、快排全等与极端划分。

本轮只做本地实跑和离线预览。未模拟创建 Issue，未运行窗口 B 的联合测试、远端 CI 或真实发布，线上结果未验证。

## 复验命令

在本分支仓库根目录使用 Python 3.12 和标准库，保留首次校验值用于前后比较。若用 `git archive` 导出的副本复测，可在原工作树单独运行 Git 检查。

```sh
before=$(shasum -a 256 README.md state.json)
python3 -B -m unittest discover -s tests -p 'test_sorting_lessons.py' -v
python3 -B scripts/publish_daily.py --day 6 --dry-run
python3 -B scripts/publish_daily.py --day 7 --dry-run
test "$before" = "$(shasum -a 256 README.md state.json)"
```

基线脚本只打印正文长度。以下命令在同一离线预览路径上用标准库读取函数返回前的 `issue_body`，逐字核对正文。它针对本分支的脚本结构，后续发布器若改了变量或拆分函数，需按新结构核实。

```sh
python3 -B - <<'PY'
import json
import sys
from pathlib import Path
from scripts import publish_daily

def capture(frame, event, arg):
    if event == "return" and frame.f_code is publish_daily.main.__code__:
        bodies.append(frame.f_locals["issue_body"])

days = json.loads(Path("curriculum.json").read_text(encoding="utf-8"))["days"]
for day in (6, 7):
    item, = [row for row in days if row["day"] == day]
    lesson = Path(item["file"]).read_text(encoding="utf-8").strip()
    assert lesson.startswith(f"# Day {day:02d}：{item['title']}\n")
    bodies = []
    sys.argv = ["publish_daily.py", "--day", str(day), "--dry-run"]
    sys.setprofile(capture)
    try:
        result = publish_daily.main()
    finally:
        sys.setprofile(None)
    assert result == 0
    body, = bodies
    text, footer = body.split("\n\n---\n### 今日打卡\n")
    assert text == lesson and body.count("今日打卡") == 1
    assert len(footer.splitlines()) == 3 and body.count("- [ ] ") == 3
    print(day, len(lesson), len(body), "正文一致，打卡清单 1 份 3 项")
PY
```

在 Git 工作树确认边界和固定起点。

```sh
git diff --exit-code 75f0874ad6a22272bff1ab5e33d796f63030c392 -- README.md state.json
git diff --check 75f0874ad6a22272bff1ab5e33d796f63030c392...HEAD
git diff --name-status 75f0874ad6a22272bff1ab5e33d796f63030c392...HEAD
git status --porcelain=v1 --untracked-files=all
git rev-parse HEAD
```

## 限制与回退

- 课堂快排为保序的三路列表实现。连续分偏时最坏时间与列表峰值空间均为 O(n²)，栈深 O(n)，大输入可能触及 Python 递归限制。
- 本地补稿不会更新历史 Issue。建议课程正式可访问且获得授权后，在原 Issue #6 补充课程链接，保留编号、评论、打卡和发布记录，避免重复开单。
- Day 08–30 仍待编写。总控需联合发布校验离线试跑 Day 07，并确认 Day 08 缺稿时停止。
- 未合入时保留本分支并沿用固定基线即可。若已单独合并本窗口，审阅后可用 `git revert -m 1 <本窗口合并提交>` 撤销该合并，保持其他窗口和历史发布记录不变。
