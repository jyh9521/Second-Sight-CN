# 原生字形渲染路径与接入演进

> [!NOTE]
> 本文保留最初的菜单、剧情字幕与 PDA 静态研究（第 1–8 节的原版地址与原始行为持续有效），并在开头汇总全量容量扩展后的演进边界。标为“初始 PoC”的旧容量（1,536 格 / 255 字节）仅作历史参考；当前完整扩展契约见[全量文本容量与消费边界](FULL_TEXT_CAPACITY.md)，005 局部改动见[005 文本契约](TEXT_CONTRACTS_005.md)。

## 演进概览（全量容量检查点）

- 字集含 1,958 字形，六页每页 32×32 格（共 6,144 格，避开 178／184 后 6,142 可用）；七处分页／行列指令经原字节核验，UV 按真实纹理尺寸归一化（006 阶段 512×512，后续 009 升至 1024×1024，012/013 升至 2048×2048）。
- 文本目录为 5,957 条 BS 与 PDA 68 页共 447 段；255 字节保留为默认 UI 消费者上限，长文与终端按契约分档，自有可写 wrap 另受每行 250 编码字节上限约束，14 条未定位旧文本延迟绑定。
- `ui-textures.json` 独立生成载入提示，`exe-texts.json` 管理“快速滚动”与“按钮不可用”两条防御性提示（消费者与容量已证，PC 触发可达性待闭合）。

## 证据与适用版本

| 项目 | 值 |
|---|---|
| 目标输入 | GOG `secondsight.exe`，x86，5,484,544 字节 |
| SHA-256 | `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda` |
| ImageBase | `0x00400000` |
| 分析工具 | pefile 2024.8.26、Capstone 5.0.7、原字节比对（REA `open_binary` 确认身份，Ghidra JDK 路径失效未运行） |
| 复现脚本 | `tools/inspect_renderer.py` |
| 证据等级 | **Verified**：静态字节与控制流；**High-confidence deduction**：接入方案；运行效果待实测 |

以下地址均为 VA，工具按 PE 节映射换算文件偏移。

## 1. Font Descriptor 表

表位于 `0x8BA7E0–0x8BA920`，共 10 项，每项 `0x20` 字节：

| 偏移 | 静态用途 | 说明 |
|---|---|---|
| `+00` | 资源路径指针 | 前 4 项 `impact`、`fontcaps`、`book`、`booklight`；后 6 项 `jpnfont1..6` |
| `+04` | 加载 flags | 最低字节 `0x80` 表示禁用；其余位控制场景选择 |
| `+08` | 字形 metrics 指针 | Latin 每项 10 字节；JPN 初始为 0 |
| `+0C` | 间距／字偶表指针 | 精确结构未全命名；JPN 初始为 0 |
| `+10` | 字形高度 | JPN 为 16，参与 draw、measure 与行距 |
| `+14` | 固定 advance | JPN 为 16，参与 measure 与 draw 推进 |
| `+18` | 间距调整参数 | JPN 为 1 |
| `+1C` | 运行时纹理 handle/index | 初始 `0xFFFFFFFF`，绑定资源记录 `+14` |

JPN 描述符起于 `0x8BA860`，六个 flags 地址为 `0x8BA864 + n * 0x20`（`n=0..5`）。仅将 `9F 00 00 00` 改为 `1F 00 00 00`（清除 `0x80` 禁用位，沿用 `book` 的场景位集合），路径指针必须指向插件持久内存。

## 2. 资源加载与生命周期

```text
0x544A80 → 0x610510（筛选 descriptor）
          → 0x4A0130（登记 type=3 纹理资源记录）
          → 0x49F500（按来源/偏移排序）
资源队列 → 0x49FA5C → 0x413A60（.raw 改为 .dds）
          → 0x49DDF0（大小）
          → 0x49DD70（PAK 内存缓存指针）
          → 缓存未命中：分配内存 + 0x49E4E0（读取）
          → 0x4133B0（创建纹理）
0x611840（resolve）→ 0x49F850（查记录）→ descriptor.texture = record[+14]
```

`0x49E490` 在 PAK 未命中时返回 0 仅作排序键，`0x4A0130` 仍会登记记录；因此可在 `0x49DDF0` / `0x49E4E0`（首条指令均为 5 字节 `A1 D0 0F 91 00`）仅对自有资源路径返回大小与 DDS 数据，其余路径走原 trampoline，无需重打 PAK。

**启用顺序关键**：必须在首次 enqueue 前就绪全部路径、DDS 数据与读取钩子，再清除 flags——`0x611840` 直接解引用 `0x49F850` 返回值的 `+14` 无空指针检查，缺页会导致崩溃。切勿手动释放引擎创建的纹理 handle。

## 3. Mode、Style 与 FusionFix 边界

| 地址 | 类型与作用 |
|---|---|
| `0x9E88A0` | `int32_t`，JPN / 自定义字形 mode |
| `0x9E88A4` | `int32_t`，当前 style index |
| `0x9E88A8` | 当前 descriptor 指针 |
| `0x9E88AC` | 当前 style 记录指针（表基址 `0x8BA920`，步长 `0x1C`） |
| `0x6103F0` | `int __cdecl SetMode(int)`，返回旧 mode |
| `0x610590` | `int __cdecl SetFont(int)`，返回旧 style |

`SetFont` 在 mode 非零时将当前 descriptor 设为 JPN 第一页，因此设置 mode 后必须重新 `SetFont`。最小接入仅替换 `0x611885` 的原 `E8 66 EB FF FF` 调用：

```cpp
int __cdecl OnFontModeReset(int /* original argument is zero */) {
    auto setMode = reinterpret_cast<int (__cdecl*)(int)>(0x6103F0);
    auto setFont = reinterpret_cast<int (__cdecl*)(int)>(0x610590);
    const int previous = setMode(1);
    setFont(*reinterpret_cast<const int*>(0x9E88A4));
    return previous;
}
```

FusionFix 已挂钩 `0x612BC0` 与 `0x613330` 调整 HUD 文字坐标，本方案避开这两个入口，改在下层 marker 分支与资源／BS 入口接入。

## 4. 专用字形前导符 `0x1F`

原生 `0x610680` 跳过首字节逗号后，会一直读取所有连续十进制数字并只保留末四位（例如 `,00015` 会被解析为 glyph 15 而非 glyph 1 + `'5'`），且开启 mode 后未翻译英文中的逗号也会被误解析。

因此改用 `0x1F + 四位十进制 ID`，并对所有可见译文字符（含数字与标点）编码，保留空格、TAB、LF 与已验证原生控制码。同步将以下六处 `3C 2C` 替换为 `3C 1F`：

| VA | 路径 |
|---|---|
| `0x610A96` | measure |
| `0x6119F3` | count |
| `0x611A59` | substring |
| `0x611D1B` | wrap 当前 token |
| `0x611D58` | wrap 后续标点 token |
| `0x612561` | draw |

全量扫描 `l_103.pak` 的六语言 BS（每份 6,526 项）均未出现裸 `0x1F`，`0x8BACA8` 的 128 项高位字节重映射表亦不输出 `0x1F`。

## 5. 计数、Substring 与换行

`0x6119D0`（`int __cdecl(const char*)`）与 `0x611A30`（`const char* __cdecl(const char*, int)`）原实现存在静态缺陷：parser 更新栈上 cursor 后未重载到 `ESI`，循环仍每次仅步进 1 字节，导致多字节 token 按字节计数、`substring` 可能落在 token 中间。两函数首两指令均为 **6 字节** `51 A1 A0 88 9E 00`（建 trampoline 时不能只复制 5 字节）。

- 初始 PoC 整体替换两个入口以按 token 步进 5 字节（005 起按键展开改用自有缓冲，全量阶段 wrap 也已另行接管）。
- wrap 在 `0x611D1B` 自行拷贝 marker 与数字，且对字形 ID `0xB2`（178）与 `0xB8`（184）保留“与前一个 token 合并”的日文标点规则，故字集分配跳过 178／184。
- UI 路径 `0x4BEAA6..0x4BEAC4` 先做 255 字节 bounded-copy 并在 `+0xFF` 写 NUL，随后才调用 count；这是默认 255 字节上限的来源。

## 6. Atlas、缩放与混排

原版按 `id >> 8` 选页、`id & 0xF` 选列、`(id & 0xFF) >> 4` 选行（6 页共 1,536 格）；全量扩展改为 `id >> 10` 选页、`id & 1023` 选格、低 5 位选列、右移 5 位选行（6,144 格）。JPN 缩放系数为 `LatinDescriptor.height / JpnDescriptor.height * 0.87`（常量位于 `0x7DE438`），measure 与 draw 共用同一公式。未翻译 ASCII 仍正常走 Latin descriptor 路径。

## 7. BS 指针表接入

`0x43E560` 加载 BS（`0x90A338` 基址、`0x90A33C` 尺寸、`0x875E80` 语言序号），`0x43E650..0x43E661` 将 6,526 个偏移转为指针。钩住 `0x43E663`（原字节 `E8 18 20 10 00`，目标 `0x540680`）：

```cpp
void __cdecl OnStringTableReady() {
    // Validate active language and supported IDs before replacing pointers.
    auto table = *reinterpret_cast<const char***>(0x90A338);
    ApplyValidatedOverrides(table);  // Pointers owned by the ASI for its lifetime.
    reinterpret_cast<void (__cdecl*)()>(0x540680)();
}
```

必须**先替换指针再调用 `0x540680`**，否则后者缓存的按键名称会保留旧英文；且每次 BS 重载都需重新应用（引擎会复用原分配区）。

## 8. 复现命令

```powershell
python -X utf8 tools/inspect_renderer.py --self-test
python -X utf8 tools/inspect_renderer.py "C:\Program Files (x86)\GOG Galaxy\Games\Second Sight\secondsight.exe" --disassemble --output build/assessment-20261117/native/renderer-static.json
```

通过时输出 `RESULT static renderer inspection PASS; original SHA256 unchanged; game not executed`（退出码 0），不改写游戏目录或启动游戏。
