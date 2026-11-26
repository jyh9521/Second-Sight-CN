# 构建与离线验证

> [!NOTE]
> 共享构建要求见[构建规范](docs/BUILD_STANDARD.md)、[安装与恢复](docs/INSTALLATION_STANDARD.md)和[验收标准](docs/ACCEPTANCE.md)。本页记录实际输入、构建命令及各阶段历史验证结果；规范迁移本身不重建游戏产物。
>
> **当前检查点**：[013 完整候选](docs/DISPLAY_013.md) 定向隔离训练场错贴材质、提升主菜单中间画布分辨率并修正 3D 地图视口；本地保留 012／013。下文中早期阶段的字库规模与测试计数仅作为历史记录保留。

## 规范只读审计入口

从仓库根目录运行（最近一次基准合并时的命令结果见[基准合并记录](docs/BASELINE_REFRESH_20261122.md)）：

```powershell
python -X utf8 tools/check_docs.py
python -X utf8 tools/check_doc_voice.py
python -X utf8 tools/audit_locale_policy.py --locale-dir locales/zh-CN --out build/style-audit-current.json
```

- 逐句标点审计结果单独记录；参考 schema 可通过 `python -X utf8 tools/validate_catalog.py examples/catalog.json --release` 检查，但该示例不替代本作真实目录校验。
- 输入清单工具 `tools/inventory_inputs.py --help` 目前仅生成原始输入清单，不代表完整 G0 门禁已实现。公开安装器与升级／卸载事务尚未实现，适用规范见[安装标准](docs/INSTALLATION_STANDARD.md)。
- 文档口吻检查与工程 CI 共用同一入口，无需游戏或字体输入：正文命中违规措辞时返回 1，例外清单或输入有误时返回 2；检查全程只读，不会自动改写文本。详细规则与例外维护见[文档口吻回归检查](docs/DOCUMENT_VOICE_CHECK.md)。

> [!IMPORTANT]
> **测试安排（2026-11-17 更新）**：全量汉化、文字校对与离线检查完成后，集中测试同一个完整包。中间版本只作开发检查点，不安排逐版验收；游戏由测试者手动运行，自动化不启动游戏。

以下各编号章节及早期测试计数均为对应阶段的历史记录，不代表 2026-11-22 的重新构建结果。

历史全量首轮 006 检查点包含 5,957 条 BS、PDA 68 页共 447 段、2 条 EXE 提示及 1 张载入位图；当时 144 项测试、完整真实／合成包宿主、可复现构建、资源副本回滚和 5,414 文件校验均通过。14 条旧文本与两条防御性 EXE 提示的有界静态核查结果见研究文档，不外推为未知路径已实测。以下所有自动化步骤只处理文件或运行自有离线宿主，不启动游戏，也不以 005 实测作为继续开发的前提。

## 环境与输入

- Windows 与 Python（初始资源实验使用 Python 3.14.2）。
- [requirements.txt](requirements.txt) 固定了 Pillow、fonttools、pefile 与 capstone 等依赖版本。
- Visual Studio / Build Tools 的 MSVC x86/x64 C++ 工具集及 Windows SDK。构建脚本通过 `vswhere` 定位工具链并生成 x86 产物。
- 原版 GOG PC 游戏文件，版本与 SHA-256 见[技术说明](TECHNICAL.md)。
- 本地提供的固定版本 `FusionFix/`，用于隔离副本联合测试（不纳入 Git）。
- 首次构建语言包时，构建器会按 `locales/<locale>/font.json` 下载固定提交的字体与 OFL 许可证（中文现用思源黑体）；后续直接复用经 SHA-256 校验的本地缓存。

从仓库根目录运行，建议使用独立 Python 虚拟环境。以下命令中的 `$Game` 始终指向原版只读输入目录，不是安装目标：

```powershell
$Game = 'C:\Program Files (x86)\GOG Galaxy\Games\Second Sight'
python -m pip install -r requirements.txt
python -X utf8 -m unittest discover -s tests -v
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/locale-zh-CN
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1
```

`build_runtime.ps1` 默认输出到 `build/runtime`，可通过 `-Out` 指定仓库内的其他构建目录。脚本使用 C++17、`/W4 /WX` 与可复现构建参数，仅编译自有模块和测试宿主，不调用游戏。

## 当前语言包输出

构建入口为 [locales/zh-CN/poc.json](locales/zh-CN/poc.json)（保留历史文件名，不表示只构建样本）。它合并菜单、story-a/b/c/d 与 PDA 目录，共 5,957 条 BS 与 PDA 68 页的 447 段；`coverage.json` 对全部 6,526 个 BS 槽逐 ID 分类，其中 569 个原样保留项均附理由。`ui-textures.json` 另行声明载入画面的中文位图，`exe-texts.json` 单列两条 EXE 提示，均不计入 BS/PDA 条数。

构建器会校验 EXE、主文本以及找到的全部 `pdaps_a.raw` 副本的 SHA-256，并逐条核对原文，拒绝未知版本或原文不符的数据。字体由各语言的 `font.json` 固定提交与 SHA-256；中文现用思源黑体 Regular 2.005，完整目录当前需要 1,958 个字形。012／013 采用六张 2048×2048 图集，每页 32×32 个 64 px 字格（009 曾采用 32 px 字格），跳过特殊编号 178、184 后共有 6,142 个可用字位。BS 按实际消费者分为默认 255、已证终端 1,023、已证长文／延迟记录 4,095 编码字节（不对所有 BS 一律放宽）；PDA 最坏展开上限仍为 1,800，键名为 27。具体 ID、组合终端、逐行拷贝与延迟绑定见[全量文本容量与消费边界](docs/research/FULL_TEXT_CAPACITY.md)。这些离线边界不等同于游戏内布局验收。

| 输出文件 | 用途 |
|---|---|
| `build/locale-zh-CN/locale.bin` | SLP3 语言包（007 起采用，兼容读取 SLP2）：含 BS/PDA/两条 EXE 提示的原文校验记录与标记编码译文、6 张 2048×2048 字体 DDS（012 起）+ 1 张 256×64 载入提示 DDS |
| `build/locale-zh-CN/manifest.json` | 输入 SHA-256、字形映射、字体来源与资源校验值 |
| `build/locale-zh-CN/atlas-preview.png`、`ui-preview-0.png` | 第一页字形与独立生成载入提示的离线预览图（非游戏截图） |
| `build/locale-zh-CN/OFL.txt` | 字体原许可证，随使用图集的测试包一并保留 |
| `build/locale-zh-CN/BASELINE.raw`、`MODIFIED_FILE.raw` | PDA 离线回写验证副本；非运行时安装文件，不公开分发 |
| `build/runtime/SecondSight.Localization.asi` | 独立 x86 本地化模块 |
| `build/runtime/localization_host.exe` | 仅用于校验自有模块与语言包的离线宿主，非游戏启动器 |

运行时在 BS 加载后替换已具备消费契约的条目指针；14 条未定位旧文本与 5 段组合终端保持原 BS 指针，仅在已审计消费者处匹配源文后提供译文。PDA 在解析／重定位后替换指定字段指针，字体及载入提示均由模块提供。两条 EXE 提示在核对固定 EXE、源文和完整 `push` 指令后改写指针立即数，不改原字符串、不新增函数钩子（实际触发可达性尚未完全闭合）。整个方案不修改安装目录中的 EXE 或 PAK，也不通过整包替换绕过 PDA 的加载／缓存路径。

## 离线宿主检查

构建完成后可运行自有离线宿主（传入绝对路径以避免 DLL 搜索路径歧义）：

```powershell
$Root = (Get-Location).Path
& "$Root/build/runtime/localization_host.exe" `
  "$Root/build/runtime/SecondSight.Localization.asi" `
  "$Root/build/locale-zh-CN/locale.bin"
```

宿主负责校验语言包、截断输入、字形标记边界、自有内存修改／恢复以及错误 EXE 身份拒绝。它不执行游戏内挂钩路径，输出 `HOST PASS` 不代表中文界面或 FusionFix 已通过实机验收。

## 完整内容收口后的隔离三合一副本

`tools/stage_poc.py` 会重新构建语言包与 ASI、运行自有离线宿主，再复制原版游戏、固定 FusionFix 与可选的 ReMade 高清输入。工具不启动游戏、不加载第三方 DLL，拒绝已有输出目录、输入／输出重叠及目录联接，并核对构建前后原安装与第三方输入的 SHA-256。

以下命令用于后续完整包构建（规范迁移时不执行）。请先确认满足[交付门槛](docs/FULL_LOCALIZATION.md)，并将 `$Package` 设为新的递增编号路径，避免覆盖已有的 012／013：

```powershell
# $Package 由交付轮指定，例如 dist/poc-zh-CN-NNN 中新的三位递增编号
python -X utf8 tools/stage_poc.py --game-root $Game --fusionfix-root FusionFix --remastered-root "ReMade With Second Sight Remastered Textures" --out $Package
python -X utf8 tools/stage_poc.py --verify --out $Package
```

- 013 已完成，后续重建必须使用更高编号，不覆盖既有包。输出必须是仓库 `dist/` 下的直接子目录，命名为 `poc-<locale>-NNN`。
- 省略 `--remastered-root` 可构建仅含 FusionFix + 汉化的对照包；HD 模式固定核对已评估的 5,111 文件完整清单摘要。013 起构建器将 4 个固定 SHA-256 的错贴候选副本移至非加载目录，不削弱输入校验。
- 可选参数 `--inherit-local $PreviousPackage` 会逐字节继承同一语言的较旧同级包中的本地存档与 `WindowMode=2` 配置，不改动注册表、原安装或上一版测试包。
- HD 模式保留 ReMade 的 `dinput8.dll`，将 FusionFix 自带的 UAL 原字节复制为 `dsound.dll`。Compatibility、FusionFix、本地化与默认加载的 GameplayTweaks 共四份 ASI 位于 `game/scripts/`；`dsound.ini` 开启诊断日志，未强制在 DLL 初始化阶段加载插件。所有高清材质均为真实复制，不使用硬链接或目录联接。
- 原版 EXE/PAK、FusionFix 二进制及输入配置保持原字节；输出配置仅将 `[MAIN] WindowMode` 从 `0` 改为 `2`（004 起默认无边框），前后校验值与覆盖记录写入清单。
- 测试包内附带 `TESTING.md`、`package.json`、原安装与高清输入清单、`Disable-Localization.ps1`、`Set-HD.ps1` 以及可单独停用的 [GameplayTweaks 模块](docs/MENU_TWEAKS_011.md)。新构建的 `game/profiles/` 初始为空，不自动复制个人存档。GOG 版可从 32 位注册表安装位置定位共享存档根目录，因此复制游戏文件不修改注册表，也不代表存档已完全隔离。手动启动与分层排查步骤见[完整三合一测试包说明](docs/INTEGRATED_TESTING.md)。

### 仅保留最近两个已完成的测试包

新包完整校验通过后，构建器按递增编号保留最近两个受管包。`tools/package_retention.py` 生成带清单校验值的清理计划，`tools/prune_test_packages.ps1` 在确认绝对路径位于仓库 `dist/`、无目录联接、清单与 EXE 身份一致且副本未在运行后再执行删除。清理计划保存在 `build/package-retention/<包名>/retention-plan.json`。

失败、未完成或无法识别的目录、外部输入与研究记录均不自动删除。保留规则按全局包编号排序，跨语言也应使用新的递增编号。删除旧包前会先另存存档、配置与日志并逐文件校验，仅已验证备份的受管旧包才进入清理。历史上 006 校验通过后删除了 004（9,233,301,740 字节），当时保留 005／006；当前目录保留 012／013，规范迁移未触发清理。旧 `build/poc-20261117/runtime` 在原记录中只读确认仍存在，对应清理未执行；研究证据不属于受管包保留目录。

`--verify` 仅检查清单文件与固定依赖，不运行游戏；手动修改配置或禁用模块后会报告差异，不代表实机故障。

### PoC 002 加载器历史证据

以下保留当时的回滚流程与验证命令，不代表 001／002 启动成功。001 已按两版保留规则删除，重做该历史实验需自行准备对应基线。003／004 的历史验证见下文；这些命令与旧测试计数仅适用于对应历史版本，新候选需单独检查。

```powershell
python -X utf8 tools/verify_integration.py prepare --baseline dist/poc-zh-CN-001 --package dist/poc-zh-CN-002 --out build/integration-002
python -X utf8 tools/verify_integration.py evidence --out build/integration-002
```

`prepare` 仅接受全新的证据目录；`evidence` 执行基线／修改校验与 Git Bash 回滚脚本，输出 `MODIFIED_FILE.json`（002 清单快照）、`DIFF_FILE.json`、`VERIFICATION.txt` 与 `ROLLBACK.sh`。回滚仅在不含游戏 EXE 的独立 DLL／数据夹具中禁用高清层，保留 FusionFix 与汉化，交付包仍保持三者启用；该文件状态不代表已验证的游戏行为。

## 中文 PDA 副本回滚证据

以下用于校验语言包构建时生成的 PDA 离线副本，**不是运行时安装步骤**。每轮请使用新的证据目录，`evidence` 会依次执行基线、修改、另一副本恢复与结果核对：

```powershell
$Evidence = 'build/poc-verification-local'
python -X utf8 tools/verify_poc.py prepare --game-root $Game --locale-build build/locale-zh-CN --out $Evidence
python -X utf8 tools/verify_poc.py evidence --out $Evidence
```

输出为 `MODIFIED_FILE.raw`、`DIFF_FILE.json`、`VERIFICATION.txt` 和可执行 `ROLLBACK.sh`。恢复只作用于 `ROLLBACK_TEST.raw`，修改产物保持不变。当前验证按构建 manifest 中冻结的 447 段目标及其字段执行（初始 PoC 的 4 个样本字段偏移为 `0x188C`、`0x1894`、`0x189C`、`0x18A4`，仅作历史定位），各轮均要求未选中字节与机器 ID 保持原样。

初始 PoC 历史记录位于 `build/poc-verification-20261117/VERIFICATION.txt`，基线／修改／恢复／回滚命令均退出 0。重复执行恢复前需重新准备独立测试副本，避免把已恢复副本误当作修改输入。

## 原始资源探针

以下是初始 P4CK/BS 格式实验，与运行时中文 PoC 独立。每次请指定新的 `$Out` 以避免覆盖既有证据：

```powershell
$Out = 'build/resource-probe-local'
python -X utf8 tools/assess_resources.py inventory $Out --game-root $Game
python -X utf8 tools/assess_resources.py prepare $Out --game-root $Game
python -X utf8 tools/assess_resources.py baseline $Out
python -X utf8 tools/assess_resources.py modified $Out
```

探针读取 `pak/arcade/l_103.pak` 内的 `data/strsspxe.bs`，仅在隔离副本中将 ID 850 从 `New Game` 改为 `Localization probe`，其余 6,525 个 ID 与 6 个封包成员保持原样。该实验仅验证变长回写与目录一致性，不证明游戏接受重建包。

输出包括 `BASELINE.pak`、`MODIFIED_FILE.pak`、`probe.json`、`DIFF_FILE.json`、`ROLLBACK.sh` 及清点报告，均留在被忽略的 `build/` 目录下；`prepare` 拒绝覆盖已有 `probe.json` 的目录。

从修改产物另复制一份，只恢复指定测试副本：

```powershell
Copy-Item -LiteralPath "$Out/MODIFIED_FILE.pak" -Destination "$Out/ROLLBACK_TEST.pak"
python -X utf8 tools/assess_resources.py restore $Out --target "$Out/ROLLBACK_TEST.pak"
python -X utf8 tools/assess_resources.py rollback $Out
```

也可以在 Git Bash 中运行等价的恢复脚本：

```bash
bash build/resource-probe-local/ROLLBACK.sh build/resource-probe-local/ROLLBACK_TEST.pak
```

恢复工具会核对目标文件名、目录与前后 SHA-256，仅将测试副本还原为原字节，同时保留修改产物；它不是面向任意安装目录的通用覆盖脚本。

## 历史检查点与发布记录

初始评估完成了 15 项合成测试、258 个 PAK 的结构检查与资源探针回滚，日志保存在本地 `build/assessment-20261117/VERIFICATION.txt`，摘要见[可行性评估](docs/ASSESSMENT_2026-11-17.md)。PoC 001 当时通过 **49 项合成测试**、MSVC x86 构建与离线宿主检查；语言包包含 32 条 BS、4 条 PDA、92 个字形和 6 张图集，299 个包内清单文件校验通过，原安装 305 个文件保持不变。这组检查未启动游戏，仅验证离线行为与文件状态。

每次构建均记录输入／产物 SHA-256、工具版本、修改字段、命令与退出码。仓库仅提交源码、原创译文和合成测试，不提交原版资产或完整隔离副本；正式发布前还需完成游戏内验收与[许可检查](LICENSING.md)。

PoC 002 引入了分离加载器、完整材质输入身份与最近两版保留流程；003 当时合成测试为 **84 项通过**。三方运行时共存仍待手动实机测试。

## PoC 003 启动兼容回归（历史）

构建额外输出 `SecondSight.Compatibility.asi` 与 `compatibility_host.exe`。打包前校验 4 处版本指令与 27 条直接签名；UAL 通过 `LoadExtraPlugins` 显式先初始化兼容适配器再加载原 FusionFix，原 EXE 与 FusionFix 磁盘字节不变。该适配与语言数据无关。

```powershell
$Root = (Get-Location).Path
& "$Root/build/runtime/compatibility_host.exe" "$Root/build/runtime/SecondSight.Compatibility.asi"
python -X utf8 tools/startup_compat.py preflight --exe "$Game/secondsight.EXE"
```

原始离线探针预期失败（23/27、退出 2），经原生适配器处理后的分析镜像为 27/27、退出 0；另一副本回滚后恢复原始字节与缺失签名，回滚命令退出 0。证据保存在 `build/startup-003/`，完整方法、地址、日志与局限见[启动兼容记录](docs/STARTUP_COMPATIBILITY.md)。这些命令不执行游戏指令；003 的手动测试反馈随后确认越过了加载故障，但在另一处纹理路径退出；004 的菜单／短 PDA 可见反馈见[已知问题](docs/KNOWN_ISSUES.md)。

## PoC 004 无边框策略与配置回滚（历史）

004 仅将输出 FusionFix 配置的 `MAIN.WindowMode` 改为 `2`，不改源码模块或第三方二进制。`tools/fusionfix_config.py` 保留其余字节，清单中的 `fusionfix_config` 记录输入／输出校验值与覆盖项。当时 94 项合成测试通过。

```powershell
python -X utf8 tools/verify_window_mode.py prepare --source FusionFix/scripts/SecondSight.FusionFix.cfg --out build/window-004
python -X utf8 tools/verify_window_mode.py evidence --out build/window-004
```

证据目录须尚不存在。BASELINE 退出 2（仍为独占全屏），MODIFIED／ROLLBACK 退出 0；回滚仅恢复独立配置副本，交付包保持无边框。失焦与退出原因详见[004 记录](docs/STARTUP_004.md)。

## 字体、名词表与标点检查

`locales/<locale>/font.json` 管理字体与许可依赖，`style.json` 管理编辑规则，`glossary.json` 管理术语，译文逐条声明 `text_kind` 与 `terms`。构建器先执行标点与术语检查再生成图集，manifest 记录四份编辑输入的校验值；`FONT-NOTICE.txt` 按当前语言字体配置自动生成，不再共用固定中文通知文件。

```powershell
python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/locale-editorial-005
python -X utf8 tools/verify_poc.py prepare --game-root $Game --locale-build build/locale-editorial-005 --out build/editorial-validation-005
python -X utf8 tools/verify_poc.py evidence --out build/editorial-validation-005
```

证据目录须尚不存在。该历史检查点通过 104 项测试；旧译文夹具触发两条句号错误，修订后检查通过。当时只生成了语言包与回滚证据，未更新 004 或另建完整副本，后续验收统一面向全量候选。

## 分目录译文与长 PDA（005 起采用）

菜单与 PDA 扩展目录位于 `locales/zh-CN/`，由 `poc.json.catalogs` 声明。每条新译文保存 `source_sha256` 与 `source_tokens`，构建时从固定原版还原源文并逐条核对，不提交完整英文提取池。需要导出本地双语审校稿时可运行：

```powershell
python -X utf8 tools/export_catalog.py --game-root $Game --locale zh-CN --out build/review-full-localization.json
```

输出路径须为被忽略的 `build/` 内的新路径。构建 manifest 保存实际译文快照与目录输入校验值，回滚验证直接读取快照，不依赖后续改动的源码译文。PDA 验证覆盖全部 447 个字段。

```powershell
python -X utf8 tools/inspect_renderer.py "$Game/secondsight.EXE" --self-test --output build/renderer-005.json
python -X utf8 tools/verify_poc.py prepare --game-root $Game --locale-build build/locale-zh-CN --out build/pda-evidence-005
python -X utf8 tools/verify_poc.py evidence --out build/pda-evidence-005
```

证据目录须尚不存在。005 的五处局部契约见[历史文本契约](docs/research/TEXT_CONTRACTS_005.md)，当前字体容量、自有 wrap、组合终端、调用者白名单与模板预算见[全量文本容量与消费边界](docs/research/FULL_TEXT_CAPACITY.md)，交付范围见[全量文本记录](docs/FULL_LOCALIZATION.md)。

## 007 原生指令错字回归

该阶段在依赖中固定了 `unicorn==2.1.4`。`build_runtime.ps1` 同步输出自有模块的 `.map`，回放工具直接从 MAP 定位已编译的三个批次钩子，不另写一套 Python 修复逻辑。仅将本地提供的原版 EXE 映射进离线 CPU 模拟器，不在 Windows 中启动、附加或操作游戏。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/runtime-007
python -X utf8 tools/replay_glyph_batches.py --exe "$Game/secondsight.EXE" --manifest build/locale-zh-CN/manifest.json --mode baseline --out build/glyph-007/native-baseline.json
python -X utf8 tools/replay_glyph_batches.py --exe "$Game/secondsight.EXE" --manifest build/locale-zh-CN/manifest.json --mode modified --asi build/runtime-007/SecondSight.Localization.asi --map build/runtime-007/SecondSight.Localization.map --out build/glyph-007/native-modified.json
```

基线预期退出 2 并精确重现截图错字，修改后退出 0。回放覆盖 6 个截图文本、六页交替、Latin／空格混排、裁剪、阴影与空遍历；普通批次补丁不延伸至记录模式，详见[原生文字批次研究](docs/research/TEXT_BATCH_007.md)。

为修复建立四件证据与独立回滚副本（`$Evidence` 须为新的 `build/` 子目录，先将修改前的 `src/localization.cpp` 保存为其中的 `BASELINE.cpp`）：

```powershell
python -X utf8 tools/verify_glyph_fix.py prepare --out $Evidence --game-root $Game --baseline-package dist/poc-zh-CN-006 --runtime build/runtime-007 --locale-build build/locale-zh-CN
python -X utf8 tools/verify_glyph_fix.py evidence --out $Evidence
```

证据脚本依次运行基线（预期退出 2）、修改（退出 0）、隔离回滚（退出 0）并回读全部产物。再次验证修改产物可单独使用 `modified` 子命令，不要对已回滚副本重复执行首次回滚。

## 首轮字幕离线调查与字号候选（历史）

以下命令在仓库根目录执行，`$Game` 沿用固定原版输入路径，未启动游戏或生成新完整包。构建产物为自有 ASI／宿主，语言包沿用冻结的 007。研究结论、候选校验值与未解决项见[首轮字幕调查记录](docs/research/SUBTITLE_008.md)。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/runtime-subtitle-008
python -X utf8 tools/inspect_dialogue_routes.py --game $Game --locale locales/zh-CN --out build/subtitle-008/voice-audit/dialogue-routes.json
python -X utf8 tools/inspect_integration.py --exe "$Game/secondsight.EXE" --fusionfix-source build/assessment-20261117/fusionfix_upstream/source_checkout --out build/subtitle-008/verification/integration.json
```

三条命令均退出 0：自有构建通过、五条源绑定及八处指令匹配、27 条固定 FusionFix pattern 的写区间与 18 处汉化补丁不重叠。最后一条命令要求已缓存的固定上游 Git 对象，工具拒绝将任意上游版本视为已审计版本。

字号回归四件产物需要新的 `build/` 证据子目录，并先将修改前的 `src/localization.cpp` 保存为其中的 `BASELINE.cpp`。该阶段执行命令如下（已有证据时请勿重复 `prepare`）：

```powershell
python -X utf8 tools/verify_subtitle_fix.py prepare --out build/subtitle-008/verification --game-root $Game --baseline-package dist/poc-zh-CN-007 --runtime build/runtime-subtitle-008
python -X utf8 tools/verify_subtitle_fix.py evidence --out build/subtitle-008/verification
```

BASELINE 子检查退出 1（固定字号，预期红灯），MODIFIED 退出 0（12/12 联合布局用例通过），ROLLBACK 退出 0（独立文件恢复 007 校验值，独立内存恢复旧布局），总 `evidence` 退出 0。真实编译的 `wrapHook` 在基线／修改／恢复阶段均保留，仅隔离字号两处补丁。GPU 提交、操作系统分配与现场状态是明确的合成边界，不等同于像素或游戏内验证。`ROLLBACK.sh` 仅针对命名夹具，再次运行 `evidence` 前须重新准备未恢复的独立夹具。

测试者提供的转储可用于只读检查（后续新增对白字幕不再依赖补充转储）。以下保留首轮调查的**未执行示例**，`$Dump` 指向测试者提供的具体路径，工具不启动或采集进程：

```powershell
python -X utf8 tools/inspect_subtitle_dump.py --dump $Dump --expected-candidate 007 --out build/subtitle-008/voice-audit/current-007.json
```

旧 006 转储已用同一工具读取并明确标为 `historical`，不拿其字段值推断 007 问题；缺失内存、模组身份不足或不匹配的主映像一律保持 `unknown`。

## 008 新增对白字幕与完整包

以下构建与红／绿／隔离恢复命令在仓库根目录执行，`$Game` 为固定原安装目录。下列目录现已存在，如需重新执行 `prepare`／`stage` 请更换新的证据目录与递增包编号，避免覆盖冻结产物：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/gameplay-captions/runtime-final
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/gameplay-captions/locale
python -X utf8 tools/verify_gameplay_captions.py prepare --out build/gameplay-captions/verification-final --game-root $Game --baseline-package dist/poc-zh-CN-007 --runtime build/gameplay-captions/runtime-final --locale-build build/gameplay-captions/locale
python -X utf8 tools/verify_gameplay_captions.py evidence --out build/gameplay-captions/verification-final
python -X utf8 tools/stage_poc.py --game-root $Game --fusionfix-root FusionFix --remastered-root "ReMade With Second Sight Remastered Textures" --out dist/poc-zh-CN-008
```

上述命令均退出 0；`evidence` 内 BASELINE=1（预期红灯）、MODIFIED=0、ROLLBACK=0。新增语音事件／绘制 33 项、过场几何 12 项全部通过；恢复副本回到 007 的 ASI／语言包校验值，原生行为恢复无新增字幕与固定像素字号。完整包内的 ASI 与 `locale.bin` 与上述冻结候选逐字节一致。

原生 ABI、事件语义与回放边界见[新增语音字幕研究](docs/research/GAMEPLAY_CAPTIONS.md)；包身份、完整命令结果与保留清单见[008 记录](docs/CAPTION_PACKAGE_008.md)。这些结果属于数据、离线资源与本地包校验，游戏内与正式发行验收仍未执行。

## 009 字幕与笔画验证

从仓库根目录使用固定 GOG 输入执行；另建候选目录时请选择递增编号，不覆盖既有包：

```powershell
python -X utf8 tools/build_locale.py --game-root $Game --locale zh-CN --out build/feedback-009/locale
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_runtime.ps1 -Out build/feedback-009/runtime
python -X utf8 tools/replay_caption_polish.py --exe "$Game/secondsight.EXE" --library build/feedback-009/runtime/SecondSight.Localization.asi --map build/feedback-009/runtime/SecondSight.Localization.map --manifest build/feedback-009/locale/manifest.json --out build/feedback-009/caption-modified.json
python -X utf8 tools/verify_font_polish.py --exe "$Game/secondsight.EXE" --locale build/feedback-009/locale/locale.bin --manifest build/feedback-009/locale/manifest.json --out build/feedback-009/font-modified.json
```

对白回放输出 `CAPTION POLISH PASS: 7/7; dump-route overlays=1; ready-voice panels=0`；最终 DDS 与原生 UV 检查输出 `FONT POLISH PASS: cell=32; lowered=True; gutters=True; UV=3/3`。首个离线对照为 008（两项均退出 1，预期失败），随后在隔离副本执行回滚，行为与 008 一致。详见[009 记录](docs/RENDER_POLISH_009.md)（仍为离线验证，非实机验收）。
