# ReMade 高清材质包：上游资料与加载机制核查（2026-11-17）

核查日期：2026-11-17。本记录仅核查作者公开页面与 Ultimate ASI Loader 官方说明，未启动游戏、加载模组 DLL 或修改本地文件；页面版本号与缓存状态均以核查当日为准。

## 1. 上游项目与版本差异

- **Nexus 页面**：Tobit2o-Tobsick 发布的 [Second Sight Remastered Mod（Nexus mods/2）](https://www.nexusmods.com/secondsight/mods/2?tab=description)（非同作者另一个 ReShade 预设）。核查当日页面标题为 V1.2，版本字段 **1.2.1**（更新于 2026-11-01，[更新日志](https://www.nexusmods.com/secondsight/mods/2?tab=logs)与[评论页](https://www.nexusmods.com/secondsight/mods/2?tab=posts)一致），作者说明宣称修复部分崩溃并覆盖约 97% 材质。
- **文件页缓存差异**：[文件下载页](https://www.nexusmods.com/secondsight/mods/2?tab=files) 缓存仍显示 2026-08-09 的 v1（3.1 GB）及独立 DLL 0.1.0（606 KB）。因此目录名或文件大小均不能替代本地二进制 SHA-256 身份记录。
- **itch.io 镜像说明**：[itch.io 项目页](https://benedictbutnotpapst.itch.io/second-sight-remastered-mod-v10)（缓存标题 V1.0）说明 ReMade 为 D3D9 运行时纹理提取与替换器，并将完整材质下载指回 Nexus。

## 2. 作者说明边界

作者明确将其描述为 **D3D9 运行时纹理替换器 + 材质目录**（非重打 PAK），并提示频繁开关纹理替换可能触发崩溃（ImageMagick 等仅为作者制作材质工具，玩家无需安装）。在当日可见的 Nexus 说明、评论、日志与 itch 页面中，未见以下承诺或资料：

- 与 Second Sight FusionFix 特定版本的共存保证；
- ReMade 自身扫描／加载 `.asi` 插件的能力；
- 将其 DLL 改名为 `.asi` 即可正常初始化的说明；
- 对 UAL `dinput8Hooked.dll` 链载布局的官方支持；
- ReMade 原生 DLL 的公开源码仓库。

## 3. UAL 10.0.2 官方加载机制参考

[Ultimate ASI Loader v10.0.2 官方 README](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/readme.md) 记载了两种通用机制：通过 `<dllname>Hooked.dll`（如 `dinput8Hooked.dll`）链载原代理 DLL，以及从根目录或 `scripts`/`plugins`/`update` 加载 `.asi` 并调用 `InitializeASI`。

当日曾拟定以 UAL 保留 `dinput8.dll`、ReMade 置为 `dinput8Hooked.dll` 的候选布局：

```text
游戏目录/
  dinput8.dll                   # UAL 10.0.2
  dinput8Hooked.dll             # 候选：ReMade DLL 副本
  Remaster_Textures/            # 本地高清材质
  scripts/
    SecondSight.FusionFix.asi
    SecondSight.Localization.asi
```

（后续 PoC 002 起实际采用了更直接的 `dsound.dll` 分离方案：ReMade 保留 `dinput8.dll`，UAL 改名复制为 `dsound.dll`，详见[技术说明](../../TECHNICAL.md)。）

## 4. 分发边界

作者页面对重新上传、修改、资产使用与衍生作品列出了独立许可限制，因此本项目始终坚持**由玩家自行准备高清材质包，仓库仅提交兼容工具、清单摘要与文档**，不随源码或 Release 再分发第三方 DLL 与 DDS 材质。
