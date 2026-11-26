# 《Second Sight》简体中文汉化

面向 Windows PC 固定 GOG 版本的《Second Sight》可复用本地化工程，包含结构化译文、资源提取与校验工具，以及独立的本地化 ASI 模块。原版游戏与第三方模组需由玩家自行准备。

> [!NOTE]
> **当前仍为本地实验候选，尚未发布正式版。** 最新候选 [013](docs/DISPLAY_013.md) 隔离了训练场错贴候选材质、提高了主菜单中间画布分辨率，并修正了 3D 地图视口；同时保留了 [012](docs/DISPLAY_012.md) 的 64 px 字格、高清 PDA／地图文字、字幕及 HUD 适配，[F1 作弊菜单](docs/MENU_TWEAKS_011.md) 默认加载。013 的实机画面仍待手动验收，完整游戏测试包仅在本地使用。

## 翻译进度与验证边界

| 类别 | 首轮译文 | 逐条审校记录 | 013 实机逐条验收 |
|---|---:|---:|---:|
| BS 主文本 | 5,957 / 5,957 | 尚未登记 | 待测 |
| PDA 显示段 | 447 / 447 | 尚未登记 | 待测 |
| EXE 条件提示 | 2 / 2 | 尚未登记 | 待测 |
| 图像文字 | 1 / 1 张（2 行） | 尚未登记 | 待测 |

“首轮译文”仅表示已识别目录的目标字段齐全，不代表译文校对完成、画面无英文残留或已通过实机验证。BS 中另有 569 个槽位按理由原样保留；14 条活跃调用路径尚未确认的旧文本仍留在 5,957 分母内。历史记录保留了人工修订以及 004／006 的手动测试反馈，但目前尚未建立绑定源文、译文与候选版本的逐条验收台账。详情见[项目适配与资源清单](docs/PROJECT_CONTRACT.md)与[基准采用验收快照](docs/ADOPTION_VALIDATION.md)。

当前中文字库采用 **思源黑体（Source Han Sans SC Regular 2.005）**，静态目录共使用 1,958 个字形。动态输入、长文本排版、字幕时间轴和设备重置仍待进一步实机验证。

## 兼容环境与本地候选包

当前已建立离线校验基线的组合如下（其他商店版本、地区版本和模组版本均未验证，具体文件校验值见[项目适配与资源清单](docs/PROJECT_CONTRACT.md)）：

- 固定 GOG PC 版 `secondsight.EXE`
- 本地提供的 FusionFix `13.11.2026.1802-7bce79f`（无边框模式 `WindowMode=2`）
- Ultimate ASI Loader（作为 `dsound.dll` 加载）
- ReMade 高清材质包（013 启用 5,106 张活跃材质，隔离 4 张错贴候选）

本地当前保留 **012、013** 两版测试包。自 012 本地更新起，测试包默认加载 F1 作弊菜单（三项开关仍需按需手动勾选），并完整保留 FusionFix、4K 无边框配置、5,106 张活跃 ReMade 高清材质与思源黑体字库。受管测试包在校验通过后仅保留最新两版，清理旧包前会先备份并校验存档、配置和日志。007 的跨字库页错字修复见[007 记录](docs/GLYPH_FIX_007.md)（仅针对该批次问题，不外推为其他画面通过）。游戏实机测试均由测试者手动运行，自动化工具只做离线校验，不启动、操作或附加游戏进程。

## 离线检查与源码验证

以下命令均在仓库根目录运行，环境为 Python 3.14 及 [requirements.txt](requirements.txt) 中固定的依赖，全程无需启动游戏。基准更新时的实测输出见[基准合并记录](docs/BASELINE_REFRESH_20261122.md)；[2026-11-17 验收快照](docs/ADOPTION_VALIDATION.md) 仅保留当时的历史失败记录，不代表当前目录状态。

```powershell
python -X utf8 -m unittest discover -s tests -q
python -X utf8 tools/check_docs.py
python -X utf8 tools/check_doc_voice.py
python -X utf8 tools/audit_coverage.py --locale-dir locales/zh-CN
python -X utf8 tools/audit_locale_policy.py --locale-dir locales/zh-CN
python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN
```

- 参考目录校验 `python -X utf8 tools/validate_catalog.py examples/catalog.json --release` 仅用于验证 8 条合成示例，不替代本作真实目录检查，也不代表游戏内验收通过。
- CI 将工程回归与严格目录门禁拆分为独立任务；目录问题通过修正译文与精确语境记录解决，检查与通知保持启用。
- 文档口吻检查与本地链接检查均在工程 CI 中运行，只拦截明确的任务汇报措辞，保留规范反例与真实来源说明；详见[文档口吻回归检查](docs/DOCUMENT_VOICE_CHECK.md)。
- 语言包与 x86 ASI 的完整构建前提、历史命令及恢复方式见 [BUILDING.md](BUILDING.md) 与[完整三合一测试包说明](docs/INTEGRATED_TESTING.md)。

## 参与翻译与维护

- **参与翻译**：请先阅读[翻译约定](TRANSLATING.md)、[中文风格指南](locales/zh-CN/STYLE.md)和[名词表](locales/zh-CN/glossary.json)，修改时保持稳定 ID、源文指纹、上下文与控制码不变。
- **工程维护**：请从 [AGENTS.md](AGENTS.md) 按任务查阅对应文档；基准合并与规范冲突处理见[基准合并记录](docs/BASELINE_REFRESH_20261122.md)与[历史采用记录](docs/BASELINE_ADOPTION.md)。规范中的示例模板不代表游戏已实现功能。
- **问题反馈**：请附上测试包编号、场景、分辨率、复现步骤与截图。未测组合按未验证处理。

## 相关文档与许可

[技术说明](TECHNICAL.md) · [文件格式](docs/FILE_FORMATS.md) · [已知问题](docs/KNOWN_ISSUES.md) · [踩坑记录](docs/PITFALLS.md) · [验收标准](docs/ACCEPTANCE.md)

本项目自有代码及工程文档采用 [MIT](LICENSE) 许可，原创译文采用 [CC BY-SA 4.0](LICENSE-translations.md) 许可。字体与第三方组件继续适用各自原许可与署名要求，详见[许可与分发边界](LICENSING.md)。本仓库不分发完整原版游戏、原始资产、FusionFix／ReMade 整套文件或进程转储；工具兼容不等于取得第三方再分发授权。
