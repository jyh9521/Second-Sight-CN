# 汉化基准 2.1 文档迁移记录（2026-11-17 历史）

> [!NOTE]
> 本页原始记录来自远端提交 `d0c81c1`（2026-11-17 纯文档迁移阶段）。随后的工具适配、逐句审计与当前门禁结果见[历史采用记录](BASELINE_ADOPTION.md)、[验收快照](ADOPTION_VALIDATION.md)与[2026-11-22 基准合并记录](BASELINE_REFRESH_20261122.md)。下文“本轮／未更改”均限定于该历史文档迁移阶段；单一事实来源路由表继续生效。

日期：2026-11-17 · 仓库：`Second-Sight-CN` · 分支：`main` · 迁移前提交：`10d4dfc7cc30f9a3f251fe1a6cc16a437c73b185`

## 适用范围

本项目原有 `BUILDING.md`、`TRANSLATING.md`、`TECHNICAL.md`、`LICENSING.md`、`FILE_FORMATS.md`、`PITFALLS.md`、`KNOWN_ISSUES.md` 七份工程与项目文档，而旧 `.gitignore` 排除了 `AGENTS.md` 与 `docs/LOCALIZATION_STANDARD.md`。该轮迁移将共享规范与任务入口纳入 Git 版本控制，其余原版游戏、生成物与私有数据的忽略边界保持不变。

该轮仅做维护文档迁移，不发布新汉化版本或游戏补丁；既有译文、数据结构、程序、测试、构建配置、许可及历史测试反馈均原样保留。

## 单一事实来源

| 主题 | 现行入口 |
|---|---|
| 通用工程、输入身份、多语言分层 | [LOCALIZATION_STANDARD.md](LOCALIZATION_STANDARD.md) |
| 验收、覆盖率与完成声明 | [ACCEPTANCE.md](ACCEPTANCE.md) |
| 数据语义与翻译工作流 | [DATA_CONTRACT.md](DATA_CONTRACT.md)、[TRANSLATION_STANDARD.md](TRANSLATION_STANDARD.md) |
| 项目术语、真实数据入口与编辑方式 | [TRANSLATING.md](../TRANSLATING.md) |
| 中文句末标点规则 | [STYLE.md](../locales/zh-CN/STYLE.md) |
| 构建规范 / 实际构建命令 | [BUILD_STANDARD.md](BUILD_STANDARD.md) / [BUILDING.md](../BUILDING.md) |
| 安装、升级与恢复要求 | [INSTALLATION_STANDARD.md](INSTALLATION_STANDARD.md) |
| 字体、图像与媒体 | [ASSET_LOCALIZATION.md](ASSET_LOCALIZATION.md) |
| 研究规范 / 已有技术事实 | [RESEARCH_STANDARD.md](RESEARCH_STANDARD.md) / [TECHNICAL.md](../TECHNICAL.md)、[FILE_FORMATS.md](FILE_FORMATS.md)、[PITFALLS.md](PITFALLS.md) |
| 问题状态规范 / 当前问题 | [ISSUE_STANDARD.md](ISSUE_STANDARD.md) / [KNOWN_ISSUES.md](KNOWN_ISSUES.md) |
| README 写作、口吻与链接验收 | [README_STANDARD.md](README_STANDARD.md) |
| 组件清单规范 / 真实许可与署名 | [LICENSING_STANDARD.md](LICENSING_STANDARD.md) / [LICENSING.md](../LICENSING.md) |

迁移原则：不拿空白模板覆盖技术历史，不用占位符替换真实参数，不强制迁移现有数据格式或 locale 名称；偏离通用要求时显式记录理由与证据，中文句末规则唯一以 [STYLE.md](../locales/zh-CN/STYLE.md) 为准。

## 句号规则与旧检查器（历史说明）

- 后续文本编辑按 [STYLE.md](../locales/zh-CN/STYLE.md) 的逻辑句与内容角色判断，旧版“无其他标点”“多句整段豁免”“按排版行切句”表述废止。
- 该文档迁移阶段尚未修改 `tools/translation_checks.py` 与 `tests/test_translation_checks.py`（后续已在本地采用与编辑修复中完成工具适配和 51 项修复）。
- README 及工程说明正文不套用游戏文本句号规则；引用的游戏译文仍遵循 STYLE，反例须明确标注。

## 该阶段验证边界

该文档迁移提交仅校验规范可追溯性、本地链接有效、旧规则冲突已标注、非文档与许可文件未变，以及隔离副本可恢复；未运行游戏测试、安装器或资源重建。

## 来源指纹

以下是当时读取的汉化基准 2.1 源文档 SHA-256（仅按职责迁入共享规则，未复制占位模板，未替换正式许可）：

| 基准源文件 | SHA-256 |
|---|---|
| `AGENTS.md` | `df23644a0e05a03cf75637fd18bf10c0f40cabf04e20b2ca0e6fcaa99e0378ac` |
| `BUILDING.md` | `1275df2ec0f6ffeb6cea61daa80fe029936e506215817a2c4b5c49d54761d394` |
| `TRANSLATING.md` | `238a1499b008465a38508ef204a05c451741c3b3288e981e04a79b81eea254fa` |
| `TECHNICAL.md` | `115ff100e97c0a9280cd0beb369050c1c82624e11c2ef63e7d6fdd7a30c8b1b6` |
| `LICENSING.md` | `3baa7ac2a9d51fb0c0db7b6b09c63eeb1c860adfd9cc853948a2c8411e272aef` |
| `locales/zh-CN/STYLE.md` | `aaaf61479b726b38e2fbb8f03b1f44b236e34c1804f101bf75951b2c1eb12ca6` |
| `docs/LOCALIZATION_STANDARD.md` | `e9364c20605fc72191265e9d23e2bc13762a2847277ebc65b86dba30b5cf44e7` |
| `docs/ACCEPTANCE.md` | `68d1e7da63be7074b434ad4b4d7dd8f5c5aa9ea43f0c55be4e5beaca9da0b524b` |
| `docs/DATA_CONTRACT.md` | `f24ed1579c346330e0a6e16bfc41273bfd15801e94322de0df2b1a515d48c339` |
| `docs/INSTALLATION_STANDARD.md` | `90299ea6f0d89ce792b6c224ef8c2a1ffcab699c0d3da293f05a0a6cf20b02e5` |
| `docs/ASSET_LOCALIZATION.md` | `bb37be474398f8ac6f41370d745ced4167902d7700c867bcfc1dcd864b080138` |
| `docs/README_STANDARD.md` | `13f08811aa5148dc8c419af9c8932eeadbf005d1b71e108b9a32a7793f8aa63d` |
| `docs/FILE_FORMATS.md` | `44ee525a41821f6a523a983c90bf44026336265ac4983b7d5c822ace08ec705c` |
| `docs/PITFALLS.md` | `3b995fa73cc2d1705b4b535c6c2fbf8c8db06a6a8a58ea4164cb54edd06773ae` |
| `docs/KNOWN_ISSUES.md` | `abc45e1b86946e3680c48757f958e16d7c835463e9d4ab6a764de88a31a6435b` |
| `docs/MIGRATION.md` | `1009093f2399edb417896a3b0b2c361289bad7f1e99f7567497c52f2040bfadd` |
