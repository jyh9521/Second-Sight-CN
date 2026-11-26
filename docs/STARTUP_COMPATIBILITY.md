# PoC 003：启动退出定位与兼容适配（历史）

## 问题现象与观测证据

手动测试反馈显示：001 双击无反应，002 弹出 ReMade 的 `D3D9 Shader & Texture Tools` 窗口后退出（该窗口不是报错框，也不代表高清纹理已生效）。

2026-11-17 的 Windows Application Error／WER 与两份既有转储指向同一异常：`SecondSight.FusionFix.asi + 0x519E5`，异常码 `0xC0000005`（读取地址 0）。故障指令为 `FF 30`（`push dword ptr [eax]`），`EAX=0`，对应 pattern 匹配向量的 `begin`/`end`/`capacity` 均为 0。两份转储均未加载 `SecondSight.Localization.asi`，002 的 UAL 日志也止于 FusionFix 加载阶段。

本阶段仅对既有日志、转储与静态文件做了离线分析，未启动、附加或操作游戏。REA 确认了输入 PE 身份，因 Ghidra 的 JDK 前置条件未满足，指令、上下文与签名证据均来自本项目 minidump 读取器、pefile 与 Capstone。

## 根因与范围

固定版本 FusionFix 的 [Resolution::Init](https://github.com/ThirteenAG/WidescreenFixesPack/blob/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix/Resolution.ixx#L56-L67) 搜索原版指令签名后直接调用 `filter.get_first()`，未处理空结果；而固定 GOG EXE 在该位置放置了刷新率跳板，导致签名缺失。

进一步扫描发现另有三处 GOG 宽高比跳板与 FusionFix 的指令假设冲突。仅补一处空指针检查会遗留后续故障，因此 003 统一提供四处、共 22 字节的进程内兼容指令契约：

| 虚拟地址 | GOG 当前指令字节 | 提供给 FusionFix 的指令契约 |
|---|---|---|
| `0x4171B9` | `E9 14 B7 FE FF` | `83 F8 55 7F 15`（条件跳转指向 `0x4171D3`） |
| `0x44975B` | `E9 E4 93 FB FF 90` | `D8 0D 70 CC 7C 00`（随后由 FusionFix 重定向乘数） |
| `0x58392F` | `E9 84 F2 E7 FF` | `68 AB AA AA 3F`（4/3 浮点立即数） |
| `0x4F01CB` | `E9 15 2A F1 FF 90` | `D8 0D <适配器自有 float 地址>` |

Overlay 使用适配器内持久、可写、初值 4/3 的 `float` 存储，避免 FusionFix 将动态宽高比写入共享常量或 GOG 临时变量（[GameRef](https://github.com/ThirteenAG/WidescreenFixesPack/blob/7bce79ffaeee61f95db59a68b35a150cd8644223/includes/gameref.hpp) 与 [ComVars](https://github.com/ThirteenAG/WidescreenFixesPack/blob/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix/ComVars.ixx) 允许该指针契约）。原 GOG 跳板与共享变量保持原字节，且四处地址与本地化模块写入区间无交集。

## 实现要点

- 独立、语言无关的 `SecondSight.Compatibility.asi`（源文件 `src/startup_compat.cpp` / `.hpp`）。
- UAL 配置显式设置 `LoadExtraPlugins=scripts\SecondSight.Compatibility.asi`，确保在 FusionFix 之前初始化（参见 UAL v10.0.2 [plugins.cpp 第 138–153 行](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/source/loader/plugins/plugins.cpp#L138-L153)）。
- 写入前校验原 EXE SHA-256、固定 FusionFix SHA-256、加载顺序与四处预期原字节，仅在进程内存中生效，不修改磁盘 EXE、FusionFix 或原安装。
- `DllMain` 不执行补丁，`InitializeASI` 具备防重复调用保护；版本或字节不符时拒绝写入并记录日志。
- 模块随进程退出失效；保留当前固定 FusionFix 时切勿单独停用 Compatibility 模块。

## 离线回归

`assets/fusionfix-startup-contracts.json` 记录了固定上游源码中的 27 条直接字节签名与唯一位置：

```powershell
python -X utf8 -m unittest discover -s tests -q
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1
python -X utf8 tools/startup_compat.py prepare --exe "$Game/secondsight.EXE" --out build/startup-003
python -X utf8 tools/startup_compat.py probe --image build/startup-003/BASELINE.image
python -X utf8 tools/startup_compat.py probe --image build/startup-003/MODIFIED_FILE.image
```

基线探针为 23/27（缺失 4 项，退出 2），经兼容适配器处理后的分析镜像为 27/27 唯一匹配（退出 0）；`ROLLBACK.sh` 在独立 `ROLLBACK_TEST.image` 上逐字节恢复原镜像。证据保存在本地 `build/startup-003/`（`MODIFIED_FILE.image`、`DIFF_FILE.json`、`VERIFICATION.txt`、`ROLLBACK.sh`），转储分析位于 `build/startup-investigation/`。

## 后续实机结果（003 → 004）

003 的手动运行日志证实 `SecondSight.Compatibility.log` 输出 `COMPAT APPLIED`，FusionFix 与本地化 ASI 均成功加载，并完成 6 次字体读取与 32 条 BS 替换；但测试者反复失焦后在原 EXE 另一处纹理路径退出，未进入主菜单。后续排查与 004 无边框配置见[004 记录](STARTUP_004.md)。
