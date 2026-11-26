# 技术说明

> [!NOTE]
> 新增研究记录按[研究与格式规范](docs/RESEARCH_STANDARD.md)整理；本页保留既有的技术事实、版本身份、置信度与历史验证结果。规范迁移本身不提升现有验证层级。
>
> 当前候选为 [013](docs/DISPLAY_013.md)，本地保留 012／013。SLP3、64 px 字格与 2048×2048 图集均由现有构建器生成；最近一次基准更新仅合并规范与工具适配，未重建游戏模块。早期测试计数仅对应其原候选，当前离线检查见[基准合并记录](docs/BASELINE_REFRESH_20261122.md)。

## 当前路线

当前文本范围见[全量文本记录](docs/FULL_LOCALIZATION.md)，消费与容量证据见[全量文本容量与消费边界](docs/research/FULL_TEXT_CAPACITY.md)。目前汇总 5,957 条 BS、PDA 68 页共 447 段；思源黑体字库当前包含 1,958 个字形，012／013 采用六张 2048×2048 图集。载入提示由独立 locale 配置生成，整套资源为六张字体图集加一张 UI 位图。

工程路线采用“保留原版 FusionFix + 同一 Ultimate ASI Loader 加载独立 `SecondSight.Localization.asi`”，语言数据与通用本地化代码保持分离。全量内容与运行时整合按完整包组织：先完成全量翻译、文字校对与离线检查，再生成完整包进行手动验收，不以中间样本实测作为继续开发的前提。

历史整合 006 检查点已通过 144 项 Python 测试、真实／合成包宿主、两次构建逐字节复现、BS/PDA 回滚及 5,414 文件校验。14 条旧字符串与两条条件提示的有界核查未发现新的活跃文本遗漏，仍保留明确的延迟／防御性处理边界；旧暂停／Controls 界面未接入当前已识别的 PC 路径。004／005 仅作历史检查点，不能用其离线结果代替完整候选验收。若后续确证共享入口存在不可消除的冲突，再考虑小型上游集成，不预先分叉维护整套 FusionFix。

下文中的“已验证”均指对应文件的静态分析或离线校验结果。实际显示、排版与模组共存仍需手动验收，自动化不启动游戏。

## 固定基线

| 文件 | 版本 / 身份 | SHA-256 |
|---|---|---|
| `secondsight.EXE` | GOG PC、x86、5,484,544 字节、`0,10,0,0` | `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda` |
| 原安装 `dinput8.dll` | GOG Input wrapper `1.0.0.5195` | `6c059a19692ac72a8b11b4972f67d1afc6765092181a8bacf539345a08abe65e` |
| `SecondSight.FusionFix.asi` | `13.11.2026.1802-7bce79f` | `939d0bbc6dacca73b4323fa018ba11d04a87dde5073e795b5914db85d6158430` |
| FusionFix 提供的 `dinput8.dll` | Ultimate ASI Loader `10.0.2` | `63b465dbc1bf9c5ab4e33c3ccad099d9edb702f2c51587ac8d4f196497396437` |

对应 FusionFix [源码提交 `7bce79ffaeee61f95db59a68b35a150cd8644223`](https://github.com/ThirteenAG/WidescreenFixesPack/tree/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix)。兼容分析固定基于该提交，不以更新的 HEAD 代替已核对版本；所有补丁在写入前都会先校验输入身份与预期原字节。

## 资源与文本

全量扫描共检查 258 个 P4CK 封包、24,930 个目录条目、15,083 个不同成员名。主文本 `data/strsspxe.bs` 在两个 arcade 封包内逐字节一致，共 6,526 个 ID；6,425 个非空 ID 中有 5,484 个不同非空字符串，约 36,738 个英文词元仅作初始规模参考（包含调试、未使用和其他平台遗留内容）。

PDA 使用独立的 `data/pdaps_[aefgis].raw` 资源，每个后缀在 17 个剧情包中重复，a/e 内容一致。PDA 与主文本可能存在重叠，不能直接相加估算工作量。具体结构与边界见[文件格式记录](docs/FILE_FORMATS.md)。

已验证的资源探针只修改英文 ID 850，保留其余 ID 与封包成员，并在独立副本上完成逐字节回滚；这仅是离线格式验证，不证明游戏已加载重建包。

## 当前全量实现

- `poc.json` 合并菜单、四份主文本分段与 PDA 目录，逐条校验源文绑定、原文 hash、控制码及保留机器值。6,526 个 BS 槽全部分类，569 个原样保留项不计入译文。
- BS 采用直接指针替换与受消费者约束的延迟绑定；14 条未定位旧文本及 5 段组合终端不直接改写原 BS 指针。PDA 在解析／重定位后替换 447 个字段指针，不安装离线重建的 RAW 文件。
- 六页字库均为每页 32×32 格；012 起采用 64 px 字格与 2048×2048 图集；七处分页／行列运算在核对原字节后替换，UV 仍按真实纹理尺寸归一化。总计 6,144 格，跳过特殊编号 178、184 后可用 6,142 格。
- 长正文采用 token-aware 可写 wrap，输入上限 4,095、输出上限 8,190 字节；纸张路径另加每行 250 编码字节上限。1,023 字节终端、255 字节 UI、动态键名与 HUD 后置拷贝仍各自受限，不全局放宽。
- `ui-textures.json` 与 `assets/ui-texture-contracts.json` 管理载入提示：使用思源黑体生成 256×64 DXT3 位图，校验源镜像与身份后通过既有资源读取挂钩接入，不修改原 PAK、高清 DDS 或第三方二进制。
- `exe-texts.json` 管理“快速滚动”与“按钮不可用”两条提示；SLP2 引入两项源绑定记录，当前 SLP3 保留该契约并新增英／美源别名。核对 `0x4B6DD0`／`0x576A14` 完整 `push` 后仅改指针立即数，译文内存由模块持久持有，各限 64 编码字节，不新增函数钩子。消费者与容量已证实，PC 实际触发可达性尚未完全闭合。
- 静态整合审计将两处 `push` 纳入检查，共 12 个代码跨度与固定 FusionFix 的 27 个 pattern 写点包络互不重叠（仅作静态检查，不替代加载顺序或实机共存验收）。
- PC 启动版权页直接绘制 `legal_english512` DDS，BS 313／314 的译文不驱动该页；版权说明与标志原图保持原样，不计入文本表的可见中文。

具体原字节、地址、调用者、复现方法与边界见[全量文本容量与消费边界](docs/research/FULL_TEXT_CAPACITY.md)，格式细节见[文件格式记录](docs/FILE_FORMATS.md)。

## 初始 PoC 实现（001–004 历史）

- `tools/build_locale.py` 读取 `locales/<locale>/poc.json`，校验固定 EXE/BS/PDA 及逐条原文，生成 SLP1 语言包。当时中文样本为 32 条 BS（21 条菜单、11 条剧情候选）和同一 PDA 任务页的 4 条文本。
- BS 在加载后改写选定条目指针，PDA 在解析／重定位后改写所选字段指针；译文内存由模块持有，原 EXE 与 PAK 不改动，也不依赖容易被 PDA 缓存绕过的底层文件读取钩子。
- 从固定 Noto 字体生成 6 张 256×256 DXT3 DDS，模块按资源名响应大小与读取请求。图集沿用 16×16 网格，逐字校验字体覆盖与单元边界。
- 原逗号识别点改为 `0x1F`，每个可见译文字符编码为前导符加四位十进制编号（数字同样编码，避免原解析器贪婪读取相邻数字）。构建器与运行时同步校验编号范围，跳过原引擎特殊编号 178、184，六页共 1,534 个候选字位；BS 编码上限 255 字节，PDA 上限 450 字节。
- 宽度计算、字符计数与子串边界同步适配，字体描述符加载标志、资源名与模式初始化一并处理。
- 模块先验证宿主 EXE 基址与 SHA-256，再解析语言包；所有补丁位置先核对预期原字节，冲突时直接拒绝安装，不覆盖未知钩子。
- `DllMain` 不安装钩子，初始化由 `InitializeASI` 触发。离线宿主仅测试数据解析、边界、自有内存恢复与错误宿主拒绝，不触碰游戏地址。

工具命令见[构建说明](BUILDING.md)，SLP1 结构见[文件格式记录](docs/FILE_FORMATS.md)，静态字形研究见[原生字形渲染路径](docs/research/GLYPH_RENDERER.md)。

## 字形路径

### 已验证的静态事实

- 普通绘制路径以单字节字符查表为主，Windows 宽字符 API 导入不能证明正文支持 Unicode。
- 原生特殊路径解析“逗号 + 十进制字形编号”，同时存在绘制与宽度计算分支。
- 字形编号高位选页、低位选 16×16 网格，EXE 声明了 `jpnfont1`～`jpnfont6`。
- 全量 PAK 扫描未发现这些日文字库。常规 `impact`／`book`／`booklight` 字体均为 DXT3 DDS，加载器会自动把 `.raw` 字体名转换为 `.dds`。
- 日文字体记录在初始化加载条件下会被跳过，已定位的初始化调用将特殊模式设为 0。

### 当前容量与验收项

1,536 格仅是原版及初始 PoC 的布局，并非当前限制。全量实现已通过七处指令契约扩展为 6,144 格（6,142 可用字位），并覆盖源绑定控制码、模板与长文；但字宽、行高、换行、截断及各类消费者的实际画面仍需实机验收。切勿仅放大 DDS 尺寸而省略分页／行列运算适配。

若 PC 分支存在缺口，再引入独立解码与字形查找。字形生成与编码映射应完全由所选语言数据驱动，通用工具不硬编码中文表。

## FusionFix 共存边界

- `TextLanguage` 仅控制 FusionFix 自身的设置界面，不是游戏正文汉化开关。
- FusionFix 的开发者覆盖层字体与游戏 BS/PDA 中文字库无关。
- 基线 EXE 的 `0x612BC0`、`0x613330` 已被 FusionFix 用于文字／HUD 坐标调整；当前模块避开这两个入口，改在加载／解析调用点与下层字形路径接入。其他共享状态与时序仍需实测，不能仅凭地址不重叠推定共存通过。
- 观察到 `InitializeASI` 与 `AsiSettings_GetApi` 导出，但尚未确认稳定的外部游戏本地化 API。
- UAL 整文件重定向不等于 P4CK 内部成员替换；真实加载路径、包优先级与重定向命中均需单独验证。
- 若模块自行持有 D3D9 纹理，需验证设备重置、关卡切换与资源释放。
- 原安装与 FusionFix 的 `dinput8.dll` 不是同一文件；测试包必须备份、记录并支持恢复原加载器，不能将两个同名 DLL 视为可并排加载。

本地 ReMade 高清模组已完成[离线兼容评估](docs/REMASTERED_COMPATIBILITY_2026-11-17.md)。它通过 D3DX PNG 内容 hash 替换纹理，附带同名 `dinput8.dll` 代理并共享 D3D9 钩子；打包时保留为可选外部输入，完整候选默认启用高清层。UAL 分离布局与三方长期共存仍待实机验收。PoC 001 未包含该模组，002 起采用下述分离布局。

## PoC 001 离线结果（历史）

- 49 项合成单元测试、MSVC x86 构建与自有离线宿主全部通过。
- 语言包包含 32 条 BS、4 条 PDA、92 个字形与 6 张 DDS（非全量翻译）。
- PoC 001 的 299 个清单文件校验通过，构建前后原安装 305 个文件 SHA-256 不变。
- PDA 四字段的基线、修改与独立副本回滚均退出 0，证据位于 `build/poc-verification-20261117/VERIFICATION.txt`。
- 该检查点未启动游戏，字体显示、三类场景与 FusionFix 共存均待手动验收。

## 证据与继续条件

- [可行性评估](docs/ASSESSMENT_2026-11-17.md) 保留了初始资源统计、静态地址与 FusionFix 分析背景。
- `tools/assess_resources.py` 与 `tests/test_assess_resources.py` 提供资源解析、隔离修改与合成测试。
- 本地 `build/assessment-20261117/` 保存输入 hash、反汇编摘录与基线／修改／回滚日志，不提交完整资产。
- 初始深层反编译 provider 因 JDK 配置问题未运行，相关静态证据均来自 pefile／Capstone，无 Ghidra 结果。

上述为最初 PoC 阶段安排。004 的手动测试反馈确认了部分菜单与短 PDA 可见；此后测试集中到全量内容完成后，全量翻译与离线整合不再以 005 实测作为前置条件，实际画面、时序与通关 QA 统一留到完整包完成后手动验收。

## PoC 002：`dsound` 分离加载器

已验证的文件状态：ReMade 的 `dinput8.dll` 保持原字节，FusionFix 自带的 UAL 10.0.2 改名复制为 `dsound.dll`；当时 `scripts/` 中有两份 ASI，5,110 张 DDS 独立复制；003 起加入 Compatibility，当前布局另含默认加载、可停用的 GameplayTweaks，共四份 ASI。原 EXE 保持原 SHA-256 与 PE Characteristics `0x010E`，未修改 LAA。构建器固定核对 HD 全输入清单摘要 `2ee7e2b39b9e56f3c55ab396157775f18bb5adbd411aab983a654d235281da5a`，不依赖本地评估缓存。

静态依据：原 EXE 导入 DSOUND 的 ordinal 2、11，在系统 32 位 DLL 中分别对应 `DirectSoundEnumerateA` 与 `DirectSoundCreate8`。UAL v10.0.2 的[安装说明](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/readme.md#installation)支持 `dsound.dll`；[proxy.cpp](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/source/loader/proxy/proxy.cpp) 的 `OrdinalEntries` 按系统代理库名与导出名适配序号，[exports.inl](https://github.com/ThirteenAG/Ultimate-ASI-Loader/blob/v10.0.2/source/loader/proxy/exports.inl) 包含所需 DirectSound 转发项，因此不能仅凭 UAL 原始 PE 导出表的 ordinal 2/11 直接判定不兼容。

未选用 `d3d9.dll`：游戏相关静态路径通过 `GetSystemDirectoryA` 拼接 `\d3d9.dll`，根目录同名代理并非可靠入口。该检查点未通过加载第三方 DLL 或启动游戏验证这些路线。

`dsound.ini` 配置为 `[GlobalSets] LoadPlugins=1 / DontLoadFromDllMain=1 / DebugLog=1`，诊断日志为 `dsound.log`。改名只解决了文件名冲突，不代表 D3D9 钩子顺序、中文字库或高清缓存生命周期已兼容。三合一实机、8K 内存占用与音频输入功能仍待手动验收；独立回滚夹具仅证明高清 DLL 可禁用且两份 ASI 字节不变。

## PoC 003：GOG / FusionFix 启动契约

测试者提供的 001／002 转储均在 FusionFix 的空 pattern 向量处读取地址 0，当时尚未加载本地化 ASI。根因是四处 GOG 跳板导致上游直接签名不匹配。003 引入先加载的独立兼容模块，核对固定输入后仅在进程内存中提供 22 字节指令契约，Overlay 使用私有持久 `float`，磁盘 EXE 与 FusionFix 字节不变。该历史检查点通过 84 项合成测试与原生宿主，27 条直接签名由 4 项缺失变为全部唯一；后续测试者提供的日志证实三个模块均已加载，但 003 在另一处纹理路径退出。详见[启动兼容记录](docs/STARTUP_COMPATIBILITY.md)。

## PoC 004：默认无边框，二进制不变

测试者提供的 003 日志确认 Compatibility、FusionFix、本地化按序初始化，并完成 6 次字体读取与 32 条 BS 替换；随后原 EXE 的 RVA `0x135FC` 在纹理槽 0 对象为空时读取地址 0。失焦、空槽与各模组之间的因果关系尚未确证。004 仅将输出配置 `MAIN.WindowMode` 从 0 改为 2（offset 330 单字节），不新增游戏指令修改；构建器校验输入／输出 hash 并记录覆盖字段。配置回滚在独立副本完成，后续手动测试反馈确认已进入主菜单并看到部分中文与短 PDA，但不能据此断定所有失焦或生命周期问题已消除。详见[004 技术记录](docs/STARTUP_004.md)与[已知问题](docs/KNOWN_ISSUES.md)。

## 004 可见反馈与编辑规则

手动测试反馈确认部分中文菜单与 `p055` 短任务页可见，日志记录 `PDA substituted=4 expected=4`。截图中的英文简介定位为 `p002`，当时尚未纳入四条样本。该阶段的编辑检查点将字体选择、标点规则与术语独立到各 locale，思源黑体生成链与句末标点规则通过离线检查（当时未新增运行时指令改动；后续 005 与全量适配已新增调用点和图集契约，不再适用“无新运行时改动”描述）。详见[字体、术语与标点基线](docs/FONT_AND_EDITORIAL.md)与[全量文本记录](docs/FULL_LOCALIZATION.md)。

## 007 字库切页与源文身份

普通文字回调 `0x610E60` 会跨整句累积顶点，而 `0x40FC20` 绑定新字库页时不会先提交旧顶点，导致最后一次提交时把前面所有顶点都错误采样到最后一张页。截图错字正好相差 1,024 个字位，原生指令回放可逐字重现。007 在普通 Begin/End 与中文／Latin 纹理绑定四处守卫接入：切页前先提交旧批次，再绑定新纹理，下一可见字按剩余计数开启新批次；同时保留原计数、六顶点提交规则、阴影即时路径与 FusionFix 入口。录像／记录批次模式不应用该普通批次策略。详见[原生文字批次研究](docs/research/TEXT_BATCH_007.md)。

SLP3 从已固定完整身份的英／美 BS 中提取 73 条精确源文别名并共用原译文，覆盖 71 条直接漏绑与 2 条延迟变体。源语言差异属于数据契约，通用运行时不硬编码中文或区域名，原 EXE/PAK、FusionFix 与高清输入均不改写。

## 008 语音事件字幕

新增独立的语音事件状态与绘制路径，不通过修改原生对白 display bit 强开字幕。ABI、三处原字节、生命周期、私有字体作用域、原生回放以及否定的脚本序列假设见[新增语音字幕研究](docs/research/GAMEPLAY_CAPTIONS.md)。高分辨率过场字号继续沿用[首轮字号作用域](docs/research/SUBTITLE_008.md)；008 阶段交付身份见[008 记录](docs/CAPTION_PACKAGE_008.md)，当前最新候选见[013 记录](docs/DISPLAY_013.md)。
