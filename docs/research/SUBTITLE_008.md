# 007 字幕反馈：首轮字号修复与对白调查（历史检查点）

> [!NOTE]
> **后续进展**：开发已改为新增主角独白与 NPC 对话的实时字幕功能（不再等待新的 DMP 转储），详见[新增语音字幕研究](GAMEPLAY_CAPTIONS.md)与[008 记录](../CAPTION_PACKAGE_008.md)；当时阻塞构建的 51 项编辑门禁发现也已在[编辑修复](../EDITORIAL_REPAIR.md)中全部关闭。本页保留首轮静态调查、过场字号修复依据与失败经验，文中 `008` 仅指当时的工作编号。

测试者确认两张 2880×1800 截图均来自 007：过场字幕字号偏小；醒来后的主角独白与 NPC 对话完全无字幕。自动化全程未启动、操作或附加游戏。

## 首轮状态与证据身份

| 问题 | 当时状态 | 已完成 | 未完成 |
|---|---|---|---|
| **SUB-001** 高分辨率过场字号 | `fixed_in_development / medium` | 原生指令红／绿回放、真实编译 `wrapHook` 联合验证、隔离恢复 | 实机像素清晰度、场景布局、设备重置与 G3 验收 |
| **SUB-002** 游戏中对白缺字幕 | `investigating / high` | 五条源绑定、语音队列至字幕渲染静态链、只读转储工具 | 007 现场运行状态与根因（后续在 008 改为新增独立事件字幕） |

- 固定 GOG EXE（5,484,544 字节）：`4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda`
- 源码起点：`af73f71f47e361179f252bb1601eadd5abc9976f`
- 冻结 007 ASI：`fe4b102f17eeb0e900c0d1bdaf3da89c7069cb2e26ebe65dc0ae84c77687219c`
- 本轮字号候选 ASI：`efe7655a46b14f92033fa3d074cb88a398d15d558af2d853e76459f8759f4551`
- 联合宿主所用 007 `locale.bin`：`7521329758ec89fe38bafb2313620db52c9f2b2c936c9c177bbe366500b02d4c`
- 本地反馈截图（`build/subtitle-008/feedback/`）：`cutscene-small.png`（`a7647a4365208e93875b71e87d06625300a003dd9ace2cd4a6dc786f1a1904fb`，可见文本对应 BS 964）、`gameplay-no-caption.png`（`44983121f43f5d8c9ac190b385212741dadaf95a85d43a7057d133ea13d175a0`）

## SUB-001：过场字幕字号根因与最小修复

过场字幕循环使用共享 style 21（原生 `x/y = 1`），中文几何高度固定为 `16 × 0.87 × style.y ≈ 13.92 px`，因此在高分辨率下显得极小；直接放大共享 style 21 会连带破坏菜单与 PDA。

新增 [subtitle_layout.h](../../src/subtitle_layout.h) 在已审计的过场循环内创建私有样式副本并按 `RenderHeight / 480` 等比缩放 `Style.x/y`，测量、折行、行距与绘制共用该副本，出口恢复原字体指针、序号与描述符（不改原样式表，也不触碰 FusionFix 的 `0x612BC0` / `0x613330`）：

| 地址 | 预期原字节 | 修改与边界 |
|---|---|---|
| `0x543031` | `E8 5A D5 0C 00` | 将 `SetFont` 调用转向 `beginCutscene`，保留原调用与返回值 |
| `0x5431E8` | `D9 05 B4 74 96 00` | 所有 cue 分支汇合出口：恢复状态、重放 `FLD` 后跳回 `0x5431EE` |

### 回放验证结果（12/12）

1. **基线负对照**：5 种分辨率 × 7/72 字仅 480p 两例满足等比高度（2/10，退出 1）。
2. **仅放大绘制负对照**：高度 10/10 但测量宽度失配（退出 1）。
3. **完整候选**：真实编译的字号 hook、`wrapHook`、`transport::wrap` 与原生测量联合执行，10 例加 0 cue / 2 cue 共 **12/12 通过**（退出 0）；原 style 21 字节与出口寄存器／标志保持不变。
4. **2880×1800 实测数据**：缩放比 `3.75`，几何字高 `52.2 px`，72 字样例折为两行、测量宽 `2609`（早期未带 `wrapHook` 研究值为 `2714`）。
5. **隔离恢复**：独立 ASI 副本恢复 007 hash，Unicorn 内存撤销两处字号补丁后行为回到基线。

### FusionFix 精确写区间审计

重读固定上游提交 `7bce79ffaeee61f95db59a68b35a150cd8644223` 中的 `Cutscenes.ixx`（SHA-256 `3538d30871c0d8b4a1d7e7054575c9b755c42f6ad5b041abd56cb07181bbfe42`）：

- `top 0x542FE0`：x86 mid-hook 覆写首条 6 字节 `FILD`，另写 `+10` 处 4 字节指针。
- `bottom 0x543003`：仅写 `+20` 处 4 字节指针（无 bottom mid-hook）。
- 仅对这两条按完整源码 hash 与地址绑定收窄写区间，其余 25 条保留 96 字节保守包络；最终 27 条固定 pattern 与 18 处汉化补丁区间互不重叠。

## SUB-002：游戏中语音到字幕的静态调用链

[inspect_dialogue_routes.py](../../tools/inspect_dialogue_routes.py) 确认 BS 2472–2475 与 2508 均有完整原文与译文，调用链如下：

- 主角独白：`0x562A71 → 0x5B1D90 → 0x453680`（queued flags = `0`，`0x5B1DA9`）；NPC 2508：`0x563B5E → 0x453680`（queued flags = `2`，`0x563B4B`），两者均不含 `0x100` 禁字幕位。
- `0x453680 → 0x456900 → 0x456850` 入队 → `0x456D00` 播放并设置 owner display bit `0x08`（`mode==2` 或 `mode==1 && handle>0` 会清除该位）→ `0x456610 → 0x63F6A0` 选择字幕（写入 `0x9FE8DC`）→ `0x63F830` 绘制。
- 关键内存状态：`0x9649E8`（mode）、`0x91C88C`（字幕选项）、`0x8AA0E8`（HUD gate）、`0x9FE868`（active BS）、`0x9FE8DC`（display gate）、`0x9FE8D8`（owner）、`0x8BDBD4`（priority）、`0x9FE8D4`（fade）。

[inspect_subtitle_dump.py](../../tools/inspect_subtitle_dump.py) 校验 PE 头与八处未改指令后只读解码字段；实测旧 006 后台转储（`d8d542b1331ce2469530a45040a38daa7186417661bc2691d6ddb4571ef04e3c`）读得 `mode=0 / option=0 / HUD=1 / activeBS=0 / display=0`（属 006 历史快照，不用于解释 007）。原计划采集 `secondsight-007-dialogue.DMP` 的方案在 008 改为新增独立语音字幕后已不再需要。

## 首轮命令与保存状态

复现命令见 [BUILDING.md](../../BUILDING.md#首轮字幕离线调查与字号候选历史)。四件本地证据保存在 `build/subtitle-008/verification/`（`MODIFIED_FILE.asi`、`DIFF_FILE.patch`、`VERIFICATION.txt`、`ROLLBACK.sh`），`BASELINE=1 / MODIFIED=0 / ROLLBACK=0`。当时工程测试 231 项通过、字库切页 14/14 通过、文档链接 46 文件 0 错误，原安装 307 文件未变。
