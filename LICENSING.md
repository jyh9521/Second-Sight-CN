# 许可与分发边界

> [!NOTE]
> 组件清单与归属记录规范见[许可清单规范](docs/LICENSING_STANDARD.md)；本页及对应正式许可证文件继续决定实际授权与署名边界，规范迁移不更换许可。

本项目仅提供独立编写的本地化工具、技术文档与原创译文，不拥有《Second Sight》原作或任何第三方修复／材质项目的版权。

## 项目自有内容

| 内容 | 许可 |
|---|---|
| 本项目原创代码、脚本与工程文档 | [MIT](LICENSE) |
| 本项目原创译文 | [CC BY-SA 4.0](LICENSE-translations.md) |
| 游戏原文、原始资源及第三方内容 | 归各自权利人所有，适用原许可，不因进入本项目而改用上述许可 |

本页不替代许可证正文。版权与署名以对应文件为准，请勿删除来源说明、许可文件或修改记录。

## 原版游戏文件

原版游戏由使用者自行提供。完整 EXE、PAK、音频、视频、贴图、字体及其完整修改副本均不提交到 Git，也不随测试包或 Release 公开发布。

本地 `build/` 目录仅用于存放用户文件的隔离副本与验证证据，被 `.gitignore` 忽略并不意味着其中的内容可以公开发布。发行应优先分发原创模块、构建器、结构化译文及必要差分，并在打包时再次核对是否混入原始资产。

测试夹具均采用合成数据，不从原版封包截取完整资源充当测试素材；源码仓库也不上传完整提取的英文文本池。

## FusionFix 与 Ultimate ASI Loader

本地提供的 `FusionFix/` 属于外部依赖目录，不纳入本项目自有代码或翻译许可。源码参考以[固定上游提交](https://github.com/ThirteenAG/WidescreenFixesPack/tree/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix)为准。

初始核查发现：上游仓库根 `license` 文件为 GPLv3，而本地二进制版本资源中的许可字段写为 MIT。两者存在差异，不能仅凭 DLL 元数据将整套上游代码视为 MIT。若后续复制、修改或分发上游内容，须先核对具体文件的适用许可，保留来源与修改记录，并按对应条件组织发布。

当前工程路线采用独立本地化模块，阅读上游源码不等于复用其实现；实际依赖或引入的第三方代码均需单独登记。

## 字体与其他模组

### 历史基线字体（004 及此前 PoC）

004 及更早的 PoC 使用 **Noto Sans CJK SC Regular 2.004**，字体元数据版权为 `© 2014-2021 Adobe (http://www.adobe.com/).`，商标通知为 `Noto is a trademark of Google Inc.`。来源为 [notofonts/noto-cjk 固定提交](https://github.com/notofonts/noto-cjk/tree/f8d157532fbfaeda587e826d4cd5b21a49186f7c/Sans)，采用 [SIL Open Font License 1.1](https://github.com/notofonts/noto-cjk/blob/f8d157532fbfaeda587e826d4cd5b21a49186f7c/Sans/LICENSE)。

| 输入项 | 固定值 |
|---|---|
| 提交 | `f8d157532fbfaeda587e826d4cd5b21a49186f7c` |
| 文件 | `Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf` |
| 字体 SHA-256 | `2c76254f6fc379fddfce0a7e84fb5385bb135d3e399294f6eeb6680d0365b74b` |
| `Sans/LICENSE` SHA-256 | `6a73f9541c2de74158c0e7cf6b0a58ef774f5a780bf191f2d7ec9cc53efe2bf2` |

构建器首次从固定提交下载字体与许可证，后续复用本地缓存并每次校验 SHA-256。基于字体生成的图集继续适用对应字体许可，不改标为项目 MIT 内容。语言包输出保留 `OFL.txt`，使用图集的测试包同时随附 `FONT-NOTICE.txt`（由各 locale 的 `font.json` 自动生成）与 `OFL.txt`。完整字体缓存保存在忽略目录 `build/dependencies/`，不依赖 Windows 本机字体。更换字体或扩展字库前，须重新核对来源、版本、字符覆盖、许可与署名要求。

### 当前中文基线字体（思源黑体）

当前中文配置采用 [Source Han Sans SC Regular 2.005](https://github.com/adobe-fonts/source-han-sans/tree/6c709ca72d3d7c46ab42ebecc1a26e7d69595a37)，适用该提交的 [SIL OFL 1.1](https://github.com/adobe-fonts/source-han-sans/blob/6c709ca72d3d7c46ab42ebecc1a26e7d69595a37/LICENSE.txt)。版权声明为 `Copyright 2014-2025 Adobe`，保留字体名 `Source`。字体与许可的固定校验值见 `locales/zh-CN/font.json`；构建输出保留原许可证与由配置生成的通知文件，不再沿用旧 Noto 商标说明。项目未修改上游字体二进制，仅生成所需字形的纹理子集，也不提交完整原字体文件。004 仍保留旧字体用于对照，更新记录见[字体、术语与标点基线](docs/FONT_AND_EDITORIAL.md)。

### ReMade 高清材质包

ReMade 模组由使用者自行提供。自 PoC 002 起，打包器将本机已有的游戏、FusionFix 与 ReMade 复制到仅供本地测试的隔离目录，这不属于公开分发包。工具兼容第三方模组不等于获得其再分发授权。GitHub 仅提交集成工具、测试与文档，不上传完整游戏、模组 DLL 或高清材质；公开发行前须单独核对所有第三方许可。

## 发布前检查清单

- 每个第三方依赖均已登记版本、来源、许可与必要声明。
- 原创代码与原创译文分别标注许可，未用项目许可覆盖原作内容。
- 发布包内不含原版或完整重建的游戏文件、提取资源、私人路径／日志或凭据。
- 字体与依赖的再分发条件已逐项核对，仅发布有权分发的部分。
- 构建清单、输入身份、回滚方式与验证状态与发布内容一致。

## 启动兼容模块

`src/startup_compat.*` 是本项目独立编写、语言无关的适配代码，不修改或复制 FusionFix 实现。`assets/fusionfix-startup-contracts.json` 仅保存来自固定上游源码的机械字节签名与位置，来源提交及用途均记录在文件内，不视为本项目原创逆向成果。上游源码、作者 ThirteenAG／贡献者与许可边界见上文 FusionFix 小节。完整原游戏、FusionFix、ReMade 与崩溃转储均只保留本地，公开提交仅含原创适配器、机械契约、合成测试与说明。

## 采用的工程基准

工程采用汉化基准 Revision 2.1 文档与参考 Python 检查器，来源文件与 SHA-256 见 [localization-baseline.json](assets/localization-baseline.json)。源许可为 MIT（`Copyright (c) 2026 jyh9521`），与仓库现有 MIT 署名一致并保留原许可证。项目适配修改与未采用模板见[历史采用记录](docs/BASELINE_ADOPTION.md)。基准采用不改变游戏、字体、模组或译文各自的许可。
