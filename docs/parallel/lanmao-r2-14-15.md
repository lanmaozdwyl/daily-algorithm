# GitHub 第二轮窗口 D · 第 14–15 课

## 交付范围

- Day 14：二叉树与前中后序遍历
- Day 15：广度优先搜索（BFS）与层序遍历
- 测试：tests/test_lessons_14_15.py

两课都使用一个贴近日常的主例。Day 14 用同一棵相册树手推三种递归顺序。Day 15 用快递柜树手推 deque 层序遍历，并用无权路线图解释按层得到最短步数和入队即去重。课文包含 Python 围栏、预期输出、边界、正确性、复杂度、练习和提示。

## 可复现验证

工作树使用 Python 3.12。以下命令均在仓库根目录执行，Python 3.12 路径为 /Users/lanmao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3。

- /Users/lanmao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B -m unittest discover -s tests -p 'test_lessons_14_15.py' -v
  - 结果：3 项测试全部通过。
- /Users/lanmao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B scripts/publish_daily.py --day 14 --dry-run
  - 结果：退出码 0，预览标题为 [Day 14] 二叉树与前中后序遍历。
- /Users/lanmao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B scripts/publish_daily.py --day 15 --dry-run
  - 结果：退出码 0，预览标题为 [Day 15] 广度优先搜索（BFS）与层序遍历。
- git diff --check 2ef1bb482d7bb63192f0f096bfc6e91febe03d83...HEAD
  - 结果：无空白错误。

专项测试直接读取两篇课文的唯一 Python 围栏并核对 SHA-256 和课文预期输出。Day 14 对最多三节点的二叉树形状和 -1、0、1 值做小范围穷举，并用独立迭代参考实现比对，同时覆盖空树、单节点、重复值和极值。Day 15 覆盖空树、单节点、重复值、缺一侧孩子、退化树和极值，并用按深度收集的参考实现比对。

## 本地提交

- 8d1154ad17351e146cd31f0bc190a651aa5643f3 添加 Day 14 课文。
- 5eb79babae66a2493807bd17ab4afbe1efa72797 添加 Day 15 课文。
- 1e9c1439dd4c94a53c420694097f43226aed3101 添加专项测试。
- 532965f3138339dd14be142bea24e9e8ab5659ff 扩展小规模 BFS 树形穷举测试。

## 隔离与限制

只修改了上述两篇课文、独立测试和本报告。没有修改 README、state.json、curriculum.json、发布脚本或其他窗口文件。没有推送、合并、开 PR、修改 Issue 或发布。
