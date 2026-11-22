# 技术说明

> 新增研究记录按[研究与格式规范](docs/RESEARCH_STANDARD.md)组织；本页既有技术事实、版本身份、置信度及历史结果保留。规范迁移不提升现有验证层级。

> 当前候选为 [013](docs/DISPLAY_013.md)，本地保留 012/013。SLP3、64 像素字格和 2048 图集由现有构建器提供；此次规范更新只合并规范与工具适配，不重建游戏模块。早期测试计数只对应其原候选，当前离线检查见[基准更新记录](docs/BASELINE_REFRESH_20261122.md)。

## 当前路线

当前范围见[全量文本记录](docs/FULL_LOCALIZATION.md)，消费与容量证据见[全量容量研究](docs/research/FULL_TEXT_CAPACITY.md)。已汇总 5,957 条 BS、PDA 68 页共 447 段；思源黑体当前需 1,958 字形，012/013 采用六张 2048×2048 图集。载入提示由独立 locale 配置生成，当前资源集合为六张字体图集加一张 UI 位图。

保留原版 FusionFix，以同一 Ultimate ASI Loader 加载独立 `SecondSight.Localization.asi`；语言数据与通用本地化实现分离。全量内容与运行时整合按完整包组织：先完成全部汉化、文字校对和离线检查，再生成完整包，不把中间样本实测作为继续开发的前置条件。

006 历史整合已有144项Python测试、真实/合成包宿主、两次构建逐字节复现及BS/PDA回滚通过，006完整副本5414文件校验通过。14条旧字符串与两个条件提示的有界核查未发现新的活跃文本遗漏，仍保留明确延迟/防御性处理边界；旧暂停/Controls未接入当前已识别PC路径。004/005 是历史检查点，不能用其离线结果代替完整候选的验收。若确证共享入口存在不可消除的冲突，再考虑小型上游集成，不预先分叉并维护整套 FusionFix。

以下“已验证”仅指指定文件的静态或离线结果。游戏显示、布局和共存需要手动验收；自动化不启动游戏。

## 固定基线

| 文件 | 版本/身份 | SHA-256 |
|---|---|---|
| `secondsight.EXE` | GOG PC、x86、5,484,544 字节、`0,10,0,0` | `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda` |
| 原安装 `dinput8.dll` | GOG Input wrapper `1.0.0.5195` | `6c059a19692ac72a8b11b4972f67d1afc6765092181a8bacf539345a08abe65e` |
| `SecondSight.FusionFix.asi` | `13.11.2026.1802-7bce79f` | `939d0bbc6dacca73b4323fa018ba11d04a87dde5073e795b5914db85d6158430` |
| FusionFix 提供的 `dinput8.dll` | Ultimate ASI Loader `10.0.2` | `63b465dbc1bf9c5ab4e33c3ccad099d9edb702f2c51587ac8d4f196497396437` |

对应 FusionFix [源码提交 `7bce79ffaeee61f95db59a68b35a150cd8644223`](https://github.com/ThirteenAG/WidescreenFixesPack/tree/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix)。兼容记录使用这个基线，不以更新的 HEAD 代替已核对版本。任何补丁必须先验证输入身份和预期原字节。

## 资源与文本

已检查 258 个 P4CK 封包、24,930 个目录条目、15,083 个不同成员名。主文本 `data/strsspxe.bs` 在两个 arcade 封包内逐字节相同，包含 6,526 个 ID。6,425 个非空 ID 中有 5,484 个不同非空字符串；约 36,738 个英文词元只是初始规模参考，包含调试、未使用和其他平台遗留内容。

PDA 使用独立的 `data/pdaps_[aefgis].raw` 资源，每个后缀在 17 个剧情包重复；a/e 内容相同。PDA 与主文本可能重叠，不能直接叠加工作量。具体结构与已知边界见[文件格式](docs/FILE_FORMATS.md)。

已验证的资源探针只更改英文 ID 850，保留其他 ID 和成员，并在另一副本上恢复原字节。这不证明重建包已经由游戏成功加载。

## 当前全量实现

- `poc.json` 合并菜单、四份主文本分段和 PDA 目录；源文绑定、原文 hash、控制码及保留机器值逐条验证。6,526 个 BS 槽全部分类，569 个原样保留项不计入译文。
- BS 采用直接指针替换与受消费者约束的延迟绑定；14 条未定位旧文本及五段组合终端不直接改原 BS 指针。PDA 在解析/重定位后替换 447 个字段，不安装完整重建 RAW。
- 六页均为每页 32×32 格；012 起使用 64 px 字格和 2048×2048 图集；七处分页/行列运算先核对原字节，UV 仍按真实纹理尺寸归一化。总 6,144 格，排除 178/184 后可用 6,142 格。
- 长正文使用 token-aware 可写 wrap，输入 4,095、输出 8,190 字节；纸张路径另加每行 250 编码字节帽。1,023 字节终端、255 字节 UI、动态键名和 HUD 的后置拷贝仍分别约束，不全局放宽。
- `ui-textures.json` 与 `assets/ui-texture-contracts.json` 管理载入提示：思源黑体生成 256×64 DXT3，源镜像/身份验证后通过既有资源读取接入，不改原 PAK、高清 DDS 或第三方二进制。
- `exe-texts.json` 管理快速滚动、按钮不可用；SLP2 引入两项源绑定记录，当前 SLP3 保留该契约并加入英美源别名。核对 `0x4B6DD0` / `0x576A14` 完整 push 后仅改指针立即数，译文内存由模块持有，各限 64 编码字节，不新增函数钩子。消费者/容量已证，PC 实际触发可达性仍未完全闭合。
- 最新静态整合检查将两处 push 纳入，共 12 个代码跨度与固定 FusionFix 的 27 个 pattern 写点包络核对无重叠；这不替代加载顺序或实机共存验收。
- PC 启动版权页直接绘制 `legal_english512` DDS；BS313/314 的翻译不驱动该页。版权说明和标志原图保持原样，不将其计算为文字表的可见中文。

原字节、地址、调用者、复现及边界见[全量容量研究](docs/research/FULL_TEXT_CAPACITY.md)；格式见[文件格式](docs/FILE_FORMATS.md)。这些是静态/离线结论，不是运行时或通关验收。

## 初始 PoC 实现（001–004 历史）

- `tools/build_locale.py` 读取 `locales/<locale>/poc.json`，校验固定 EXE/BS/PDA 及逐条原文，生成 SLP1 语言包。当时中文样本为 32 条 BS（21 条菜单、11 条剧情候选）和同一 PDA 任务页的 4 条文本。
- BS 在加载后改写选定条目指针；PDA 在解析/重定位后改写所选字段指针。译文内存由模块持有，原 EXE、PAK 不改写；不依赖只拦截底层文件读取而可能漏掉的 PDA 缓存路径。
- 从固定 Noto 字体生成 6 张 256×256 DXT3 DDS，模块按资源名提供大小和读取。图集沿用 16×16 网格，逐字检查字体覆盖和单元边界。
- 原逗号识别点改为 `0x1F`；每个可见译文字符使用四位十进制编号，数字也编码，避免原解析器贪婪读取相邻数字。构建器与运行时同时校验编号范围；字集分配跳过原引擎特殊编号 178、184，六页内共 1,534 个候选字位。BS 编码后上限 255 字节，PDA 上限 450 字节。
- 宽度路径、字符计数和子串边界同时适配；字体描述符加载标志、资源名和模式初始化一起处理。上述代码存在不等于布局已通过。
- 模块先验证宿主 EXE 的基址/hash，再解析语言包；所有目标位置先核对预期原字节，再写入。冲突时拒绝安装，不覆盖未知钩子。
- `DllMain` 不安装钩子；初始化由 `InitializeASI` 触发。离线宿主仅检查数据、边界、自有内存恢复和错误宿主拒绝，不执行游戏地址。

工具命令见[构建说明](BUILDING.md)，SLP1 结构见[文件格式](docs/FILE_FORMATS.md)，静态字形研究见[字形路径证据](docs/research/GLYPH_RENDERER.md)。

## 字形路径

### 已验证的静态事实

- 普通绘制路径主要使用单字节字符查表；Windows 宽字符 API 导入不是正文支持 Unicode 的证据。
- 现有特殊路径读取“逗号 + 十进制字形编号”，同时存在绘制和宽度计算分支。
- 字形编号高位选择页面、低位选择 16×16 网格；EXE 声明 `jpnfont1`～`jpnfont6`。
- 初始扫描的全部封包成员中没有找到这些日文字库。常规 impact/book/booklight 字体是 DXT3 DDS；加载器会把 `.raw` 字体名转换为 `.dds`。
- 已观察到日文字体记录在初始化加载条件下跳过，找到的初始化调用将特殊模式设为零。

### 当前容量与验收项

1,536 格是原版及初始 PoC 布局，不是当前限制。全量实现已通过七处指令契约扩展为 6,144 格、6,142 可用字位，并覆盖源绑定控制码、模板和长文；字宽、行高、换行、截断和不同消费者的实际画面仍须实机验收。不要仅将 DDS 尺寸变大而省略分页/行列运算适配。

若 PC 分支不完整，再引入独立解码与字形查找。字形生成和编码映射应来自所选语言数据，不能让通用工具依赖手工填入的中文表。

## FusionFix 共存边界

- `TextLanguage` 控制 FusionFix 设置界面，不能把它作为游戏正文汉化开关。
- FusionFix 的开发者覆盖层字体不等于 BS/PDA 中文字库。
- 基线 EXE 的 `0x612BC0`、`0x613330` 被 FusionFix 用于文字/HUD 坐标调整；当前模块不改这两个入口，改用加载/解析调用点与下层字形路径。其他共享状态和时序仍须实测，不把地址避让当作共存通过。
- 观察到 `InitializeASI`、`AsiSettings_GetApi` 导出，但尚未确认稳定的外部游戏本地化 API。
- UAL 整文件重定向不等于 P4CK 内部成员替换。真实加载路径、包优先级和重定向命中仍需分别验证。
- 如模块持有 D3D9 纹理，还需验证设备重置、关卡切换和资源释放。
- 原安装与 FusionFix 的 `dinput8.dll` 不是同一文件；测试包必须备份、记录并可恢复原加载器，不能把两个同名 DLL 当成并排加载。

本地 ReMade 高清模组，已完成[离线兼容评估](docs/REMASTERED_COMPATIBILITY_2026-11-17.md)。它使用 D3DX PNG 内容 hash 替换纹理，附带同名 dinput8 代理并共享 D3D9 钩子；打包保留为可选外部输入，完整候选默认启用高清层；UAL 分离布局及三方长期共存仍待实机验收。PoC 001 未加入该模组，002 起采用下述布局。

## PoC 001 离线结果（历史）

- 49 项合成单元测试、MSVC x86 构建和自有离线宿主通过。
- 语言包含 32 条 BS、4 条 PDA、92 个字形和 6 张 DDS；不是全量翻译。
- PoC 001 的 299 个清单文件校验通过；构建前后原安装 305 个文件 hash 不变。
- PDA 四字段的基线、修改和另一副本回滚均退出 0；证据在 `build/poc-verification-20261117/VERIFICATION.txt`。
- 该检查点未启动游戏。字体实际显示、三类场景和 FusionFix 共存仍待手动验收。

## 证据与继续条件

- [初始评估](docs/ASSESSMENT_2026-11-17.md)保留资源统计、静态地址与 FusionFix 分析背景。
- `tools/assess_resources.py` 与 `tests/test_assess_resources.py` 提供资源解析、隔离修改和合成测试。
- 本地 `build/assessment-20261117/` 保存输入 hash、反汇编摘录和基线/修改/回滚日志，不提交完整资产。
- 初始深层反编译 provider 因 JDK 配置未运行；相关静态证据来自 pefile/Capstone，没有 Ghidra 验证结果。

上述为最初PoC阶段安排。004的手动测试反馈确认部分菜单/PDA可见；后续测试集中在全量内容完成后，全量翻译和离线整合不以005实测作为继续生产的前提。实际画面、时序与通关QA留到完整包完成后手动进行。

## PoC 002：dsound 分离加载器

已验证的文件状态：ReMade 的 `dinput8.dll` 保持原字节，FusionFix 自带 UAL 10.0.2 改名复制为 `dsound.dll`；当时两份 ASI 在 `scripts/` 中，5,110 张 DDS 独立复制；003 起另加入 Compatibility，当前布局另含默认加载、可停用的 GameplayTweaks，共四份 ASI。原 EXE 保持 SHA-256 和 PE Characteristics `0x010E`，未修改 LAA。构建器固定核对 HD 全输入 inventory digest `2ee7e2b39b9e56f3c55ab396157775f18bb5adbd411aab983a654d235281da5a`，不依赖本地评估缓存才能重建。

静态依据：原 EXE 导入 DSOUND 的 ordinal 2、11，系统 32 位 DLL 分别对应 `DirectSoundEnumerateA`、`DirectSoundCreate8`。UAL v10.0.2 的 [安装说明](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/readme.md#installation)支持 `dsound.dll`；[proxy.cpp](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/source/loader/proxy/proxy.cpp) 的 `OrdinalEntries` 按系统代理库名称和导出名适配序号，[exports.inl](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/source/loader/proxy/exports.inl)包含所需 DirectSound 转发项。不能只拿 UAL 原始 PE 导出表的 ordinal 2/11 直接判定不兼容。

未选 `d3d9.dll`：游戏相关静态路径使用 `GetSystemDirectoryA` 拼接 `\d3d9.dll`，根目录同名代理并非可靠入口。该检查点没有通过加载第三方 DLL 或启动游戏验证这些路线。

`dsound.ini` 采用 `[GlobalSets] LoadPlugins=1 / DontLoadFromDllMain=1 / DebugLog=1`，诊断日志为 `dsound.log`。改名解决的是文件名冲突，不是 D3D9 钩子顺序、中文字库或高清缓存生命周期已经兼容。三合一实机、8K 内存占用和音频输入功能均待手动验收。独立回滚夹具证明高清 DLL 可禁用且两份 ASI 保持字节不变，不宣称原游戏行为已经恢复。

## PoC 003：GOG/FusionFix 启动契约

测试者提供的 001/002 转储均在 FusionFix 的空 pattern 向量处读取地址 0，尚未加载本地化 ASI。四处 GOG 跳板造成上游直接签名不匹配。003 使用先加载的独立兼容模块，核对固定输入并仅在用户启动的进程内提供 22 字节指令契约，Overlay 使用私有持久 float；磁盘 EXE/FusionFix 不变。该历史检查点 84 项合成测试和原生宿主通过，27 条直接签名从 4 项缺失变为全部唯一；后来测试者提供的日志证实三个模块加载，但 003 仍在另一处纹理路径退出。详见[启动兼容记录](docs/STARTUP_COMPATIBILITY.md)。

## PoC 004：默认无边框，二进制不变

测试者提供的 003 日志确认 Compatibility、FusionFix、本地化按序初始化，并完成 6 次字体读取与 32 条 BS 替换；随后原 EXE 的 RVA `0x135FC` 在纹理槽 0 对象为空时读取地址 0。失焦、空槽与各模组的因果关系尚未确证。004 只将输出配置 `MAIN.WindowMode` 从 0 改为 2（offset 330 一个字节），不增加游戏指令修改；构建器验证输入/输出 hash 并记录覆盖字段。配置回滚在独立副本完成；后续手动测试反馈确认已进入菜单并看到部分中文及短 PDA，但不证明所有失焦、生命周期问题均消失，详见[004 技术记录](docs/STARTUP_004.md)与[已知问题](docs/KNOWN_ISSUES.md)。

## 004 可见反馈及编辑规则

手动测试反馈确认部分中文菜单与 p055 短任务页可见；日志记录 PDA 4/4 替换。截图中的英文简介定位为 p002，未包含在此前四条样本中。当时的编辑检查点将字体选择、标点规则与术语独立放入各 locale，思源黑体生成链与无末尾句号规则通过离线检查；当时未增加运行时指令改动。后续 005 及全量适配已新增调用点和图集契约，不能沿用“无新运行时改动”描述当前源码。详见[字体和编辑基线](docs/FONT_AND_EDITORIAL.md)。

当前全量生产与交付门槛见[全量文本记录](docs/FULL_LOCALIZATION.md)。

## 007 字库切页与源文身份

普通文字回调0x610E60跨整句累积顶点，而0x40FC20绑定新页不会提交旧顶点，最后一次提交会将旧顶点错误采样到最后一张页。截图错字正好相差1024个字位，原生指令回放可逐字重现。007在普通Begin/End和中文/Latin绑定四处守卫接入：换页先提交旧批次，再绑定新纹理，下一可见字按剩余计数开启批次；保持原计数、六顶点提交规则、阴影即时路径与FusionFix入口。录像/记录批次模式不应用此普通批次策略。详见[原生批次研究](docs/research/TEXT_BATCH_007.md)。

SLP3从已固定完整身份的英／美BS提取73条精确源文别名，共用原译文；71条直接漏绑和两条延迟变体均覆盖。源语言差异属于数据契约，通用运行时不硬编码中文或区域名。原EXE/PAK、FusionFix与高清输入不改写。

## 008 语音事件字幕

新增独立状态与绘制路径，不通过修改原生对白 display bit 强开字幕。ABI、三处原字节、生命周期、私有字体作用域、原生回放与否定的脚本序列假设集中在[新增字幕研究](docs/research/GAMEPLAY_CAPTIONS.md)。高分辨率过场仍使用[首轮字号作用域](docs/research/SUBTITLE_008.md)；008 阶段交付身份见[008记录](docs/CAPTION_PACKAGE_008.md)，当前候选见[013记录](docs/DISPLAY_013.md)。
