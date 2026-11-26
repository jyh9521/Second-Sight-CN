# 《Second Sight》汉化可行性评估（2026-11-17 历史快照）

> [!NOTE]
> **历史快照**：本文记录 2026-11-17 首次静态评估时的状态，不代表当前项目进度。此后项目已建立 Git 历史并完成了离线 PoC 与全量首轮汉化；当前最新状态见 [README.md](../README.md) 与[完整三合一测试包说明](INTEGRATED_TESTING.md)。

日期：2026-11-17 · 评估对象：本地 GOG PC 原版游戏及目录提供的 FusionFix。

## 总体结论

**值得立项。资源与文本层可行性较高，中文显示与 FusionFix 共存是主要技术风险，整体按中高难度工程规划。**

推荐路线：**保留原版 FusionFix + 独立本地化模块 + 结构化语言数据**，不在首阶段分叉维护整套 FusionFix，也不盲目先做全量翻译；若后续确证必须与 FusionFix 修改同一入口，再做小型集成模块。

本评估阶段仅完成静态分析、格式验证与隔离副本实验，未启动游戏，也未向原安装目录写入任何补丁。

## 1. 初始项目与版本基线

- 评估前本地目录为本地化工程模板，`src/`、`tools/`、`tests/`、`locales/zh-CN/` 仅含占位文件，尚未初始化 `.git`；当时 [GitHub 项目页](https://github.com/jyh9521/Second-Sight-CN) 为空仓库。
- 原版 EXE：5,484,544 字节，x86，文件版本 `0,10,0,0`，SHA-256 `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda`。
- 原游戏目录自带 GOG Input wrapper `dinput8.dll`（1.0.0.5195，SHA-256 `6c059a19692ac72a8b11b4972f67d1afc6765092181a8bacf539345a08abe65e`）；安装器必须明确处理其与 UAL 的同名冲突。

## 2. 已确认的资源与文本结构

| 模块 | 扫描结果 | 初步判断 |
|---|---|---|
| 外层封包 | 258 个 `P4CK` PAK，24,930 个目录条目，15,083 个不同成员名，总计 929,239,032 字节 | 已全量校验目录、文件名与载荷边界，无外层加密障碍 |
| 主文本 | `data/strsspxe.bs` 等 6 个语言／地区变体，出现在 `pak/arcade/l_101.pak` 与 `l_103.pak` | 两包同名文本逐字节一致；运行时加载优先级待确认 |
| 主文本结构 | 6,526 个小端 `u32` 偏移，后接 NUL 结尾字符串池 | EXE 加载器同样以 `0x65F8` 为偏移表长度，静态交叉印证 |
| 英文规模 | 6,425 个非空 ID；5,484 个不同非空字符串；约 36,738 个英文词元 | 含复用、未使用、调试与跨平台遗留项，不等于最终翻译量 |
| PDA / 任务资料 | `data/pdaps_[aefgis].raw`，含任务目标、人物、武器等可读内容 | 每个后缀在 17 个剧情包重复，a/e 内容相同；需专用结构解析 |
| 常规字体 | `impact`（256×256）、`book` / `booklight`（128×256），均为 DXT3 DDS | 分别有 19 / 20 / 19 份，同名各份 hash 一致 |
| 日文字库 | EXE 引用 `jpnfont1`～`jpnfont6`，全量 PAK 中未发现对应成员 | 仅有代码线索，非现成可用字库 |
| 脚本 / 过场 | VM 脚本、41 份 `csinfo.txt` 等 | `csinfo.txt` 为场景／动作清单，不能直接当作字幕翻译 |

主文本与 PDA 可能重叠，不能直接相加估算工作量；相同原文也不应自动合并 ID。英文池已确认含 `0x09`、`0x0A`、`0x0B` 控制字节，编辑源使用 UTF-8，运行时编码必须由构建器转换。

## 3. 中文显示：核心风险与静态线索

### 已验证的静态代码

- 普通绘制路径以单字节查表为主，Windows 宽字符 API 导入不代表正文支持 Unicode。
- 日文字形路径识别“逗号 + 十进制字形编号”，并非 UTF-8 解码器。
- 字形按高位选页、低位选 16×16 网格，6 页名义容量为 **1,536 字位**。
- 绘制与宽度计算分支中均存在该特殊路径，具备复用价值。
- 日文字体描述符 `flags=0x9F` 会被初始化加载跳过，且初始化调用将模式变量设为 0。
- PC 字体加载器会把 `.raw` 资源名自动转为 `.dds`。

### 推论与待验证项

优先激活并扩展原有字形编号路径比从零重写渲染器更稳妥，但 1,536 字位既未实测也不足以覆盖完整中文，需验证编号边界、逗号／数字歧义、字宽、行高、分页、换行、截断及全部调用者。静态证据保存在 `build/assessment-20261117/native/`（REA 确认了目标身份，因 JDK 配置失效未运行 Ghidra，反汇编均来自 pefile／Capstone）。

## 4. FusionFix 兼容路线

### 本地固定版本

- `SecondSight.FusionFix.asi`：`13.11.2026.1802-7bce79f`（GitHash `7bce79f`，SHA-256 `939d0bbc6dacca73b4323fa018ba11d04a87dde5073e795b5914db85d6158430`）
- `dinput8.dll`：Ultimate ASI Loader `10.0.2`；Hub `0.1.9.25`
- 对应[源码提交 `7bce79ffaeee61f95db59a68b35a150cd8644223`](https://github.com/ThirteenAG/WidescreenFixesPack/tree/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix)

### 已核实边界

- cfg 的 `TextLanguage` 仅控制 FusionFix 设置界面，不是游戏正文语言开关。
- FusionFix 的开发者覆盖层字体与游戏 BS/PDA 字库无关。
- 原 EXE 的 `0x612BC0`、`0x613330` 已被 FusionFix 用于文字／HUD 坐标调整，汉化不能盲目覆写这两个入口。
- 仅观察到 `InitializeASI`、`AsiSettings_GetApi` 导出，尚无稳定的外部本地化 API；源码中亦无现成 BS/PDA/PAK 覆盖机制。
- UAL 的整文件重定向不理解 P4CK 内部成员；若汉化模块自行持有 D3D9 纹理，还需协调设备 Reset 重建。

### 方案对比

| 方案 | 评价 | 采用条件 |
|---|---|---|
| 同一 UAL 加载原 FusionFix 与独立 locale ASI | **首选**：职责清晰、易升级与回滚 | 避开已接管入口，或验证链式调用与加载时序 |
| 为 FusionFix 加小型本地化集成模块 | 备选：便于协调共享渲染／宽度入口 | 独立插件确有不可消除的双钩冲突，且固定上游提交 |
| 整套 fork 并长期维护全部修复 | 暂不优先 | 存在长期维护需求且上游路线不适用 |
| 仅改贴图或设 `TextLanguage=zh` | 不可行 | 不能作为完整中文方案 |

## 5. 隔离副本资源实验

在 `pak/arcade/l_103.pak` 隔离副本中，将 `data/strsspxe.bs` 的 **ID 850** 由 `New Game` 改为 `Localization probe`：

- 15 项合成单元测试与全部 258 个原版 PAK 结构校验通过。
- 无改动回写逐字节一致；变长回写仅变更 1 个 ID，其余 6,525 个 ID 与另外 6 个 PAK 成员保持不变。
- 执行 `ROLLBACK.sh` 恢复独立副本并验证逐字节一致，修改产物保留，原安装未动。
- 产物位于 `build/assessment-20261117/`（`MODIFIED_FILE.pak`、`DIFF_FILE.json`、`VERIFICATION.txt`、`ROLLBACK.sh`）。

## 6. 当时规划的实施顺序

1. **最小中文 PoC**（建议预留 2–5 个工作日研究窗口）：固定基线、确认加载路径，跑通中文菜单、短字幕、PDA 与中英混排。
2. **渲染与兼容**：优先扩展原字形路径，测试 FusionFix HUD／过场、4:3／16:9／超宽及多分辨率。
3. **工程化工具链**：补齐 PDA 解析、稳定 ID、源绑定、控制码校验与字形覆盖，通用工具支持 `--locale`。
4. **内容生产与全流程 QA**：主文本约 3.7 万英文词量级，按多周工程安排翻译、人工校对与通关测试，发行差分／构建器而不分发完整游戏文件。

## 7. 证据索引

- `tools/assess_resources.py` / `tests/test_assess_resources.py`：P4CK/BS 解析、隔离回写与 15 项合成测试。
- `build/assessment-20261117/`：`inventory.json`、`pak_inventory.json`、`font_resource_inventory.json`、`native/NATIVE_FINDINGS.md`、`native/FONT_STATIC_EVIDENCE.txt`、`FUSIONFIX_ASSESSMENT.md`、`VERIFICATION.txt`。
- 参考交叉核对：[PAK_P4CK 格式脚本索引](https://mirror.aluigi.org/quickbms_list.php?folder=xentax_cs)（仅作对照，未复制代码）。
