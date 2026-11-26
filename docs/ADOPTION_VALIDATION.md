# 基准采用验收快照（2026-11-17 历史）

> [!NOTE]
> 本页仅保留 2026-11-17 基准迁移阶段的离线审计快照，不代表当前目录状态。2026-11-22 的规范合并、参考工具与最新离线检查见[基准合并记录](BASELINE_REFRESH_20261122.md)；当年审计发现的 51 项问题已在[编辑修复](EDITORIAL_REPAIR.md)中全部解决。

本页记录 2026-11-17 的规范迁移与离线检查，不替代[验收标准](ACCEPTANCE.md)。基础源码提交为 `10d4dfc7cc30f9a3f251fe1a6cc16a437c73b185`，当时的冻结运行候选为 007，本轮未生成新游戏候选。所有检查均为本地自动化离线执行，不含 G3 手动运行记录。

## 证据身份

- 工具／测试／STYLE 输入集 SHA-256：`4411a52ea44f0e955cefd947a08e38e08d1fbd2903a06345be9e71ecf8c65a73`（逐文件清单位于本地 `code-inputs.json`）。
- 原安装 307 文件清单 SHA-256：`84682e8ee59683112b5454f1caf8f27f06a5772cf54ac8d24cc4ae86eb2d0713`（Windows x86 固定 EXE，地区／商店修订未独立确认，详见[输入身份](PROJECT_CONTRACT.md#输入身份)）。
- 策略审计发现与目标指纹快照：[policy-review.json](../locales/zh-CN/policy-review.json)，当时 SHA-256 `d8ce9ef43289ed9a721d7e89c0a76a0926c6b157c420691be1863c24a824abcd`。
- 007 包清单 SHA-256：`3e3702b9f73c3efd7b1917f3d73c965a7bf836aed807d16d22bc57fc5b96b3e5`（与源码检查候选分开，不以旧包代表新规范通过）。
- 本地环境：Windows / Python 3.14，依赖版本见 [requirements.txt](../requirements.txt)。

## 保留包只读复核

006／007 各复核 5,414 个清单文件：006 的 `game/secondsight.cfg`，以及 007 的 `game/secondsight.cfg` 与 `game/scripts/SecondSight.FusionFix.cfg` 与打包原清单不同，其余清单文件均匹配。当时 007 仍保持无边框 `WindowMode=2` 与 2880×1800 分辨率覆盖；本轮保留现状，未重置配置或重写旧清单。

## 当时分项覆盖

| 内容及分母 | 目标字段覆盖 | 源／目标绑定审校登记 | 007 运行验证登记 |
|---|---:|---:|---:|
| BS 5,957 条 | 5,957 / 5,957（100%） | 0 / 5,957（尚未登记） | 0 / 5,957（未测） |
| PDA 447 段 | 447 / 447（100%） | 0 / 447（尚未登记） | 0 / 447（未测） |
| EXE 提示 2 条 | 2 / 2（100%） | 0 / 2（尚未登记） | 0 / 2（未测） |
| 图像文字 1 张、2 行 | 1 / 1（100%） | 0 / 1（尚未登记） | 0 / 1（未测） |

“尚未登记”指当时缺乏满足新证据绑定口径的逐条台账，不抹去历史人工修订。569 个 BS 槽按理由原样保留，不计入译文；14 条旧文本的消费者未定但含目标文本，留在分母内。上述 100% 仅表示已识别目录的目标字段完整度。

## 实际命令与结果

在仓库根目录执行，`E` 指本地 `build/baseline-adoption-20261117`（详细日志见该目录下的 `VERIFICATION.txt` 与 `commands.json`）：

| 检查 | 命令 | 字面结果 / 退出码 |
|---|---|---|
| 旧工程基线 | `python -X utf8 -m unittest discover -s tests -q`（修改前） | 189 tests / OK，0 |
| 新工程回归 | `python -X utf8 -m unittest discover -s tests -q` | 203 tests / OK，0（含识别已有失败的测试，不代表 G1 通过） |
| 严格逐句审计 | `python -X utf8 tools/audit_locale_policy.py --locale-dir locales/zh-CN --out build/baseline-adoption-20261117/style-audit.json` | `SENTENCE_POLICY FAIL: records=27; violations=45; review=6; mutations=0; game_launched=false`，2 |
| 编辑门禁 | `python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN` | `EDITORIAL FAIL: errors=51; punctuation + glossary; no game execution`，2 |
| 目录分类 | `python -X utf8 tools/audit_coverage.py --locale-dir locales/zh-CN` | `COVERAGE PASS`，0（`source_bound=false`，仅校验 ID 分类与目标存在） |
| 文档链接 | `python -X utf8 tools/check_docs.py` | 本地链接通过，0（外部链接仅计数） |
| 构建拒绝 | `python -X utf8 tools/build_locale.py --game-root <本地原版目录> --locale zh-CN --out build/baseline-adoption-20261117/blocked-candidate` | `ValueError: editorial checks failed`，1（输出目录未创建） |
| 合成反例与副本回滚 | E 内 `probe.py` 的 BASELINE／MODIFIED 与 `ROLLBACK.sh` | 旧检测 False / 1；新检测 True / 0；副本恢复原 hash 与 False 行为，回滚脚本 0 |

反例样本为非剧情 UI「保存完成，请继续。按键返回。」，预期检出第二句末尾句号。明确失败与含糊待审均直接阻止语言包构建，不为了绿色 CI 将待审项转成例外。

## 当时门禁结论

- **G0：`not_run`（全门禁）** — 已建立固定 EXE／成员契约并只读清点 307 文件，全输入 manifest 前置拒绝与负例尚未补全。
- **G1：`fail`** — 存在上述 51 项待解决发现，且逐条源／目标绑定审校与重复 JSON 键拒绝未齐。
- **G2：本轮 `not_run`** — 保留 007 历史资源与切页离线验证，本轮未重建游戏资源。
- **G3：`not_run`** — 007 尚无候选绑定的运行记录，该阶段未启动游戏。
- **G4：`not_run`** — 无公开发行安装器，本地文件校验不替代安装／升级／卸载验收。

四份本地验证产物为 `MODIFIED_FILE.py`、`DIFF_FILE.patch`、`VERIFICATION.txt` 与可执行 `ROLLBACK.sh`；回滚仅作用于检查器副本，工作树保留新实现。文档在正常合并远端 `d0c81c1` 后重新执行了链接、回归与门禁检查，合并经过见[并行远端迁移的合并](BASELINE_ADOPTION.md#并行远端迁移的合并)。
