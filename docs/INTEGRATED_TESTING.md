# 完整三合一测试包与验收约定

> [!NOTE]
> **013 候选概览**：保留全量首轮译文、思源黑体字库、FusionFix、HUD 与字幕修复；主菜单原生中间画布提升至 1024×1024（保持 512×448 逻辑布局）；地图／PDA 沿用 512×512 私有画布，3D 地图相机视口随画布同步换算；训练场 4 张错贴候选材质隔离不加载，其余 5,106 张高清材质继续生效。首次加载材质耗时较长，请耐心等待。

本页随校验通过的完整测试包一并提供，具体包版本以同目录 `package.json` 为准（不再是 005 的菜单／PDA 中间样本）。当前已识别目录的目标字段齐全；008 阶段完成的标点语境复核仅涉及 27 条记录，不等于全量译文审校或实机验收通过。自动化工具不启动、操作或附加游戏进程。

完整测试包保留 **FusionFix、ReMade 高清材质、思源黑体与简体中文汉化**，沿用 GOG 启动兼容模块及 `WindowMode=2` 无边框设置；原安装、EXE 的 LAA 标志、FusionFix 二进制与高清输入均不改动。离线校验或自有宿主通过不等同于实机通过。

当前汉化包含 **5,957 条 BS、PDA 68 页共 447 段**、2 条 EXE 条件提示及 1 张独立生成的载入提示位图。字库采用 6 张 2048×2048 图集（64 px 字格），加上 1 张 UI 位图共 7 项资源。14 条暂无已证活跃消费链的旧文本采用受审计调用者约束的延迟绑定；两条 EXE 提示作为防御性覆盖。完整范围见[全量文本记录](https://github.com/jyh9521/Second-Sight-CN/blob/main/docs/FULL_LOCALIZATION.md)。

## 目录与文件说明

| 路径 | 用途 |
|---|---|
| `game/dinput8.dll` | 本地提供的 ReMade 纹理替换模块，保持原名与原字节 |
| `game/Remaster_Textures/` | 5,106 张活跃高清 DDS，保持原尺寸与内容 |
| `optional/remastered-quarantine/` | 4 张错贴候选原始 DDS，移出运行时搜索目录 |
| `game/dsound.dll` | FusionFix 自带的 Ultimate ASI Loader 10.0.2（仅改名） |
| `game/dsound.ini` | 开启诊断日志，显式优先加载 Compatibility，保留默认延迟初始化 |
| `game/scripts/SecondSight.Compatibility.asi` | 仅在进程内存中适配四处 GOG／FusionFix 指令契约，磁盘 EXE 不变 |
| `game/scripts/SecondSight.FusionFix.asi`、`.cfg` | 固定 FusionFix `13.11.2026.1802-7bce79f`；输出配置仅将 `MAIN.WindowMode` 改为 `2`，其余不变 |
| `game/scripts/SecondSight.Localization.asi` | 独立汉化模块 |
| `game/scripts/localization/` | SLP3 语言包、manifest、字形清单与许可通知 |

输出配置仅将上游默认的 `WindowMode=0` 改为 `2`，不改帧率、失焦暂停或其他选项；原始输入配置保持原字节。测试包是完全独立的本地游戏副本，不使用硬链接或目录联接，也不覆盖原安装（原安装中的 GOG 输入包装器未复制进测试包）。ReMade 本地 DLL 无版本资源，以清单 SHA-256 识别。

## 手动验收步骤

1. 打开本测试包的 `game/` 目录（包编号见 `package.json`），手动双击 `secondsight.EXE`。请勿使用指向原安装或旧测试包的快捷方式；若从终端启动，务必先 `cd` 到该 `game/` 目录（ReMade 按当前工作目录查找材质）。
2. 确认无边框窗口正常、无反复自动切出；检查“选择关卡 / 观看过场动画 / 图形选项 / 档案 / 退出”，再浏览音量、难度、统计、按键设置与档案提示，截图确认思源黑体清晰度与裁切情况。
3. 打开 PDA，先核对 Isolation 的“任务目标”和“任务简介”，再检查人物、能力与武器资料。重点观察长文自动折行、超链接点击、段间接续、翻页与滚动；任务短句“逃离”“离开隔离室”无末尾句号，剧情简介保留正常标点，能力页动态按键应随改键同步更新。
4. 开启游戏字幕选项：先复核高分辨率过场字号，再确认醒来后主角独白与 NPC 对话出现底部字幕并随语音结束消失，暂停、取消对白、重复对白与读档后无旧句残留。继续推进剧情，检查病历、邮件、多段电脑文档与载入提示，并记录进出 PDA、读档、切关、切窗后的字形、贴图与稳定性（高清包包含 108 张 8K 材质，留意加载时间与内存占用）。
5. 退出后保留截图与日志：`game/dsound.log`、`game/scripts/SecondSight.Compatibility.log`、`game/scripts/SecondSight.Localization.log`，以及实际生成的 ReMade／FusionFix 日志。若日志未生成也请一并反馈。

### 统计与存档注意事项

- 569 个 BS 槽按空值、内部项、其他平台、专名或机器字面值等理由原样保留；`WinterICE`、`JC`、密码、文件名、邮箱与检索键不视作漏译。
- “快速滚动”“按钮不可用”属于防御性覆盖；载入提示为独立生成，版权原图与标志保持原样；旧暂停／Controls 不走当前 PC 路径，不另加补丁。
- BS 日志中的 `expected-direct` 应对照同包 manifest 的 `bs_binding.direct_ids`，`deferred` 包含延迟绑定的旧文本与五段组合终端（不要把 5,957 总数直接当作 `expected-direct`）；PDA 目标为 447 段。
- 新构建默认不复制存档。`--inherit-local` 可从指定的上一版同级测试包继承本地 `profiles/` 与无边框 FusionFix 配置。GOG 版会从注册表安装路径定位共享 `profiles/`，因此各测试包仍可能读写同一存档；该参数不修改注册表或共享存档。
- 请勿在保留当前固定 FusionFix 的前提下单独停用 Compatibility 模块，否则会重新触发原始启动签名不匹配。004 无边框记录与 003 启动适配依据见 [STARTUP_004.md](https://github.com/jyh9521/Second-Sight-CN/blob/main/docs/STARTUP_004.md) 与 [STARTUP_COMPATIBILITY.md](https://github.com/jyh9521/Second-Sight-CN/blob/main/docs/STARTUP_COMPATIBILITY.md)。

## 分层排查脚本

先手动关闭游戏，再在测试包根目录执行以下命令以临时关闭高清层（保留 FusionFix 与汉化，不启停游戏）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Set-HD.ps1 -Mode disable
```

脚本校验 hash 后将 ReMade 的 `game/dinput8.dll` 改名为 `.dll.disabled`，不删除材质。重新启用高清层：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Set-HD.ps1 -Mode enable
```

也可运行 `Disable-Localization.ps1` 单独停用汉化模块（保留 FusionFix，不等同于恢复纯原版）。切换开关后包清单校验会报告文件差异，恢复默认后再核对即可；纯原版对照请直接使用未改动的原安装。

## 版本保留策略

构建器仅在新包完整校验通过后，按递增编号在 `dist/` 中保留最近两个受管测试包（历史上 005 完成时清理了 003）。删除旧包前，工具会将旧包的 `profiles/`、CFG、INI 与 LOG 备份到 `build/package-retention/<新包>/preserved-user-files` 并逐文件校验 SHA-256，备份失败即停止清理。输入材质目录、FusionFix 目录、研究证据以及未完成／无法识别的目录均不在自动清理范围内。

提交反馈时请注明：包编号、三项组件是否分别生效、场景与操作、分辨率、截图及日志。

## 历史检查点

001／002 曾遇启动签名故障；003 日志证实三个模块按序初始化但在纹理路径退出；004 确认进入菜单并看到部分中文与短 PDA；005（832 条 BS、447 段 PDA）属于菜单／PDA 扩展检查点，详见[005 记录](https://github.com/jyh9521/Second-Sight-CN/blob/main/docs/MENU_PDA_005.md)。

## 字幕功能与近期版本复测重点

新增字幕由已审计 speech owner 的真实播放事件驱动，以源绑定 BS 记录查找译文，不靠关卡计时猜对白。多说话人按优先级稳定选一条，结束／中止清除，重载 HUD 与 BS 时重置，字幕开关关闭时不绘制。原有定时过场字幕保持独立，HUD 内同一条原生／新增对白只绘制一次。无文本 ID 的音效／呻吟与未走已审计队列的媒体不在覆盖范围内。

- **009 复测**：开启字幕，复现“啊，不行！我怕是撑不下去了……”及附近普通对白，确认两侧深色竖线消失；检查菜单、PDA、过场与对白清晰度，留意“。 ， 、”垂直位置（详见 `docs/RENDER_POLISH_009.md`）。
- **010 重点**：4K 下复核左上角按键教程与左下角“徒手”，确认字号足够且不遮挡图标。
- **012 重点**：同分辨率对比主菜单、地图与 PDA；检查地图边框、箭头与交互区域；核对过场左下角时间／地点、字幕以及“治疗”文字是否显示完整。作弊菜单默认加载：启动游戏后按 `F1` 打开“《第二视界》作弊菜单”，按需勾选无限生命、无限超能力或隐身（关闭面板保留勾选，退出游戏清空）；关闭游戏后可通过 `Set-GameplayTweaks.ps1 -Mode Disable` / `-Mode Enable` 停用或恢复。详细边界见 `docs/MENU_TWEAKS_011.md`。
- **013 重点**：检查训练场原位置带灯墙面是否不再出现眼睛／牙齿错贴；4K 下对比主菜单汉字边缘并确认鼠标热点对齐；在地图界面停留与反复开关，确认 3D 地图不再缩在左上角，地图文字与 PDA 阅读保持清晰（详见 `docs/DISPLAY_013.md`）。
