# Second-Sight-CN 维护入口

本仓库按可复用、多语言本地化工程维护。开始工作前，请先阅读 [README](README.md)、[基准合并记录](docs/BASELINE_REFRESH_20261122.md) 和 [规范迁移记录](docs/MIGRATION.md)，确认当前版本、事实来源与改动边界；随后查阅 [项目适配](docs/PROJECT_CONTRACT.md) 与 [历史采用记录](docs/BASELINE_ADOPTION.md)。

## 按任务查阅

| 任务 | 必读文档 |
|---|---|
| 工程结构 / 新语言 / 输入身份 | [主规范](docs/LOCALIZATION_STANDARD.md) |
| 翻译 / 回填 / 校对 | [翻译约定](TRANSLATING.md)、[翻译工作流](docs/TRANSLATION_STANDARD.md)、[数据合同](docs/DATA_CONTRACT.md)、[中文风格](locales/zh-CN/STYLE.md) |
| 字体 / 图片 / 字幕 | [资源规范](docs/ASSET_LOCALIZATION.md) 及对应研究记录 |
| 格式 / 补丁 / 运行时 | [技术说明](TECHNICAL.md)、[文件格式](docs/FILE_FORMATS.md)、[研究规范](docs/RESEARCH_STANDARD.md)、[踩坑记录](docs/PITFALLS.md) |
| 构建 / 安装 / 恢复 | [构建说明](BUILDING.md)、[构建规范](docs/BUILD_STANDARD.md)、[安装规范](docs/INSTALLATION_STANDARD.md) |
| 验收 / 发布 / 问题修复 | [验收标准](docs/ACCEPTANCE.md)、[问题生命周期](docs/ISSUE_STANDARD.md)、[已知问题](docs/KNOWN_ISSUES.md)、[许可说明](LICENSING.md) |
| README / 项目文档 | [作者口吻规则](docs/README_STANDARD.md#author-voice-across-project-documents)、[README 规范与提示词](docs/README_STANDARD.md) 及相关事实来源 |

## 工作流程

1. 核对当前检出状态、未提交改动、实际输入与既有工具；按本次任务选择相关模块，不重复返工历史成果。
2. 保持原件与可运行基线不动；先建立可复现的小范围验证，再修改独立工作副本。
3. 通用工具、游戏适配与 locale 数据保持分离；保留稳定 ID、源文绑定、未知字段与既有术语。
4. 运行相关离线检查并记录命令、输入、字面输出、退出码、候选身份与隔离恢复结果；离线通过不等同于游戏内验收。
5. 同步维护单一规则来源与项目事实；清楚报告实际验证层级、改动范围、遗留项及恢复方式。

项目专属约束与已批准例外优先于通用默认规则；存在冲突时显式记录，不以旧阶段规则静默覆盖现行中文风格。规范迁移本身不改变已发布内容、许可或历史验收结论。启动游戏、安装、打包或发布仅按当前任务与项目约定执行。提交前务必检查实际文件清单，保留未提交的本地改动；完整原版游戏、存档、私有构建输入及缓存留在本地，不纳入版本控制。

## 当前项目约束

- 自动化不启动、操作或附加游戏进程，游戏内验收均由人工手动完成；全量文字与离线检查收口前不安排测试新候选。
- 原版游戏、FusionFix 与 ReMade 输入保持只读，只改工作副本；第三方输入、完整游戏及转储不上传 GitHub。
- 仅在校验通过后将新包纳入保留策略，本地最多保留最近两版；清理旧包前先备份存档与用户配置，并核对绝对清理路径。规范迁移不触发重建或删除现有包。
- 逐句标点审计的未解决发现直接阻止构建，不是发布白名单；工程测试通过不抵消目录验收失败。
- 使用清晰的 Git 提交记录改动并推送至配置远端；遇到并行提交时正常合并保留，不使用强推覆盖远端历史。
