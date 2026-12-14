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
