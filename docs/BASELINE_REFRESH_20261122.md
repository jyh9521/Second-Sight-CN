# 2026-11-22 汉化基准合并

这次采用新放入的 Revision 2.1 文件，重点是让所有项目文档按[作者口吻](README_STANDARD.md#author-voice-across-project-documents)书写，并把参考校验和现有游戏适配接好。原始文件身份见[来源清单](../assets/localization-baseline-20261122.json)。历史游戏事实从 `7f08341` 恢复后按当前源码核对；新模板不是空工程状态的证明。

## 合并方式

- README、AGENTS、构建、翻译、技术、格式、问题、踩坑、许可和中文 STYLE 保留本作事实；通用条款仍由各自标准文档维护。
- 新作者口吻规则原文保留。项目决策直接说明理由；实际测试者、截图反馈和未验收状态保持原来归属，不写成作者亲测。
- 8 条虚构 catalog 与参考 validator 保留，并在工程 CI 中单独运行；本作 `schema: 1`、CP1252 源字节指纹及 BS/PDA ID 不迁移。现有严格目录 job 不变。
- 恢复 `locale_policies.analyze_locale_text`，与参考校验使用的 `check_locale` 并存。中文逐句规则仍留在语言层。
- 文档扫描在进入根目录的 build/dist/第三方目录前剪枝，围栏检查复用同一范围；恢复 FusionFix、ReMade、NexusMods 及转储的忽略规则，合成 `.bin`/`.zip` 仍可跟踪。
- 当前包状态核对为 012/013；013 仍待游戏验收。旧 007/010 状态、32 像素图集和 51 项初次审计发现不再混作当前状态。

## 验证记录

修改前：`python -X utf8 -m unittest discover -s tests -q` 运行 278 项，`FAILED (failures=1, errors=8)`，退出 1。8 个导入错误均来自被覆盖的逐句策略接口；文档检查发现两个 BUILDING 历史锚点丢失。新增采用回归先复现失败，再修复。

隔离工作副本的实际结果如下；最终源码复核与回滚的字面输出保存在本地 `build/baseline-refresh-20261122/VERIFICATION.txt`、`commands.json`。这些命令从仓库根目录执行，shell 为 PowerShell，Python 为 3.14；完整版本写入本地证据。

| 检查 | 命令 | 字面结果 / 退出码 |
|---|---|---|
| 工程回归 | `python -X utf8 -m unittest discover -s tests -q` | `Ran 362 tests`；`OK` / 0 |
| 本地文档 | `python -X utf8 tools/check_docs.py` | `DOCS: 56 files; 0 local-link errors; 85 external destinations not checked` / 0 |
| 参考 schema | `python -X utf8 tools/validate_catalog.py examples/catalog.json --release` | `PASS: 8 entries; locale=zh-CN; mode=release-data` / 0 |
| 游戏目录覆盖 | `python -X utf8 tools/audit_coverage.py --locale-dir locales/zh-CN` | `COVERAGE PASS`；5,957 BS、569 保留、447 PDA；`source_bound=false` / 0 |
| 逐句标点 | `python -X utf8 tools/audit_locale_policy.py --locale-dir locales/zh-CN` | `SENTENCE_POLICY PASS: records=0; violations=0; review=0; mutations=0; game_launched=false` / 0 |
| 严格编辑门禁 | `python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN` | `EDITORIAL PASS: errors=0; punctuation + glossary; no game execution` / 0 |

这里的 `source_bound=false` 表示覆盖审计未重新绑定原游戏输入；外部网址只计数，没有在线核验。本地通过不等于此次新增 CI 步骤已经在 GitHub 运行。

## 验收边界

本轮不改 locale JSON、运行时源码、原游戏、第三方输入或现有候选包。未重新执行语言包构建、MSVC 编译、原生宿主和游戏场景；测试不启动游戏。完整输入拒绝、实际 catalog 的重复 JSON 键拒绝、逐条审校台账、G3 游戏及 G4 安装发行仍保持原来的待补状态。参考 validator 的重复键测试不关闭游戏适配器的这个缺口。

## 后续维护

新增文档继续按作者口吻与职责路由编写；更新模板时先对照项目专属接口、忽略目录、历史锚点和输入合同，运行 `tests/test_baseline_refresh.py` 对应回归。基准示例只证明参考数据契约，不代表游戏完成汉化。
