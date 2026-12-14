# 每日算法发布系统 · lanmao-r1-publisher

## 基线与复现

固定起点 `75f0874ad6a22272bff1ab5e33d796f63030c392`。原脚本对缺稿的 Day 07 预览返回 0 并生成通用模板，对不存在的 Day 99 返回 0 并误报全部完成。原流程取最大编号加一，直接建 Issue，写状态后更新 README。跳日、并发和提交中断均可能使记录偏离实际发布情况。基线只做离线预览。

## 分阶段计划

1. 按课程表与发布明细补缺，检查本地数据和当次 Markdown，离线预览可检查历史课。区分发布与学习，保护进度区块。
2. 分页查询 Issue，匹配新标记与历史格式，复用唯一结果。模拟同日、跨日、关闭、回执丢失与状态未提交。
3. 串行化两个工作流入口，检查工作流语法、触发条件、提交和推送失败路径，复验交付范围。

## 验收命令

在仓库根目录运行，测试只使用临时课稿与模拟 GitHub。

```sh
python3 -B -m unittest discover -s tests -p 'test_publish*.py' -v
for day in 1 2 3 4 5; do python3 -B scripts/publish_daily.py --day "$day" --dry-run || exit 1; done
python3 -B scripts/publish_daily.py --day 7 --dry-run
git diff --exit-code -- README.md state.json curriculum.json lessons
```

Day 07 在本分支保留基线缺稿，预期拒绝，完整版本单独使用临时样本验证。尚未执行改造后验收。远端工作流与真实 Issue 操作不在验证范围。

## 阶段一 · 本地检查

基于课程编号和发布明细取最早缺项，最大编号仅作一致性检查。手动重复发布直接跳过，指定日期的预览仍须有合格正文。仅检查所选课的路径、Day 标题、非占位讲解、Python 代码块与练习。静态检查不会执行代码。README 进度区外原文保留，表内只统计已发布课数。

Python 3.12 的 11 项临时样本测试通过，退出 0，无失败或跳过。基线 Day 01–05 离线预览均返回 0，Day 06–08 缺稿、Day 99 无效各返回 1，均符合预期。README.md 和 state.json 哈希不变。Issue 校对及工作流待下一阶段验证。
