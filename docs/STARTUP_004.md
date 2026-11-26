# PoC 004：无边框启动与第二处退出记录（历史）

## 003 实机反馈与故障定位

003 的手动测试反馈显示：高清工具窗口开始滚动后，游戏窗口弹出并反复切回桌面，手动切回仍再次失焦，随后退出、未进入主菜单。不过与 001／002 不同，003 的日志已确认越过了早先的启动签名故障：

- Compatibility：`COMPAT APPLIED`
- UAL：FusionFix 与本地化 ASI 均加载并输出 `plugins loaded`
- 本地化：6 次 `ATLAS read served`、`FONT mode=1; descriptor refreshed`、`BS substituted=32 expected=32`

Windows Error Reporting 与测试者转储指向另一处异常：`secondsight.EXE + 0x135FC`，异常码 `0xC0000005`（读取地址 0）。现场 `EAX=0`，指令为 `8B 08`（`mov ecx, [eax]`）；调用参数为纹理槽 0，该槽对象指针为空，导致原生 `0x4135A0` 路径在准备调用虚表 `+0x48` 前发生空指针访问。

只读证据保存在本地 `build/startup-004/`（`recorded-crash.json`、`fault-proof.json`、`fault-disassembly.txt` 及 003 配置／日志快照）。

## 004 改动：默认无边框模式

检查 003 输出发现，打包器直接复制了上游默认配置，使 `[MAIN] WindowMode = 0`（独占全屏）。自 004 起，输出配置默认改为 `WindowMode = 2`（参见固定 FusionFix 的 [Window.ixx](https://github.com/ThirteenAG/WidescreenFixesPack/blob/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix/Window.ixx)，请求窗口化 D3D 设备并铺满显示器无边框窗口）。

本次改动仅修改配置 offset **330** 的单个字节（`0` → `2`），FPS、分辨率、失焦暂停、注释与换行均原样保留；未新增游戏指令修改，也未禁用高清层或汉化模块：

| 配置文件 | SHA-256 |
|---|---|
| 上游输入原配置（保留不变） | `a05007595a84708d4973785e5ef690f6d95901484af3542c00045d2f5f49c826` |
| 004 无边框输出配置 | `61bf3e1c037a57661d7df2273a58cd6ac62529bbdfd9bf5fff642e890ce5f48b` |

`tools/fusionfix_config.py` 实现字节保留转换，打包器固定校验前后 SHA-256 并将 `fusionfix_config` 写入 `package.json`（004 起清单缺少该字段会拒绝验证，001–003 历史清单保持兼容）。

## 因果边界与验证

独占全屏与失焦切换是优先排查假设，另两条待排查路线为高清纹理／D3D9 共享路径和本地化字体生命周期；空纹理槽的具体成因尚未最终确证。

004 阶段通过 94 项合成测试与配置副本回滚（后续手动测试反馈确认 004 成功进入主菜单并显示部分中文与短 PDA，详见[字体、术语与标点基线](FONT_AND_EDITORIAL.md)）。当时 003 作为对照保留，002 在 004 校验通过后按两版保留策略删除。

## 可复现配置验证

```powershell
python -X utf8 tools/verify_window_mode.py prepare --source FusionFix/scripts/SecondSight.FusionFix.cfg --out build/window-004
python -X utf8 tools/verify_window_mode.py evidence --out build/window-004
```

`prepare` 要求全新目录。基线探针报告 `WindowMode=0`（退出 2），修改配置报告 `WindowMode=2`（退出 0）；Git Bash 执行 `ROLLBACK.sh` 仅将 `ROLLBACK_TEST.cfg` 恢复原字节（退出 0），源配置与交付配置不受影响。
