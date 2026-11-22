# 构建与离线验证

> 共享构建要求见[构建规范](docs/BUILD_STANDARD.md)、[安装与恢复](docs/INSTALLATION_STANDARD.md)和[验收标准](docs/ACCEPTANCE.md)。本页记录实际输入、构建命令和对应阶段的历史结果；规范迁移不重建游戏产物。

> 当前检查点：[013 完整候选](docs/DISPLAY_013.md)定向隔离错贴、提升主菜单中间画布分辨率、修正 3D 地图视口；本地保留 012/013。旧阶段的字库和测试计数仅作历史记录。

## 新规范只读审计入口

从仓库根目录运行（基准采用时的结果见[基准更新记录](docs/BASELINE_REFRESH_20261122.md)）：

```powershell
python -X utf8 tools/check_docs.py
python -X utf8 tools/check_doc_voice.py
python -X utf8 tools/audit_locale_policy.py --locale-dir locales/zh-CN --out build/style-audit-current.json
```

当前逐句审计结果单独记录；参考 schema 可用 `python -X utf8 tools/validate_catalog.py examples/catalog.json --release` 检查，结果不替代实际目录检查。新输入清单工具 `tools/inventory_inputs.py --help` 只生成原始输入清单，不表示完整 G0 门禁已实现；实际本地命令在 VERIFICATION 中。公开安装器/升级卸载事务未实现，适用要求见[安装标准](docs/INSTALLATION_STANDARD.md)。


> **测试安排（2026-11-17 更新）：全量汉化、文字校对与离线检查完成后，集中测试同一个完整包。中间版本只作开发检查点，不安排逐版验收；游戏由测试者手动运行，自动化不启动游戏。**

文档口吻检查与工程 CI 使用相同入口，不需要游戏或字体输入。命中正文时退出 1，例外清单或输入有误时退出 2；检查只读，不自动改写措辞。规范反例按完整原行登记，真实来源说明不按“用户”关键词判错。具体规则和维护方法见[文档口吻检查](docs/DOCUMENT_VOICE_CHECK.md)。

下文各带编号章节和旧测试计数均为对应阶段的历史证据，不是 2026-11-22 重建结果。

历史全量首轮 006 检查点：5,957条BS、PDA68页共447段、2条EXE提示及1张载入位图。144项测试、完整真实/合成包宿主、复现构建、资源副本回滚和5414文件校验均通过。14条旧文本与防御性EXE提示的有界静态核查结果见研究文档，不提升为未知路径已实测。以下自动化只处理文件或运行自有宿主，不启动游戏；不以 005 实测作为继续工作的前提。

## 环境与输入

- Windows、Python；初始资源实验使用 Python 3.14.2。
- [requirements.txt](requirements.txt)固定 Pillow、fonttools、pefile 与 capstone 版本。
- Visual Studio / Build Tools 的 MSVC x86/x64 C++ 工具及 Windows SDK。构建脚本通过 `vswhere` 定位工具链，生成 x86 产物。
- 原版 GOG PC 游戏文件，版本与 SHA-256 见[技术说明](TECHNICAL.md)。
- 用户提供的固定版本 `FusionFix/`，供后续隔离副本联合测试；该目录不纳入 Git。
- 首次语言包构建需要按 `locales/<locale>/font.json` 下载固定提交的字体与 OFL（中文现用思源黑体）；后续使用经过 hash 校验的本地缓存。

从仓库根目录运行。建议使用独立 Python 环境；以下命令中的 `$Game` 始终指向原版输入，不是安装目标。

```powershell
$Game = 'C:\Program Files (x86)\GOG Galaxy\Games\Second Sight'
python -m pip install -r requirements.txt
python -X utf8 -m unittest discover -s tests -v
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/locale-zh-CN
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1
```

`build_runtime.ps1` 默认输出 `build/runtime`，可通过 `-Out` 指定仓库内其他构建目录。它使用 C++17、`/W4 /WX` 和可复现构建参数，编译模块与自有测试宿主；不调用游戏。

## 当前语言包输出

入口为 [locales/zh-CN/poc.json](locales/zh-CN/poc.json)，历史文件名不表示只构建样本。它合并菜单、story-a/b/c/d 和 PDA 目录，共 5,957 条 BS 与 PDA 68 页的 447 段；`coverage.json` 对全部 6,526 个 BS 槽逐 ID 分类，569 个原样保留项有各自理由。`ui-textures.json` 另行声明载入画面的中文位图，`exe-texts.json` 单列两条 EXE 提示，均不计入 BS/PDA 条数。

构建器校验 EXE、主文本和找到的全部 `pdaps_a.raw` 副本的 hash，逐条核对原文；不接受未知版本或原文不符的数据。字体由各语言的 `font.json` 固定提交与 SHA-256；中文现用思源黑体 Regular，完整目录当前需要 1,958 字形。012/013 六张 2048×2048 图集每页 32×32 个 64 像素字格（009 曾采用 32 像素字格），跳过特殊编号 178、184 后共 6,142 个可用字位。BS 按实际消费者分为默认 255、已证终端 1,023、已证长文/延迟记录 4,095 编码字节；不是对所有 BS 一律放宽。PDA 最坏展开上限仍为 1,800，键名为 27。具体 ID、组合终端、逐行拷贝及延迟绑定见[全量容量契约](docs/research/FULL_TEXT_CAPACITY.md)。这些离线边界不是游戏布局验收。

| 输出 | 用途 |
|---|---|
| `build/locale-zh-CN/locale.bin` | SLP3 语言包（007 起采用，兼容读取 SLP2）：BS/PDA/两条 EXE 提示的原文校验记录和标记编码译文、6 张 2048×2048 字体 DDS（012） + 1 张 256×64 载入提示 DDS |
| `build/locale-zh-CN/manifest.json` | 输入 hash、字形映射、字体来源与资源 hash |
| `build/locale-zh-CN/atlas-preview.png`、`ui-preview-0.png` | 第一页字形及独立生成载入提示预览，不是游戏截图 |
| `build/locale-zh-CN/OFL.txt` | 字体原许可证，随使用图集的测试包保留 |
| `build/locale-zh-CN/BASELINE.raw`、`MODIFIED_FILE.raw` | PDA 离线回写验证副本；不是运行时安装文件，不公开分发 |
| `build/runtime/SecondSight.Localization.asi` | 独立 x86 本地化模块 |
| `build/runtime/localization_host.exe` | 仅测试自有模块/数据的离线宿主，不是游戏启动器 |

运行时在 BS 加载后替换已具备消费契约的条目指针；14 条未定位旧文本与 5 段组合终端保持原 BS 指针，仅在已审计的消费者处匹配源文后提供译文。PDA 在解析/重定位后替换指定字段指针；字体及载入提示由模块提供。两条 EXE 提示在固定 EXE、源文和完整 push 核对后改指针立即数，不改原字符串、不新增函数钩子；实际触发可达性尚未完全闭合。它不改写安装目录中的 EXE 或 PAK，也不通过整包替换绕过 PDA 的加载/缓存路径。

## 离线宿主检查

构建完成后运行自有宿主，使用绝对参数路径避免 DLL 搜索位置歧义：

```powershell
$Root = (Get-Location).Path
& "$Root/build/runtime/localization_host.exe" `
  "$Root/build/runtime/SecondSight.Localization.asi" `
  "$Root/build/locale-zh-CN/locale.bin"
```

宿主检查语言包、截断输入、字形标记边界、自有内存的修改/恢复，以及非目标 EXE 身份拒绝。它不会执行游戏内挂钩路径；输出 `HOST PASS` 也不代表中文界面或 FusionFix 实机通过。

## 完整内容收口后的隔离三合一副本

`tools/stage_poc.py` 重新构建语言包与 ASI、运行自有离线宿主，再复制原游戏、固定 FusionFix 与可选 ReMade 输入。它不启动游戏，不加载第三方 DLL；拒绝已有输出、输入/输出重叠和目录联接，核对构建前后原安装及第三方输入的 hash。

以下命令用于后续完整包构建，不在规范迁移时执行。先完成[交付门槛](docs/FULL_LOCALIZATION.md)，再把 `$Package` 设为新的递增编号路径，勿覆盖已有 012/013：

```powershell
# $Package 由交付轮指定，例如 dist/poc-zh-CN-NNN 中实际的新三位编号
python -X utf8 tools/stage_poc.py --game-root $Game --fusionfix-root FusionFix --remastered-root "ReMade With Second Sight Remastered Textures" --out $Package
python -X utf8 tools/stage_poc.py --verify --out $Package
```

013 已完成，后续重建必须选择更高编号；不覆盖既有包。输出必须是仓库 `dist/` 的直接子目录，命名为 `poc-<locale>-NNN`。省略 `--remastered-root` 可构建仅 FusionFix + 汉化的对照包；HD 模式仍固定核对已评估的 5,111 文件完整 inventory digest。013 起构建器把四个固定 SHA-256 的错贴候选副本放入非加载目录，不削弱输入校验。可加 `--inherit-local $PreviousPackage` 逐字节继承一个同语言的较旧同级包的本地存档和 `WindowMode=2` 配置；不会改动注册表、原安装或上一包。

HD 模式保持 ReMade 的 `dinput8.dll`，将 FusionFix 自带 UAL 原字节复制为 `dsound.dll`。Compatibility、FusionFix、本地化三份 ASI 保留在 `game/scripts/`；`dsound.ini` 开启诊断日志，未强制 DLL 初始化内加载插件。完整材质真实复制，不使用硬链接或目录联接。原版 EXE/PAK、FusionFix 二进制及输入配置不变；输出配置仅将 `[MAIN] WindowMode` 从 `0` 改为 `2`，固定输出 hash 与 override 记录写入清单。004 起默认无边框，其余设置不变。

包内提供 `TESTING.md`、`package.json`、原安装与高清输入清单、`Disable-Localization.ps1`、`Set-HD.ps1` 和默认加载、可单独停用的 [GameplayTweaks 模块](docs/MENU_TWEAKS_011.md)。新构建的 `game/profiles/` 初始为空，不自动复制个人存档。GOG 版可从 32 位注册表安装位置选择共享存档根目录；复制文件不改注册表，也不代表存档已隔离。手动启动和分层排查见[三合一测试说明](docs/INTEGRATED_TESTING.md)。

### 永远只保留最近两个已完成的测试包

新包完整校验通过后，构建器按递增编号保留最近两个受管包。`tools/package_retention.py` 生成带清单 hash 的计划；`tools/prune_test_packages.ps1` 验证绝对路径位于仓库 `dist/`、无联接、清单和 EXE 身份一致，且副本未被运行，再删除旧包。计划保存在 `build/package-retention/<包名>/retention-plan.json`。

失败/未完成/无法识别的目录、外部输入与研究记录不自动删除。保留规则按全局包编号排序，跨语言也要使用新的编号。删除旧包前先另存存档、配置和日志并校验，只有已验证备份的受管旧包才进入清理。历史上 006 校验后删除了 004（9,233,301,740 字节），当时保留 005/006；当前目录保留 012/013，规范迁移没有触发清理。旧 `build/poc-20261117/runtime` 在原记录中只读确认仍存在，对应清理未执行。研究证据不属于受管包保留目录。

`--verify` 只检查清单文件与固定依赖，不运行游戏；手动改配置、禁用模块后会报告差异，不代表实机故障。

### PoC 002 加载器历史证据

以下是当时的回滚流程与留存证据，不代表 001/002 启动成功。001 已按两版保留规则删除；重做该历史实验须自行提供相应基线，而非重新使用已删除目录。003/004 的历史验证见下文；这些命令和旧测试计数只适用于对应历史版本，新的完整候选仍需单独检查。

```powershell
python -X utf8 tools/verify_integration.py prepare --baseline dist/poc-zh-CN-001 --package dist/poc-zh-CN-002 --out build/integration-002
python -X utf8 tools/verify_integration.py evidence --out build/integration-002
```

`prepare` 只可对新的证据目录运行；`evidence` 执行基线/修改检查和 Git Bash 回滚脚本。输出为 `MODIFIED_FILE.json`（002 清单快照）、`DIFF_FILE.json`、`VERIFICATION.txt`、`ROLLBACK.sh`。回滚仅在不含游戏 EXE 的独立 DLL/数据夹具内禁用高清层，保留 FusionFix 与汉化，交付包仍保持三者启用；不把这个文件状态写成已验证的游戏行为。测试包是本地副本，不上传完整游戏或模组资产。

## 中文 PDA 副本回滚证据

以下验证语言包构建时生成的 PDA 离线副本，**不是运行时安装步骤**。每轮使用新的证据目录，`evidence` 会执行基线、修改、另一副本恢复与恢复结果检查：

```powershell
$Evidence = 'build/poc-verification-local'
python -X utf8 tools/verify_poc.py prepare --game-root $Game --locale-build build/locale-zh-CN --out $Evidence
python -X utf8 tools/verify_poc.py evidence --out $Evidence
```

输出 `MODIFIED_FILE.raw`、`DIFF_FILE.json`、`VERIFICATION.txt` 和可执行 `ROLLBACK.sh`。恢复只处理 `ROLLBACK_TEST.raw`，修改产物仍保留。当前验证按构建 manifest 中冻结的 447 段目标及其字段执行，不写死四个样本。初始 PoC 的四字段是 `0x188C`、`0x1894`、`0x189C`、`0x18A4`，仅作为历史定位；各轮都要求未选择字节和机器 ID 保持原样。

初始 PoC 历史记录位于 `build/poc-verification-20261117/VERIFICATION.txt`，基线/修改/恢复/回滚命令均退出 0。重复执行恢复前需重新准备独立测试副本；不要把已恢复副本误当修改输入。

## 原始资源探针

以下是初始 P4CK/BS 格式实验，与运行时中文 PoC 分开。每次选择新的 `$Out`，避免覆盖既有证据：

```powershell
$Out = 'build/resource-probe-local'
python -X utf8 tools/assess_resources.py inventory $Out --game-root $Game
python -X utf8 tools/assess_resources.py prepare $Out --game-root $Game
python -X utf8 tools/assess_resources.py baseline $Out
python -X utf8 tools/assess_resources.py modified $Out
```

探针读取 `pak/arcade/l_103.pak` 内 `data/strsspxe.bs`，只在隔离副本中把 ID 850 从 `New Game` 改成 `Localization probe`。其余 6,525 个 ID 和 6 个封包成员应保持原样。它验证变长回写和目录，不验证游戏加载重建包。

输出包括 `BASELINE.pak`、`MODIFIED_FILE.pak`、`probe.json`、`DIFF_FILE.json`、`ROLLBACK.sh` 和清点报告，全部留在忽略的 `build/`。`prepare` 拒绝覆盖已有 `probe.json` 的目录。

从修改产物另复制一份，只恢复指定测试副本：

```powershell
Copy-Item -LiteralPath "$Out/MODIFIED_FILE.pak" -Destination "$Out/ROLLBACK_TEST.pak"
python -X utf8 tools/assess_resources.py restore $Out --target "$Out/ROLLBACK_TEST.pak"
python -X utf8 tools/assess_resources.py rollback $Out
```

也可用 Git Bash 执行等价恢复命令：

```bash
bash build/resource-probe-local/ROLLBACK.sh build/resource-probe-local/ROLLBACK_TEST.pak
```

恢复工具校验目标名称、目录和前后 hash。最终恢复测试副本的原字节，同时保留修改产物；这不是任意安装目录的通用覆盖命令。

## 历史检查点与发布记录

初始评估完成 15 项合成测试、258 个 PAK 的结构检查和资源探针回滚，历史日志在本地 `build/assessment-20261117/VERIFICATION.txt`，摘要见[初始评估](docs/ASSESSMENT_2026-11-17.md)。PoC 001 当时完整测试为 **49 项合成测试通过**；MSVC x86 构建与离线宿主通过，语言包为 32 条 BS、4 条 PDA、92 个字形、6 张图集，PoC 001 的 299 个清单文件校验通过，原安装 305 个文件保持不变。这组检查未启动游戏，仅验证离线行为和文件状态。

每次构建记录输入/产物 hash、工具版本、修改字段、命令与退出状态。仅提交源码、原创译文和合成测试；不提交原版资产或完整隔离副本。正式发布前还需完成游戏内验收和[许可检查](LICENSING.md)。

PoC 002 新增分离加载器、完整材质输入身份和最近两版保留流程；003 当时合成测试为 **84 项通过**。三者运行时共存仍待手动测试。

## PoC 003 启动兼容回归（历史）

构建额外输出 `SecondSight.Compatibility.asi` 与 `compatibility_host.exe`。打包前校验四处版本指令和 27 条直接签名；UAL 的 `LoadExtraPlugins` 显式先初始化适配器，再运行原 FusionFix，原 EXE 和 FusionFix 磁盘字节不变。该适配与语言数据无关。

```powershell
$Root = (Get-Location).Path
& "$Root/build/runtime/compatibility_host.exe" "$Root/build/runtime/SecondSight.Compatibility.asi"
python -X utf8 tools/startup_compat.py preflight --exe "$Game/secondsight.EXE"
```

原始离线探针应失败（23/27、退出 2），原生适配器处理后的分析图像为 27/27、退出 0；另一副本回滚恢复原始字节与原始缺失签名，回滚命令退出 0。证据位于 `build/startup-003/`；完整方法、地址、测试者提供的运行日志与局限见[启动兼容记录](docs/STARTUP_COMPATIBILITY.md)。这些命令不运行任何游戏指令；003 的手动测试反馈随后确认越过加载故障，但在另一处纹理路径退出；后续 004 的菜单/短 PDA 可见反馈见[已知问题](docs/KNOWN_ISSUES.md)。

## PoC 004 无边框策略与配置回滚（历史）

004 只将输出 FusionFix 配置的 `MAIN.WindowMode` 改为 `2`，不改源码模块或第三方二进制。`tools/fusionfix_config.py` 保留其他字节；清单的 `fusionfix_config` 记录输入/输出 hash 与 override。94 项合成测试通过。

```powershell
python -X utf8 tools/verify_window_mode.py prepare --source FusionFix/scripts/SecondSight.FusionFix.cfg --out build/window-004
python -X utf8 tools/verify_window_mode.py evidence --out build/window-004
```

证据目录需尚不存在；已生成时选新目录。BASELINE 退出 2（仍为独占全屏），MODIFIED/ROLLBACK 退出 0；回滚只恢复独立配置副本，交付包保持无边框。实际失焦与退出原因仍待手动复测，详见[004 记录](docs/STARTUP_004.md)。

## 字体、名词表与标点检查

`locales/<locale>/font.json` 管理字体和许可依赖，`style.json` 管理编辑规则，`glossary.json` 管理术语；译文逐条声明 `text_kind` 和 `terms`。构建器先检查标点/术语，再生成图集，manifest 记录四份编辑输入的 hash；`FONT-NOTICE.txt` 从当前语言字体配置生成，不再共用固定中文通知文件。

```powershell
python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/locale-editorial-005
python -X utf8 tools/verify_poc.py prepare --game-root $Game --locale-build build/locale-editorial-005 --out build/editorial-validation-005
python -X utf8 tools/verify_poc.py evidence --out build/editorial-validation-005
```

证据目录需尚不存在。这一历史编辑检查点为 104 项测试通过；旧译文夹具触发两条句号错误，修订后检查通过。当时只生成语言包与回滚证据，未更新 004 或另建完整副本。这段记录只说明当时的测试数量和产物；后续验收面向全量候选，不回到 004。

## 分目录译文与长 PDA（005 起采用）

菜单与 PDA 扩展文件在 `locales/zh-CN/`，由 `poc.json.catalogs` 声明。每条新译文保存 `source_sha256` 和 `source_tokens`，构建时从固定原版还原源文并逐条核对；不提交完整英文提取池。需要双语审校稿时运行：

```powershell
python -X utf8 tools/export_catalog.py --game-root $Game --locale zh-CN --out build/review-full-localization.json
```

输出须为忽略的 build 内新路径。构建 manifest 保存实际译文快照和目录输入 hash；回滚验证读取该快照，不依赖后来变化的源码译文。PDA 验证支持全部 447 个字段，不再写死四条样本。

```powershell
python -X utf8 tools/inspect_renderer.py "$Game/secondsight.EXE" --self-test --output build/renderer-005.json
python -X utf8 tools/verify_poc.py prepare --game-root $Game --locale-build build/locale-zh-CN --out build/pda-evidence-005
python -X utf8 tools/verify_poc.py evidence --out build/pda-evidence-005
```

证据输出须尚不存在。005 的五处局部契约见[历史文本研究](docs/research/TEXT_CONTRACTS_005.md)。当前字体容量、自有 wrap、组合终端、调用者白名单与模板预算见[全量容量研究](docs/research/FULL_TEXT_CAPACITY.md)，当前交付范围见[全量文本记录](docs/FULL_LOCALIZATION.md)。

## 007 原生指令错字回归

依赖增加固定 `unicorn==2.1.4`。`build_runtime.ps1` 同时输出自有模块的 `.map`，回放从MAP定位已编译的三个批次钩子，不复写一套Python修复逻辑。仅把本地提供的原版EXE映射进离线CPU模拟器；不在Windows启动、附加或操作游戏。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/runtime-007
python -X utf8 tools/replay_glyph_batches.py --exe "$Game/secondsight.EXE" --manifest build/locale-zh-CN/manifest.json --mode baseline --out build/glyph-007/native-baseline.json
python -X utf8 tools/replay_glyph_batches.py --exe "$Game/secondsight.EXE" --manifest build/locale-zh-CN/manifest.json --mode modified --asi build/runtime-007/SecondSight.Localization.asi --map build/runtime-007/SecondSight.Localization.map --out build/glyph-007/native-modified.json
```

基线故意退出2并重现截图错字；修改后退出0。回放覆盖六个截图文本、六页交替、Latin/空格、裁剪、阴影和空遍历。普通批次补丁不延伸至记录模式；详见[研究记录](docs/research/TEXT_BATCH_007.md)。


为修复建立四件证据与独立回滚副本（`$Evidence`须为新的build子目录，先保存修改前自有`localization.cpp`为其中的`BASELINE.cpp`）：

```powershell
python -X utf8 tools/verify_glyph_fix.py prepare --out $Evidence --game-root $Game --baseline-package dist/poc-zh-CN-006 --runtime build/runtime-007 --locale-build build/locale-zh-CN
python -X utf8 tools/verify_glyph_fix.py evidence --out $Evidence
```

证据脚本依次运行基线（预期退出2）、修改（0）、隔离回滚（0），并回读全部产物。再次验证修改产物可单独使用 `modified` 子命令；不要对已回滚副本重复执行首次回滚操作。

## 首轮字幕离线调查与字号候选（历史）

以下命令已在仓库根目录执行，`$Game` 沿用本页固定原版输入路径；没有启动游戏或生成新完整包。构建输出为自有 ASI/宿主，语言包沿用冻结的 007，不绕过当前编辑门禁。研究结论、候选 hash 和未解决项见[字幕记录](docs/research/SUBTITLE_008.md)。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/runtime-subtitle-008
python -X utf8 tools/inspect_dialogue_routes.py --game $Game --locale locales/zh-CN --out build/subtitle-008/voice-audit/dialogue-routes.json
python -X utf8 tools/inspect_integration.py --exe "$Game/secondsight.EXE" --fusionfix-source build/assessment-20261117/fusionfix_upstream/source_checkout --out build/subtitle-008/verification/integration.json
```

分别退出 0：自有构建通过、五条源绑定及八处指令匹配、27 条固定 FusionFix pattern 的写区间与 18 处汉化补丁不重叠。最后一条要求已缓存的固定上游 Git 对象；工具拒绝将任意上游版本视为已审计版本。

字号回归四件产物需要新的 `build/` 证据子目录，先保存修改前自有 `src/localization.cpp` 为其中的 `BASELINE.cpp`。该阶段已保存原件，执行命令如下（已有证据时不要再次 prepare）：

```powershell
python -X utf8 tools/verify_subtitle_fix.py prepare --out build/subtitle-008/verification --game-root $Game --baseline-package dist/poc-zh-CN-007 --runtime build/runtime-subtitle-008
python -X utf8 tools/verify_subtitle_fix.py evidence --out build/subtitle-008/verification
```

BASELINE 子检查退出 1（固定字号，预期红），MODIFIED 退出 0（12/12 联合布局例），ROLLBACK 退出 0（独立文件恢复 007 hash，独立内存恢复旧布局）；总 evidence 退出 0。真实编译 wrapHook 在基线/修改/恢复均保留，只改变字号两点。最终 GPU、操作系统分配及现场状态是明确的合成边界；不是像素或游戏内验证。`ROLLBACK.sh` 只针对命名夹具，不是安装器；再次运行 evidence 前须重新建立未恢复的独立夹具。

测试者提供的转储可供只读检查；新增对白字幕不依赖补充转储。以下保留首轮调查的**未执行示例**，`$Dump` 指向测试者明确提供的具体路径；工具不启动或采集进程：

```powershell
python -X utf8 tools/inspect_subtitle_dump.py --dump $Dump --expected-candidate 007 --out build/subtitle-008/voice-audit/current-007.json
```

旧 006 转储已用同一工具读取并明确标为 historical，不用其字段值判断新 007 问题。缺失内存、模组身份不足或不匹配的主映像保持 unknown。

## 008 新增对白字幕与完整包

实际构建和红/绿/隔离恢复命令从仓库根目录执行；`$Game` 为本页固定原安装。以下新建目录已经存在，重新执行 prepare/stage 时需换新的证据目录/包编号，不覆盖冻结产物：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/gameplay-captions/runtime-final
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/gameplay-captions/locale
python -X utf8 tools/verify_gameplay_captions.py prepare --out build/gameplay-captions/verification-final --game-root $Game --baseline-package dist/poc-zh-CN-007 --runtime build/gameplay-captions/runtime-final --locale-build build/gameplay-captions/locale
python -X utf8 tools/verify_gameplay_captions.py evidence --out build/gameplay-captions/verification-final
python -X utf8 tools/stage_poc.py --game-root $Game --fusionfix-root FusionFix --remastered-root "ReMade With Second Sight Remastered Textures" --out dist/poc-zh-CN-008
```

上述各命令退出 0；evidence 内 BASELINE=1（预期红）、MODIFIED=0、ROLLBACK=0。新增语音事件/绘制 33 项、过场几何 12 项通过；恢复副本回到 007 的 ASI/语言包 hash，原生行为恢复无新增字幕和固定像素字号。实际包内 ASI/locale 与上述冻结候选逐字节相同。

原生 ABI、事件语义和回放边界以[新增字幕研究](docs/research/GAMEPLAY_CAPTIONS.md)为准；包身份、完整命令结果与保留清单见[008 记录](docs/CAPTION_PACKAGE_008.md)。这些是数据/离线资源/本地包文件验证，游戏内和正式发行验收仍未执行。


## 009 字幕与笔画验证

从仓库根目录用固定 GOG 输入执行。为独立候选目录另选递增编号，不覆盖已交付包：

```powershell
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/feedback-009/locale
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/feedback-009/runtime
python -X utf8 tools/replay_caption_polish.py --exe "$Game/secondsight.EXE" --library build/feedback-009/runtime/SecondSight.Localization.asi --map build/feedback-009/runtime/SecondSight.Localization.map --manifest build/feedback-009/locale/manifest.json --out build/feedback-009/caption-modified.json
python -X utf8 tools/verify_font_polish.py --exe "$Game/secondsight.EXE" --locale build/feedback-009/locale/locale.bin --manifest build/feedback-009/locale/manifest.json --out build/feedback-009/font-modified.json
```

对白回放 `CAPTION POLISH PASS: 7/7; dump-route overlays=1; ready-voice panels=0`；最终 DDS 与原生 UV 检查 `FONT POLISH PASS: cell=32; lowered=True; gutters=True; UV=3/3`。首个正式离线对照为 008（两项退出 1，预期失败），随后实际执行隔离副本回滚，与 008 行为一致。详见[009记录](docs/RENDER_POLISH_009.md)，不是游戏内实测。
