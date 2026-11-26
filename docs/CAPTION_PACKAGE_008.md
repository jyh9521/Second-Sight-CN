# 008：新增游戏中对白字幕与过场字号

## 交付状态

已生成独立本地完整候选 `dist/poc-zh-CN-008`，5,414 个清单文件通过校验；保留 FusionFix、全部 5,110 张 ReMade DDS、思源黑体、全量首轮译文及 `WindowMode=2`。全程未启动、操作或附加游戏，状态为 `awaiting-user-runtime-test`，不属于正式发行或全游戏验收通过。

008 改为**新增主角独白与 NPC 对话的实时字幕显示**，不再以补充新的进程转储作为前提。字幕文案直接来自现有语音 BS 记录的目标文本，不凭空听写，也不靠关卡开始时间猜测对白。

## 产物身份

| 产物 | SHA-256 |
|---|---|
| 原 GOG EXE（保持不变） | `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda` |
| 007 基线 ASI | `fe4b102f17eeb0e900c0d1bdaf3da89c7069cb2e26ebe65dc0ae84c77687219c` |
| 008 本地化 ASI | `9205468bbd1d5a91427837dd3c9142ae74fd1bc44d778f014d57440565ba54f4` |
| 008 `locale.bin` | `151beae66c5a207d8229a84b1549d3d83e76875b6ba450c134c88e9c4b2eef40` |
| 008 `package.json` | `9765252377c205264d817e4553ebafd7e7293603f8e6c63b72944f4f4b793563` |

独立编译目录与测试包内的 ASI／`locale.bin` 校验值逐字节一致。`package.json` 记录完整相对路径与校验值，完整游戏副本与第三方资源仅保留在本地，不上传 GitHub。

## 改动内容与验证层级

- `0x456610`：保存寄存器与标志位，观察 speech 事件后照常执行原回调与分发；将 BS ID、音频 handle 与优先级写入有限状态表。
- `0x63D78A`：在原 HUD 接入处绘制新增字幕，无新 cue 时保留原生回落；尊重字幕开关，HUD 内相同对白不重复绘制。
- `0x63D494`：HUD 初始化与 BS 重载时清空旧 cue；结束／中止事件只清除对应 owner，取消排队项不误杀当前正在播放的对白。
- `0x543031`、`0x5431E8`：过场专用私有 `Style.x/y *= RenderHeight/480`，测量、折行与绘制共用同一副本，出口恢复原样式，不永久放大菜单或 PDA。
- 不触碰 FusionFix 文字入口，不改原 EXE、FusionFix 二进制与 ReMade 输入；27 条固定上游写区间与当前 21 处审计区间互不重叠。

原生 ABI、字段与回放细节见[新增语音字幕研究](research/GAMEPLAY_CAPTIONS.md)，早期字号调查见[首轮字幕调查记录](research/SUBTITLE_008.md)。曾考虑用脚本序列标志屏蔽新增字幕，复核发现它并不等同于“已有定时字幕”，因此移除了该条件。

| 验证层级 | 008 结果 | 边界说明 |
|---|---|---|
| 数据校验 | 严格目录 0 错误；5,957 BS、447 PDA、2 EXE 目标字段齐全；源绑定构建通过 | 非全量人工审校；27 条仅复核标点语境 |
| 自有工程 | 243 项测试、真实／合成宿主、错误宿主拒绝、x86 编译全部通过 | 非游戏运行 |
| 离线原生回放 | 新增字幕 33/33、过场字号 12/12、字库批次 14/14 全部通过 | 非音频设备、GPU 像素或全关卡实测 |
| 本地包校验 | 5,414 文件通过；包内 ASI／locale 与回放产物一致；原安装 307 文件不变 | 非正式安装器／升级卸载 G4 |
| 游戏内实机 | 008 待手动测试 | 离线通过不替代 G3 |

回放中语音／BS 输入、音频 ready/active、GPU 提交与系统资源均为合成边界，事件、状态、绘制、wrap 与原生测量均运行真实编译代码。未沿已审计队列播放的声音、无 BS ID 的音效／呻吟以及无文本音频不在覆盖范围内。

## 基线、修改与隔离恢复

完整命令见 [BUILDING.md](../BUILDING.md#008-新增对白字幕与完整包)。四件本地证据保存在 `build/gameplay-captions/verification-final/`：`MODIFIED_FILE.asi`、`DIFF_FILE.patch`、`VERIFICATION.txt` 与可执行 `ROLLBACK.sh`（仅恢复命名独立副本，不触碰原安装或交付包）。

| 阶段 | 字面输出摘要 | 退出码 |
|---|---|---|
| BASELINE | `BASELINE REPRODUCED: gameplay=1; cutscene=1; host=0; added captions absent and fixed pixel scale` | 1（预期红灯） |
| MODIFIED | `MODIFIED PASS: gameplay=33/33; cutscene=12/12; host=0; game_launched=false` | 0 |
| ROLLBACK | `ROLLBACK PASS: isolated ASI and locale restored to 007; native cases equal baseline; modified retained; game_launched=false` | 0 |

恢复后的独立副本回到冻结 007 的 ASI／`locale.bin` SHA-256，原生映射副本恢复五处原字节且行为与基线完全一致；008 模块与完整包保持修改状态。初版证据包装脚本因把 `rollback_bytes_verified` 审计标志混入行为 cases 导致比对失败，移至报告顶层后解决（早期失败日志留存于 `build/gameplay-captions/verification/ATTEMPT.txt`）。

## 版本保留与 GitHub Actions

008 校验通过后，受管 `dist/` 清理了 006（释放 9,235,749,631 字节），保留 **007、008**（清理前已将 006 的 6 份 CFG/INI/LOG 备份并校验至 `build/package-retention/poc-zh-CN-008/preserved-user-files/`）。如需回退至字幕改动前版本，直接使用独立的 007 包即可；包内 `Disable-Localization.ps1` 仅停用汉化，不等于纯原版。手动测试步骤见[完整三合一测试包说明](INTEGRATED_TESTING.md)。

同期 GitHub Actions 失败源于严格目录的 51 项编辑发现，修复数据与精确语境后两项远端 job 均已转绿，详见[CI 修复记录](CI_REPAIR.md)（最终字幕源码提交的对应运行结果单独保存在本地 `build/ci-repair/final-*.json`）。
