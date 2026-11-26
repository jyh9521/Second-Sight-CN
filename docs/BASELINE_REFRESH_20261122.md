# 2026-11-22 汉化基准合并记录

本次更新同步了新版 Revision 2.1 基准文件，核心目标是统一项目文档的[作者口吻](README_STANDARD.md#author-voice-across-project-documents)，并将参考校验器与现有游戏适配正确衔接。原始基准文件身份见[来源清单](../assets/localization-baseline-20261122.json)。历史游戏事实从提交 `7f08341` 恢复并按当前源码逐项核对，不让空白模板覆盖实际进度。

## 合并要点

- `README.md`、`AGENTS.md`、构建、翻译、技术、格式、问题、踩坑、许可与中文 `STYLE.md` 均保留本作实际事实，通用条款继续由各自标准文档维护。
- 保留作者口吻规范原文：直接说明项目决策与理由，保留真实测试者、截图反馈与未验收状态，不把他人测试改写成作者亲测。
- 保留 8 条合成示例 catalog 与参考 validator 并在工程 CI 中单独校验；本作既有的 `schema: 1`、CP1252 源字节指纹与 BS/PDA 稳定 ID 保持不变，严格目录 CI 任务保持启用。
- 恢复 `locale_policies.analyze_locale_text` 接口，与参考校验器使用的 `check_locale` 共存；中文逐句规则继续留在语言策略层。
- 文档扫描器在进入根目录 `build`/`dist`/第三方输入目录前提前剪枝，代码围栏检查复用同一扫描范围；`.gitignore` 恢复 FusionFix、ReMade、NexusMods 与转储忽略规则，同时继续跟踪合成 `.bin`/`.zip` 夹具。
- 文档中的当前候选统一更新为 **012／013**（013 待实机验收），不再把旧 007／010 状态、32 px 图集或首次审计的 51 项问题混作当前现状。

## 离线验证记录

合并修复前，`python -X utf8 -m unittest discover -s tests -q` 运行 278 项失败（`FAILED (failures=1, errors=8)`，退出 1），8 处导入错误源于被覆盖的逐句策略接口，文档检查另发现 `BUILDING.md` 丢失两处历史锚点。新增回归测试先复现失败，再逐项修复。

修复后在仓库根目录（Windows PowerShell，Python 3.14）执行以下检查，完整日志保存在本地 `build/baseline-refresh-20261122/VERIFICATION.txt` 与 `commands.json`：

| 检查项 | 命令 | 字面输出 / 退出码 |
|---|---|---|
| 工程回归 | `python -X utf8 -m unittest discover -s tests -q` | `Ran 362 tests`；`OK` / 0 |
| 本地文档链接 | `python -X utf8 tools/check_docs.py` | `DOCS: 56 files; 0 local-link errors; 85 external destinations not checked` / 0 |
| 参考 schema | `python -X utf8 tools/validate_catalog.py examples/catalog.json --release` | `PASS: 8 entries; locale=zh-CN; mode=release-data` / 0 |
| 目录覆盖审计 | `python -X utf8 tools/audit_coverage.py --locale-dir locales/zh-CN` | `COVERAGE PASS`；5,957 BS、569 保留、447 PDA；`source_bound=false` / 0 |
| 逐句标点审计 | `python -X utf8 tools/audit_locale_policy.py --locale-dir locales/zh-CN` | `SENTENCE_POLICY PASS: records=0; violations=0; review=0; mutations=0; game_launched=false` / 0 |
| 严格编辑门禁 | `python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN` | `EDITORIAL PASS: errors=0; punctuation + glossary; no game execution` / 0 |

注：`source_bound=false` 表示覆盖审计未重新读取本地原版游戏文件；外部 URL 仅统计数量，未联网访问。

## 验证边界与后续维护

本轮未改动 locale JSON、运行时源码、原版游戏、第三方输入或现有候选包，也未重跑语言包构建、MSVC 编译、原生宿主或游戏实机测试。全输入前置拒绝、真实 catalog 的重复 JSON 键拒绝、逐条审校台账、G3 游戏验收与 G4 安装发行仍保持原有待补状态。

后续新增或更新文档请继续遵循作者口吻与职责路由；更新上游模板时，先核对项目专属接口、忽略目录、历史锚点与输入合同，并运行 `tests/test_baseline_refresh.py` 回归测试。
