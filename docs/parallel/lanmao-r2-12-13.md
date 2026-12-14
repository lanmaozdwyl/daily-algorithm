# 窗口 C · Day 12–13 本地验证报告

## 修改范围

- lessons/day-12-monotonic-stack.md
  - 单调栈的下一个严格更大值
  - 每日温度
  - 相等值不出栈的手推表、正确性、边界和复杂度
- lessons/day-13-recursion.md
  - 朴素递归与记忆化递归解决爬楼梯
  - 小样本调用次数和递归栈深说明
- tests/test_lessons_12_13.py
  - 从课文读取唯一 Python 与 text 围栏
  - 校验 SHA-256 摘要和可复现输出
  - 参照算法、重复值、边界、极端整数、小范围穷举和固定种子样本
  - 校验负阶数异常、调用次数和记忆化的线性小样本
  - 不修改 README.md 或 state.json

## 验证命令和结果

工作树为 /Users/lanmao/.codex/worktrees/lanmao-r2-12-13/daily-algorithm，运行时为 Python 3.12.16。

1. 命令

   /Users/lanmao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B -m unittest discover -s tests -p 'test_lessons_12_13.py' -v

   结果：退出码 0。12 项测试全部通过，耗时约 0.003 秒。

2. 命令

   /Users/lanmao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B scripts/publish_daily.py --day 12 --dry-run

   结果：退出码 0。预览标题为 Day 12 单调栈：快速寻找下一个更大元素，标签为 daily-algorithm、数据结构。未产生写入。

3. 命令

   /Users/lanmao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B scripts/publish_daily.py --day 13 --dry-run

   结果：退出码 0。预览标题为 Day 13 递归思维：把大问题拆成相同的小问题，标签为 daily-algorithm、核心思想。未产生写入。

4. 命令

   git diff --check

   结果：退出码 0。没有空白错误。

## 未在本窗口执行

全量联合模拟、远端只读核查、合并和发布由总控窗口负责。本窗口未推送、未修改主目录、未修改线上 Issue。
