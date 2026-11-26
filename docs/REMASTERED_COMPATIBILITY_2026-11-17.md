# ReMade 高清材质包兼容性评估（2026-11-17）

日期：2026-11-17 · 输入：本地提供的 `ReMade With Second Sight Remastered Textures/`。本评估全程仅读取文件、解码图片与静态分析 DLL，未启动游戏、执行 DLL 或改动原安装与 PoC 001。

## 评估结论

**具备进一步联调的价值，但高清层宜作为可选项，不应直接覆盖现有测试包，也不作为汉化的基础依赖。**

该模组并非简单的 PAK 贴图覆盖，而是 **ReMade D3D9 运行时纹理拦截器 + 按内容 hash 命名的 DDS 集合**。它与 BS/PDA 译文没有文件冲突，但在代理 DLL、D3D9 钩子、字库纹理拦截与缓存生命周期上存在需要实机验证的交叉点。

| 评估项 | 结论 | 证据层级 |
|---|---|---|
| 文件完整性 | 5,110 张 DDS 结构、mipmap 载荷长度与 Pillow 像素解码全部通过 | 离线已验证 |
| 直接覆盖安装 | 会替换当前 UAL `dinput8.dll`，本地 ReMade 未发现 ASI 扫描器 | 文件身份 + 静态分析 |
| 与中文文本数据 | 包内不含 EXE、PAK、BS 或 PDA RAW 替换 | 完整目录清点 |
| 与中文字库 | 按纹理内容识别，独立资源名不自动隔离，仍需实测 | 静态机制 + 待验收 |
| 与 FusionFix | 同时挂钩 Direct3D 创建、Present、Reset 与输入／光标路径 | 静态交叉点，待实测 |
| 体积与稳定性 | 含 108 张 8K 材质且替换缓存长期驻留，需重点排查 | 文件事实 + 静态风险 |

## 1. 本地输入身份

| 项目 | 实测值 |
|---|---|
| 文件数 | 5,111（1 个 DLL + 5,110 个 DDS） |
| 总大小 | 8,266,671,416 字节（约 7.70 GiB） |
| DLL 身份 | x86，620,544 字节，仅导出 `DirectInput8Create` |
| DLL SHA-256 | `8aa884f7a6f4a4fa5294f457c0480149dc684479c9adbd8617c14c539d47f947` |
| DLL 版本资源 | 无 `RT_VERSION`，REA 仅发现一个 manifest 资源 |
| DDS 格式 | 4,993 个 DXT5，117 个 DXT1 |
| DDS 命名 | 全部符合 `Remaster_Textures/tex_XXXXXXXX.dds` |
| 完整性 | 5,110 张全部解码通过，mipmap 长度吻合，零尾随字节 |
| 唯一内容数 | 4,968 份不同 SHA-256（相同内容的不同 hash 文件名不自动删除） |
| 清单摘要 | `2ee7e2b39b9e56f3c55ab396157775f18bb5adbd411aab983a654d235281da5a` |

REA 静态证据 ID：`ev_20cb533200bc0926de7395cc3a2f0b75d2cbaa31ff45d80f328f6f511c1b26a9`。导入表依赖 `d3dx9_43.dll`（本机 SysWOW64 版本 `9.29.952.3111`）与 `XINPUT1_3.dll`（`9.18.944.0000`）。上游网页版本与本地二进制的缓存差异见[上游资料记录](research/REMASTERED_UPSTREAM.md)，本文二进制结论仅绑定上述 SHA-256。

## 2. 加载器冲突与候选布局

PoC 001 根目录的 `dinput8.dll` 为 UAL 10.0.2（SHA-256 `63b465dbc1bf9c5ab4e33c3ccad099d9edb702f2c51587ac8d4f196497396437`），负责加载 FusionFix 与汉化 ASI；直接用 ReMade 的同名 DLL 覆盖会破坏现有加载链。

当时拟议的候选布局优先保留 UAL（参考 [UAL v10.0.2 官方说明](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/readme.md)的 `dinput8Hooked.dll` 链载，或将其副本改为独立 ASI）：

```text
game/
  dinput8.dll                   # 保留 UAL
  dinput8Hooked.dll             # 候选：ReMade 副本
  Remaster_Textures/            # 本地高清材质目录
  scripts/
    SecondSight.FusionFix.asi
    SecondSight.Localization.asi
```

ReMade 按当前工作目录的相对路径查找 `Remaster_Textures/`，而非 DLL 所在目录，因此启动时必须保证工作目录正确；其初始化还会申请工具控制台窗口。

## 3. 与中文界面和字库的关系

该包不改写 BS/PDA/EXE，但 ReMade 会拦截 Stage 0 的 2D 纹理，且未按路径排除 `textures/localization/` 或 render-target 纹理。

其纹理键计算方式为：**先由 D3DX 将纹理序列化为 PNG，再对整个 PNG 缓冲区做 32 位 FNV-1a**（初值 `0x811C9DC5`，乘数 `0x01000193`），而非原始 DDS 的 CRC32 或路径 hash。因此原始 DDS hash 与 Pillow 输出的 PNG 都不能替代 D3DX 实际序列化结果，中文字库与高清包的零冲突仍需实机截图验证。详细静态分析见[本地 DLL 静态研究](research/REMASTERED_LOADER.md)。

## 4. 8K 资源与 32 位内存边界

108 张 `8192×8192` 资源合计 **5,905,595,616 字节（约 5.50 GiB），占总包体积的 71.44%**（84 张 DXT1、24 张 DXT5）；单张完整 mip 链压缩载荷约 42.67 MiB / 85.33 MiB，顶层解压 RGBA 达 256 MiB。抽样查看前 8 张 8K 图时发现多张带黑边的整帧画面与大面积透明图，其具体用途尚待与原资源核对。

原版 GOG EXE 的 PE `Characteristics=0x010E`（未启用 `LARGE_ADDRESS_AWARE`），32 位进程默认用户态地址空间上限为 2 GB（参见[微软内存限制文档](https://learn.microsoft.com/en-us/windows/win32/memory/memory-limits-for-windows-releases)）。静态分析还显示“原纹理指针 → 替换纹理”映射与已处理集合在 `Reset` 时不清空，仅在覆盖层 `Reload All Replacements` 路径显式释放，存在跨场景累积与指针复用风险（待实机观察）。评估未应用 4GB/LAA 补丁，以免破坏 EXE SHA-256 校验。

## 5. 复现命令与后续整合记录

```powershell
python -X utf8 tools/assess_texture_pack.py --pack-root 'ReMade With Second Sight Remastered Textures' --out build/remastered-assessment-local --decode
python -X utf8 -m unittest discover -s tests -v
```

离线输出：`TEXTURE PACK PASS: files=5111; DDS=5110; bytes=8266671416; decoded=True; errors=0; no game launched`，当时 56 项合成测试通过。完整清单与静态摘录保存在本地 `build/remastered-assessment-20261117/`；本地 DLL 静态热键为 `Insert`（覆盖层）与 `Home`（替换开关），作者在[说明页](https://www.nexusmods.com/secondsight/mods/2?tab=description)提示频繁切换可能崩溃。

> [!NOTE]
> **后续整合更新**：自 PoC 002 起实际采用了 **`dsound.dll` 分离加载方案**——ReMade 保持 `dinput8.dll`，UAL 10.0.2 改名复制为 `dsound.dll`。上文“尚未安装”仅保留为评估当日快照；当前三合一测试包的操作、隔离材质与保留规则见[完整三合一测试包说明](INTEGRATED_TESTING.md)。
