# 006 加载等待：历史报告与更正

> [!NOTE]
> 2026-11-17，006 手动测试最初报告停在加载画面无响应，随后测试者更正：**游戏并未卡住，等待材质加载后可正常进入**。随后的汉字错乱问题见[007 跨字库页错字修复](GLYPH_FIX_007.md)。本页保留当时的事件日志、转储分析与排查工具记录作为历史证据，不再采集新的前台转储。

## 初始现场观察

- Windows Application 事件 1002（记录号 63268，本机时间 14:43:43 UTC+9）及 `AppHangB1` 报告指向 006 游戏 EXE。
- Compatibility、FusionFix 与本地化模块均已加载，本地化日志记录了 6 次字库读取与字体模式初始化。
- BS 日志重复出现 `substituted=5867 expected-direct=5938 deferred=19`（71 条差额为独立源文变体问题，见下文）。
- 7 个核心文件（EXE、本地化 ASI、语言包、FusionFix、Compatibility、高清代理、UAL）SHA-256 均与 006 清单一致；无新崩溃转储（已有 5 份 CrashDumps 均早于本次运行）。

## 14:59 手动转储离线分析

测试者提供的 `secondsight.DMP`（304,925,013 字节，SHA-256 `d8d542b1331ce2469530a45040a38daa7186417661bc2691d6ddb4571ef04e3c`）指向 006，包含全部三个模组、17 个线程与 647 个内存区间，无 `ExceptionStream`（属于手动状态快照，非崩溃转储）。

### 1. 采样时主循环处于后台暂停等待

- 主线程 ID 4252，WOW64 上下文位于 `0xAF544`，EIP 停在 `ntdll!ZwDelayExecution+0xC`。
- 栈段为 `SleepEx → Sleep → secondsight.EXE+0x246592`；帧循环 `0x646550` 中 `0x64658E`（`6A 64 FF D5`）调用 100 ms 休眠，未停留在汉化函数内。
- 状态对象 `0x9FE900` 字段：`+0x1EA=0`、`+0x1EC=1`、`+0x1F0=1`、`+0x1F4=1`、`+0x1F8=0`；`0x643FF0` 读取 `+0x1F0 > 0` 进入休眠分支。
- FusionFix 启用了 `WindowMode=2` 与 `PauseOnFocusLoss=1`，且测试者确认采集转储时已切到任务管理器，游戏处于后台。因此该快照反映的是正常的失焦暂停，不能归因于前台死锁。

### 2. 独立缺陷：英／美源文变体导致 71 条未绑定

转储中语言索引 `*(int*)0x875E80 = 1`，后缀表 `0x875EB0` 选择了 `nxa.bs`（美式 `data/strssnxa.bs`，SHA-256 `78e8e6959c3bdfa193985301602fbe37f6eb6f09b4d4846a16439f208f441230`），转储中完整 211,281 字节字符串池与之完全吻合；而 006 构建时仅核对英式 `data/strsspxe.bs`。

英／美两版 BS 共存在 73 条差异：其中 71 条直接绑定项因原文不等被跳过（5,867 匹配 + 71 跳过 + 19 延迟 = 5,957），另有 2 条延迟项（314、3647，后者影响五段组合终端的严格源文校验）。007 已通过 SLP3 显式英／美源文别名契约彻底解决该问题，不模糊匹配、也不强改游戏语言设置。

## 转储读取器与历史采集脚本

为解析这份无异常流的 WOW64 转储，`tools/minidump_reader.py` 补充了可选异常流、ThreadList 与 `--wow64`（AMD64 TEB `TLS[1]+4` 上下文恢复，参见 [Microsoft WOW64_CONTEXT](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-wow64_context) 与 [LLDB MinidumpParser](https://lldb.llvm.org/cpp_reference/MinidumpParser_8cpp_source.html)）：

```powershell
python -X utf8 tools/minidump_reader.py --dump "$env:LOCALAPPDATA/Temp/secondsight.DMP" --wow64 --out build/hang-006-20261117/dump-analysis/threads.json
```

旧读取器报 `KeyError: 6`（退出 1），新版输出 `RECORDED DUMP: exception=absent; threads=17; x86_contexts=17; memory_ranges=647; no target execution`（退出 0），独立副本回滚恢复旧行为。

反馈更正前还准备了手动前台采集脚本 `tools/collect_hang_dump.ps1`（调用 [MiniDumpWriteDump](https://learn.microsoft.com/en-us/windows/win32/api/minidumpapiset/nf-minidumpapiset-minidumpwritedump)，等待连续前台 8 秒后间隔 ≥5 秒采两份快照，不启停或附加调试），更正后已不再需要执行：

```powershell
# 历史备忘，当前无需运行；OutputDirectory 须不存在
powershell -NoProfile -ExecutionPolicy Bypass -File tools/collect_hang_dump.ps1 -ExpectedExecutable "$PWD/dist/poc-zh-CN-006/game/secondsight.EXE" -OutputDirectory "$PWD/build/hang-006-foreground"
```

本地证据保存在 `build/hang-006-20261117/`，原始 DMP 保留在测试者本地位置，不复制或上传仓库。
