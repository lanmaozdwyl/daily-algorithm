# 每日一算法（daily-algorithm）多模型协作与交接

## 多模型协作入口与规则

- **开工先读并核对**：开始任何工作前先阅读本文件与 [README.md](README.md)，核对 `git status -sb`、`git branch -vv`、`git worktree list` 及 GitHub 远端 `main` 最新进度（注意：`.github/workflows/daily-algorithm.yml` 每日北京时间 08:00 / UTC 00:00 自动提交 `state.json` 与 `README.md`，切勿以本地旧进度覆盖远端记录）；存在冲突、未确认状态或本地落后时先停下报告。
- **完成后更新交接**：任务结束前按下方 6 个固定字段如实更新本文件交接记录，只记录实际执行的命令与真实输出，不编造验证结果或线上发布状态。
- **整合者检查 diff 和冲突**：整合者合入多分支/多模型产出前，必须检查 `git diff`、文件范围重叠与 `README.md` / `state.json` 潜在冲突，复核远端最新 Issue/状态后再在独立分支或获准后合入；严禁删除或覆盖历史 Issue 与已发布记录。
- **状态保护提醒**：修改课稿或发布器后，如仅需重建进度表请运行 `python3 -B scripts/publish_daily.py --sync-readme`，不要手改或回退 `state.json`。

## 当前交接快照（2026-12-29）

- **负责人**：外围项目协作线程（已承接产品总控任务 3：`daily-algorithm` 抢修与全套 30 天课稿同步）
- **分支 / worktree**：主工作区 `/Users/lanmao/Documents/Codex/lanmapspace/daily-algorithm` 位于 `main`（已先同步 `origin/main` `287a19c` Day 22，再合入 `codex/lanmao-r4-integration` `e8fd9e4` 并严格保留远端 `state.json`）；另存在雾灯线程关联的 T3 worktree（勿触碰）
- **文件范围**：合入 `codex/lanmao-r4-integration`（Day 06–23 课稿、新版发布器及测试，不含 `state.json` 覆盖）；修复 `lessons/day-03`、`day-04`、`day-05`、`day-10`、`day-11`、`day-13` 及对应测试摘要，顺带修复 `tests/test_lesson_17.py` 对 Python 3.9 `itertools.pairwise` 的兼容；新增 `lessons/day-24-*.md` 至 `day-30-*.md` 与 `tests/test_lesson_24.py`–`30.py`、`tests/test_all_lessons_smoke.py`；加固 `scripts/publish_daily.py` 及 `tests/test_publish_daily.py`；同步 `README.md` 与 `AGENTS.md`
- **状态与依赖**：全部 30 课完整课稿（Day 01–30）均已就绪；`state.json` 严格保持远端最新进度 **22 / 30**（Issue #1–#22）；发布器已修复第三方 Issue 注入阻断、`--sync-readme` 仅重渲染进度表、软链根目录 `lesson_path` 兼容与全量发布后安全幂等退出；运行与测试兼容 Python 3.9+ / 3.12（零第三方依赖）
- **实际验证**：在本机 `/usr/bin/python3`（Python 3.9.6）实测：`--sync-readme` 同步 `22 / 30` 且未改 `state.json`；`/usr/bin/python3 -B -m unittest discover -s tests -v` **133 / 133 OK（0 失败、0 错误、0 跳过）**；30/30 课稿全部 Python 代码块独立运行通过（Day 06–30 预期输出逐字一致）；`--dry-run` 正常预览下一待发课 `[Day 23] 动态规划经典：0-1 背包问题` 且 `git diff origin/main -- state.json` 为空
- **下一步**：推送 `main` 后，GitHub Actions 下一次定时运行（Day 23–30）将直接发布完整课稿；待产品总控验收后继续推进下一棒 `lanmaospace` 与 `lanmao-shop`。第 6–22 期历史 Issue 仍为提纲，如需补链可在获准后手动评论，勿删除原帖。

## 后续交接模板

复制以下条目并在文首或本节下方按日期追加：

```markdown
### YYYY-MM-DD <任务简述>

- **负责人**：
- **分支 / worktree**：
- **文件范围**：
- **状态与依赖**：
- **实际验证**：
- **下一步**：
```

### 2027-01-02 D4-R-01 第 27 课 Dijkstra 本地候选

- **负责人**：每日算法实施与维护，交由项目总控独立验收。
- **分支 / worktree**：主工作区 `/Users/lanmao/Documents/Codex/lanmapspace/daily-algorithm`。执行 `git fetch origin main` 和 `git merge --ff-only origin/main`，将本地 `main` 从 `19e662b` 快进至 `a8f668d`，从该基线切出 `codex/d4-r-01-day27-fix`。
- **文件范围**：`lessons/day-27-dijkstra.md` 修正大整数路径判断，解释平行边的复杂度，澄清导言、负权反例及两道练习。`tests/test_lesson_27.py` 更新代码摘要和参考判断，新增单条大边、大边串联及不可达终点回归。另在本文件追加交接。
- **状态与依赖**：`state.json` 和 `README.md` 保持基线的 26/30，其他课稿、发布器和工作流未改。候选仅在本地，未推送或发布。
- **实际验证**：Python 3.9.6，经 `mac-heavy` 错峰执行。`/usr/bin/python3 -B -m unittest discover -s tests -v` 通过 136/136，零失败、错误或跳过。剥离 GitHub 凭据及仓库变量后仅运行一次 `/usr/bin/python3 -B scripts/publish_daily.py --day 27 --dry-run`，退出码 0。证据目录中的 `verify-day27.py` 复验通过 32/32，覆盖 848 张图、9,243 对起终点及预览全文。
- **下一步**：总控复核候选与远端最新进度，再决定是否快进合入。证据位于 `项目总控/核对记录/2027-01-01/D4-R-01/`。
