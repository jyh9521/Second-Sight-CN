# 游戏中语音字幕：原生事件与生命周期接入

## 证据范围

- **目标 EXE**：GOG Windows x86 `secondsight.exe`，5,484,544 字节，SHA-256 `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda`。
- 本文接续[首轮字幕调查记录](SUBTITLE_008.md)，目标是为原本无字幕显示的游戏中语音新增独立字幕路径，不以修改原生显示门控或补充新进程转储为前提。
- 已完成静态反汇编与原生 x86 指令离线回放，未启动、操作或附加游戏；本地原生分析文件保存在 `build/subtitle-009/native/`，不入库。

## 最小接入点

| 用途 | 地址 | 原字节 | 调用约定与说明 |
|---|---|---|---|
| 语音事件观察 | `0x456610` | `85 C0 57 8B FA` | 入口 5 字节无相对指令；`ESI=owner, EDX=event, EAX=callback, ECX=userdata` |
| 游戏内字幕绘制 | `0x63D78A` | `E8 A1 20 00 00` | HUD 对无参数 `0x63F830` 的调用 |
| HUD / 关卡字幕重置 | `0x63D494` | `E8 67 21 00 00` | 初始化对无参数 `0x63F600` 的调用（静态唯一交叉引用） |

事件钩子必须完整保存寄存器与 `EFLAGS` 并执行原 trampoline（`0x456615` 依赖入口 `test eax, eax` 的标志位），原 `callback` 按 `cdecl (owner, event, userdata)` 正常调用。

不钩住 `0x45668F → 0x63F6A0` 的原因：原生字幕选择调用已受 `owner.flags` 过滤，观察它会漏掉需要补字幕的语音（且该函数实际为七参数 `(bsId, owner, color, resolvedSpeaker, priority, displayGate, name)`）。

## 语音事件语义

| `event` | 原生含义 | 新增字幕处理 |
|---|---|---|
| `0` | 排队项等待，尚未消费 | 忽略，不触发字幕 |
| `1` | `0x456D00` 填写 active owner，`0x4566A0` 将消费队列头 | 清除同 owner 旧状态（不假定音频已 ready） |
| `2` | 活动语音更新（由 `0x457181` 或 `0x4571C2` 触发） | 校验 active BS／handle 与音频 ready 后建立或更新 cue（同 owner/BS/handle 去重） |
| `3` | 自然结束（经 `0x4566C0`） | 清除该 owner 的 cue |
| `4` | 主动停止／owner 清理（经 `0x4566C0`） | 清除该 owner 的 cue |
| `5` | 丢弃排队项（经 `0x4566A0`） | 非当前活动语音结束，不误杀活动 cue |
| `6` | 请求被 actor 条件过滤（`0x456970` 分发） | 未建立活动语音，不当作开始或结束 |

`0x4566C0` 先调用 `0x63F810(owner)` 脱离原生选中字幕，再分发 event 3/4，最后才清零 owner 的 BS、duration、callback 并将音频 handle 设为 `-1`；因此观察 event 3/4 时各字段仍对应刚结束的台词。

### `owner` 结构字段

| 偏移 | 类型与含义 |
|---|---|
| `+0x00` | 排队项头指针 |
| `+0x04` | 有符号音频 handle（`-1` 表示无 handle） |
| `+0x08` | 当前 BS 文本 ID |
| `+0x0C` | 文字颜色 |
| `+0x10` | 原生优先级 |
| `+0x14` | 说话人名称 BS ID |
| `+0x18` | 剩余估算时长（`float`） |
| `+0x20` | actor / property handle |
| `+0x30` / `+0x34` | `callback userdata` / `callback` |
| `+0x38` | 原生进度／淡入淡出标量（`float`） |
| `+0x44` | 附带动画等资源 handle |
| `+0x48` | 原生 flags（`0x04` 表示字幕选择已处理，`0x08` 传给显示门控） |

渲染阶段不再解引用 `owner`：cue 仅保存 `owner` 数值作身份键，并拷贝校验后的 BS 目标文本、audio handle 与 priority；所有终止由事件与场景重置驱动，不以估算时长做固定倒计时。

## 时序、音频与暂停边界

- `0x457030(owner, actorOr0)` 在 `0x8BB378 == 0` 时跳过全部更新（事件与 duration 均暂停）。
- 原生 duration 每帧减去 `float[0x8BB380] * float[0x7CCE00]`（后者为 `0.01666666753590107` ≈ 1/60），不按系统墙钟计时。
- `0x60D8F0(handle)` 返回音频 ready 状态，`0x60D930(handle)` 返回音频 active 状态；估算 duration 归零但音频仍活动时，`0x4571C2` 仍继续分发 event 2，直至真实播完才分发 event 3。

## 绘制条件与去重仲裁

- HUD 调用点要求 `0x964FCC == 0`、`0x8BB378 != 0`、`0x8AA0E8 != 0`；玩家字幕开关为 `0x50BD60()` 返回的 `0x91C88C`，新增字幕严格遵守此开关。
- `0x61DD90()` 返回 `0xA0A704 != 0`，仅表示脚本序列活动而非“已有定时字幕”；原生 `0x63F830` 在此状态下仍绘制字幕，因此最终候选移除了早期“见 `A0A704 != 0` 就无条件抑制新增字幕”的条件。`0x964B20` 仅见两处读引用，语义不足，不单独作为过场判定。
- 新增字幕与原生字幕在同一 HUD 接入处仲裁：相同 BS 已被原生显示时只画一次；多说话人按优先级与稳定顺序择一显示，高优先级结束后仅恢复仍在播放的候选。无 BS ID、无验证译文或失效音频均不凭空生成字幕。
- 另一套 timed 过场字幕路径查询 `0x584EC0()` 当前时间并比对 `0x95BFA4` 表；原生 `0x638200` 在 `0xA2BD34 == 3` 时不进入 HUD 路径。跨 timed 路径交接仍需实机验证。

## 原生负对照与编译产物回放闭环

### 1. 原生负对照（7/7）

```powershell
python tools/replay_gameplay_caption_events.py --exe build/subtitle-008/native/BASELINE.exe --out build/subtitle-009/native/lifecycle-baseline.json
python tools/replay_gameplay_caption_events.py --exe build/subtitle-008/native/BASELINE.exe --out build/subtitle-009/native/lifecycle-red.json --require-added-captions
```

- 第一条：`PASS: native lifecycle 7/7; native silent-caption draw counts=0,0`（退出 0）
- 第二条：`FAIL: native lifecycle 7/7; native silent-caption draw counts=0,0`（退出 1，预期红灯）

覆盖：flags=0 且 display gate=0 无绘制、flags=4 跳过选择无绘制、连续 event 2 至播完 event 3、tick=0 暂停、`event 5` 不误杀活动项再由 `event 4` 停止、音频未 ready 不选字幕、HUD 重置清理。

### 2. 编译产物红—绿—回滚闭环（33/33）

生产候选 `build/gameplay-captions/runtime-final/SecondSight.Localization.asi`（SHA-256 `9205468bbd1d5a91427837dd3c9142ae74fd1bc44d778f014d57440565ba54f4`）与同目录 MAP（SHA-256 `8cecf87c3abae1eeac913edde328ba4ab17b2b524d213a43e9a414012b401e25`）：

```powershell
python tools/replay_gameplay_caption_events.py --exe build/subtitle-008/native/BASELINE.exe --library build/gameplay-captions/runtime-final/SecondSight.Localization.asi --map build/gameplay-captions/runtime-final/SecondSight.Localization.map --baseline-with-library --require-added-captions --out build/gameplay-captions/events-baseline.json
python tools/replay_gameplay_caption_events.py --exe build/subtitle-008/native/BASELINE.exe --library build/gameplay-captions/runtime-final/SecondSight.Localization.asi --map build/gameplay-captions/runtime-final/SecondSight.Localization.map --require-added-captions --out build/gameplay-captions/events-modified.json
python tools/replay_gameplay_caption_events.py --exe build/subtitle-008/native/BASELINE.exe --library build/gameplay-captions/runtime-final/SecondSight.Localization.asi --map build/gameplay-captions/runtime-final/SecondSight.Localization.map --rollback --require-added-captions --out build/gameplay-captions/events-rollback.json
```

| 模式 | 字面输出 | 退出码 |
|---|---|---|
| BASELINE | `FAIL: native lifecycle 11/11; native silent-caption draw counts=0,0; compiled added-caption draw counts=0,0` | 1（预期红灯） |
| MODIFIED | `PASS: native lifecycle 33/33; native silent-caption draw counts=0,0; compiled added-caption draw counts=1,1` | 0 |
| ROLLBACK | `FAIL: native lifecycle 11/11; native silent-caption draw counts=0,0; compiled added-caption draw counts=0,0` | 1（恢复原生无新增字幕，预期红灯） |

回放直接执行编译后的 `GameplayCaptionEventHook`、`GameplayCaptionObserve`、`GameplayCaptionDrawHook`、`GameplayCaptionResetHook`、真实 `wrapHook` 与原生测量函数，覆盖寄存器／EFLAGS 保真、去重、暂停恢复、多说话人优先级、字幕开关、脚本序列、场景重置、owner 页不可读保护，以及 `640×480`、`1920×1080`、`2880×1800`、`3840×2160` 布局边界。真实音频驱动、多场景交接与无 BS ID 音频仍留待手动验收。
