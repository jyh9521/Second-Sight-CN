# 中文 PoC 001 手动测试说明（历史）

> [!NOTE]
> 本页保留 **PoC 001** 的历史手动测试清单（不是游戏内测试报告）。001 阶段已完成离线构建：49 项合成测试、离线宿主与 299 个包内清单文件校验通过，原安装 305 个文件不变，包目录为 `dist/poc-zh-CN-001`（现已按两版保留策略清理）。当前完整候选的测试说明见[完整三合一测试包说明](INTEGRATED_TESTING.md)。

自动化只做构建、复制与离线校验，不自行启动游戏；此前一次隔离副本启动在截图前中止，未形成实机通过结论，所有游戏操作均采用手动测试。

## 001 样本范围

| 类型 | 样本内容 | 检验重点 |
|---|---|---|
| 菜单 | 21 条 BS（如 ID 850“新游戏”、899“选项”、872“字幕”） | 基础中文显示、选中状态、标签边界 |
| 剧情候选 | 11 条 BS（含“我在哪里？”“让我帮你。”等） | 定位对应场景后检验字幕显示与时序 |
| PDA | `p055.r000.s000`～`p055.r003.s000`：任务目标 / 隔离 / 逃离。 / 离开隔离室。 | 同一 Isolation 任务页的标题与短正文 |

当时剧情候选尚未完成场景映射，看到其他英文字幕属于预期；PDA 样本也不是四个完整页面，未覆盖长段落、分页或滚动。

样本来源为 [poc.json](https://github.com/jyh9521/Second-Sight-CN/blob/main/locales/zh-CN/poc.json)。001 构建器拒绝带控制码或 `%` 的条目，字库采用六张 256×256 DXT3 图集；标记编码是内部传输格式，不应直接显示为数字或乱码。

## 测试准备

1. 按[构建说明](https://github.com/jyh9521/Second-Sight-CN/blob/main/BUILDING.md)生成隔离包并运行校验：`python -X utf8 tools/stage_poc.py --verify --out dist/poc-zh-CN-001`（不启动游戏）。
2. 测试包内 `game/` 为独立本地副本，`package.json` 记录打包时的文件 hash，请勿覆盖原安装目录；完整性校验应在启动测试或修改配置前运行。
3. 记录包标识、原版 EXE hash、FusionFix 版本与配置、分辨率及窗口模式；初次测试仅配合固定 FusionFix，不混入未评估模组。
4. 包内 `game/profiles/` 初始为空，构建器不复制原存档；仍请自行备份个人存档（001 阶段未验证所有注册表／用户目录隔离情况）。
5. 手动双击包内 `game/secondsight.EXE` 启动，勿使用指向原安装的快捷方式。

> [!TIP]
> **后续完整包补充**（不属于 001 历史样本）：若测试包内含 `Set-GameplayTweaks.ps1`，F1 作弊菜单默认随包加载，三项开关仍需手动勾选；关闭游戏后可执行 `-Mode Disable` 停用。

## 第一轮：菜单与启动

- 检查“新游戏”“选项”“字幕”等样本，保留完整画面截图而非局部裁剪。
- 检查是否缺字、模糊、截断或显示编码数字，以及菜单选中／切换是否正常。
- 检查未翻译英文、数字、普通逗号与按键提示是否正常。
- 保留 FusionFix 原功能与当前配置，记录异常是否随配置变化。出现加载失败或崩溃时先退出并保存日志。

## 第二轮：剧情字幕与 PDA

- 在实际剧情中定位候选字幕，记录场景、角色、存档位置、触发方式及出现／消失时机；未遇到时记“场景未定位”，不直接判定 ID 失效。
- 打开对应 Isolation 任务页核对四条中文；反复进出 PDA、切换页面，观察缓存与指针替换是否持续生效。
- 分别保存字幕与 PDA 截图；长字幕、长段 PDA、分页／滚动、控制码与按键占位符需待后续专门样本验证。

## 日志消息速查

模块日志位于测试包的 `game/scripts/SecondSight.Localization.log`。以下为代码中定义的诊断输出（不代表当时已实测观察到）：

| 日志消息 | 含义 |
|---|---|
| `HOOKS installed; ... runtime acceptance pending` | 预期字节校验通过并已写入挂钩，仍需手动观察画面 |
| `FONT mode=1; descriptor refreshed` | 已执行字体模式适配，不证明图集渲染成功 |
| `ATLAS read served` | 模块已响应图集读取，不证明最终显示正确 |
| `BS substituted=32 expected=32` | 32 条 BS 原文匹配并替换指针，不证明所有场景均已到达 |
| `PDA substituted=4 expected=4` | 所选四个字段匹配并替换，需配合页面截图核对 |
| `IDENTITY REJECTED; no game-memory access or writes` | 宿主身份不符（离线宿主中属预期；真实游戏中需核对版本与路径） |
| `HOOK CONFLICT at ...; no patches installed` | 目标位置原字节不符，模块拒绝安装；需记录模组列表与加载顺序 |

计数低于预期时请保留完整日志与实际语言设置。`HOST PASS` 仅表示离线宿主校验通过，不能替代游戏日志与截图。

## 后续兼容矩阵

三类基础画面通过后，再逐项验证 FusionFix HUD／过场配置、4:3／16:9／超宽、不同分辨率、读档、切关与设备重置；每种组合单独记录，不相互外推。其他 Nexus 模组待文件评估后再纳入。

## 退出与恢复

PoC 仅修改进程内存，退出游戏后即失效，不改写磁盘 EXE 与 PAK。**先手动关闭游戏**，再在测试包根目录运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Disable-Localization.ps1
```

脚本校验 ASI hash 后将 `game/scripts/SecondSight.Localization.asi` 改名为 `.asi.disabled`，保留 FusionFix。禁用后原始包校验会因改名报告差异（属预期文件状态变化）；需要纯原版对照时请直接使用未改动的原安装。

## 反馈模板

```text
测试包/提交：
EXE SHA-256：
FusionFix 版本与设置：
分辨率/窗口模式：
场景、存档与操作步骤：
菜单 / 字幕 / PDA：通过、失败或未到达
预期 / 实际：
截图与完整模块日志：
恢复结果：
```

001 阶段原计划在菜单、字幕、PDA 与基础 FusionFix 共存确认后再进入全量汉化；后续已调整为完整包统一验收，不再以中间包测试作为开发前提。未测项目统一追踪于[已知问题](https://github.com/jyh9521/Second-Sight-CN/blob/main/docs/KNOWN_ISSUES.md)。
