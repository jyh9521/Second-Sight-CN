# 《Second Sight》简体中文汉化

Windows PC 固定 GOG 版本的可复用汉化工程：结构化译文、资源提取与验证工具，以及独立本地化 ASI。原版游戏和第三方模组由使用者自行提供。

**当前是本地实验候选，不是正式发行。** [013](docs/DISPLAY_013.md) 隔离训练场错贴候选、提高主菜单中间画布分辨率，并调整 3D 地图视口。保留 [012](docs/DISPLAY_012.md) 的 64 像素字格、清晰 PDA/地图文字、字幕及 HUD；[F1 作弊菜单](docs/MENU_TWEAKS_011.md) 默认加载。013 画面仍待手动验收。完整原版游戏测试包仅在本地使用。

## 覆盖与边界

| 类别 | 有目标文本 | 可追溯逐条审校 | 013 逐条运行通过 |
|---|---:|---:|---:|
| BS 主文本 | 5,957 / 5,957 | 0 条已登记；其余未知 | 0 条已登记；其余未测 |
| PDA 显示段 | 447 / 447 | 0 条已登记；其余未知 | 0 条已登记；其余未测 |
| EXE 条件提示 | 2 / 2 | 0 条已登记；其余未知 | 0 条已登记；其余未测 |
| 图像文字 | 1 / 1 张（2 行） | 0 张已登记；其余未知 | 0 张已登记；其余未测 |

“有目标文本”只表示首轮目标字段齐全，不代表译文正确、审校完成或所有屏幕英文归零。BS 另有 569 槽按理由保留；14 条活跃消费者未明的旧文本仍在 5,957 分母内。历史记录保留了人工修改和 004/006 的手动测试反馈；当前尚无绑定源文、译文及候选版本的逐条验收台账。详见[资源清单与状态口径](docs/PROJECT_CONTRACT.md)、[验收快照](docs/ADOPTION_VALIDATION.md)。

当前字库为思源黑体 Source Han Sans SC Regular 2.005，已识别静态目录使用 1,958 个字形。动态输入、长文本排版、字幕时间轴和设备重置仍有待验证项。

## 兼容与本地候选

已建立离线契约的组合为固定 GOG EXE、本地提供的 FusionFix `13.11.2026.1802-7bce79f`、Ultimate ASI Loader 与 ReMade 高清材质；无边框输出配置为 `WindowMode=2`。其他商店版本、地区版本和模组版本未验证。精确输入身份见[项目适配](docs/PROJECT_CONTRACT.md)。

本地保留 **012、013**。从 012 的本地更新起，完整测试包默认加载 F1 作弊菜单，三个功能仍按需勾选。新候选保留 FusionFix、其 4K 无边框设置、5,106 张活跃 ReMade 高清材质和思源黑体。完整包校验通过后只保留最新两版；旧包存档、配置和日志先另存并校验。007 的字库切页修复见[007记录](docs/GLYPH_FIX_007.md)，不据此外推其他画面通过。游戏测试由测试者手动运行；自动化只做离线检查，不启动、操作或附加游戏进程。

## 从源码检查

以下命令从仓库根目录执行。离线测试使用 Python 3.14 及 [requirements.txt](requirements.txt) 中的依赖；这些检查不需要启动游戏。基准采用时的命令结果见[基准更新记录](docs/BASELINE_REFRESH_20261122.md)；[2026-11-17 验收快照](docs/ADOPTION_VALIDATION.md)保留当时的失败状态，不代表当前目录结果。

```powershell
python -X utf8 -m unittest discover -s tests -q
python -X utf8 tools/check_docs.py
python -X utf8 tools/check_doc_voice.py
python -X utf8 tools/audit_coverage.py --locale-dir locales/zh-CN
python -X utf8 tools/audit_locale_policy.py --locale-dir locales/zh-CN
python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN
```

逐句审计和严格目录检查的已记录结果见基准更新记录。新增的 `python -X utf8 tools/validate_catalog.py examples/catalog.json --release` 只验证 8 条虚构示例，不接管本作目录，也不表示游戏验收通过。工程与严格目录 CI 分开运行；目录问题通过修正译文和精确语境处理，检查与通知保持启用。语言包及 x86 ASI 的真实构建前提、历史命令和恢复办法见[BUILDING](BUILDING.md)与[本地候选使用说明](docs/INTEGRATED_TESTING.md)。

文档口吻检查与链接检查均在工程 CI 中运行。它只拦截明确的任务汇报措辞，保留规范反例和真实来源说明；规则、精确例外和人工复核边界见[文档口吻检查](docs/DOCUMENT_VOICE_CHECK.md)。

## 参与翻译与工程维护

- 翻译前读[工作流程](TRANSLATING.md)、[中文 STYLE](locales/zh-CN/STYLE.md)和[名词表](locales/zh-CN/glossary.json)；保留稳定 ID、源文指纹、上下文与控制码。
- 工程从 [AGENTS](AGENTS.md) 按任务路由阅读；新基准采用及条款冲突见[基准合并记录](docs/BASELINE_REFRESH_20261122.md)与[历史迁移记录](docs/BASELINE_ADOPTION.md)。示例规范不是游戏已实现功能。
- 反馈应附候选版本、场景、分辨率、复现步骤与截图。未测组合保持未验证。

## 文档与许可

[技术说明](TECHNICAL.md) · [文件格式](docs/FILE_FORMATS.md) · [已知问题](docs/KNOWN_ISSUES.md) · [踩坑记录](docs/PITFALLS.md) · [验收标准](docs/ACCEPTANCE.md)

自有代码及工程文档采用 [MIT](LICENSE)，原创译文采用 [CC BY-SA 4.0](LICENSE-translations.md)。字体及第三方组件保持各自许可和来源通知，详见[许可说明](LICENSING.md)。仓库不分发完整原版游戏、原始资源、FusionFix/ReMade 整套文件或转储；兼容性不等于第三方再分发授权。
