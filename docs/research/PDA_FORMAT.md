# PDA 资源格式与离线重建

本文记录 PC 版 `data/pdaps_?.raw` 的静态结构分析与离线重建接口。以下 EXE 地址均为虚拟地址（ImageBase `0x400000`），文件偏移均相对 RAW 文件开头计算；本次分析未启动游戏，运行时中文显示需手动验收。

## 固定输入身份

| 输入 | 大小（字节） | SHA-256 |
|---|---:|---|
| `secondsight.EXE` | 5,484,544 | `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda` |
| `pdaps_a.raw` / `pdaps_e.raw` | 79,622 | `f684ffe987026172b5a69f82e11ee6426190bf629939596cad3f6571b098f6d7` |

## 二进制结构

所有整数为小端（little-endian），文件无已知魔数，修改前必须校验源 SHA-256 与原文。

### 32 字节头部

| 偏移 | 类型 | 用途 | a/e 原值 |
|---|---|---|---:|
| `0x00` | `u32` | 页面／组描述表偏移 | `0x20` |
| `0x04` | `u32` | 索引表偏移 | `0x1CDC` |
| `0x08` | `u32` | 图像描述表偏移 | `0x1DE0` |
| `0x0C` | `u32` | 内部标识符指针表偏移 | `0x240` |
| `0x10` | `u32` | 页面／组数量 | 68 |
| `0x14` | `u32` | 索引项数量 | 65 |
| `0x18` | `u32` | 图像数量 | 10 |
| `0x1C` | `u32` | 内部标识符数量 | 101 |

前四项偏移及页面、图像、标识符数量由原生重定位函数 `0x5804E0–0x58060F` 直接访问；索引项位域语义未完全命名，工具逐字节保留。

### 页面、行与内容段

```text
Page[page_count], stride = 8
  +0 u32 row_count
  +4 u32 rows_offset

Row[row_count], stride = 8
  +0 u32 segments_offset
  +4 i16 segment_count
  +6 u16 metadata                # 未解读原字段，原样保留

Segment[segment_count], stride = 8
  +0 u32 value
  +4 i32 tag
```

`tag` 规则（反汇编依据：`0x580565`/`0x58058C` 按 `i16` 读段数，`0x580572–0x58057C` 仅对 `-3` 跳过重定位）：

- `-3`：`value` 为不重定位数值（非字符串，实档见 `0x10` 等值）。
- `-2`：`value` 指向图像描述表中的 8 字节记录（每份资源各 10 处引用，非空字符串）。
- 其他值：`value` 指向 NUL 结尾显示字符串（`0` 为空指针）；`-1` 常见于普通文本，非负值疑似关联链接。

### 其他表与不透明区域

- **索引表**：`u32[index_count]`，如 `0x00040036` 含高位标志，不按纯页号改写。
- **图像表**：每项 `u32 runtime_or_unknown; u32 image_offset`（原首字段为 0，重定位第二字段后交 `0x413A00`）。a/e 的 10 份图像数据位于 `0x1E30 + i * 0x1410` 至 `0xE6D0`，工具原样保留全部字节。
- **内部标识符表**：`u32[identifier_count]` 指向 NUL 结尾机器 ID（a/e 池起于 `0x13278`），与显示文本隔离，不开放翻译。

## 稳定结构定位与初始任务页示例

工具按零基坐标生成 `pNNN.rNNN.sNNN`（page / row / segment）。以下四项（`tag = -1`）为初始 PoC 选用的 Isolation 任务页定位：

| 结构 ID | 指针字段偏移 | 原字符串偏移 | 原文 | 初始 PoC 示例 |
|---|---|---|---|---|
| `p055.r000.s000` | `0x188C` | `0x11D7B` | Objectives | 任务目标 |
| `p055.r001.s000` | `0x1894` | `0x11D86` | Isolation | 隔离 |
| `p055.r002.s000` | `0x189C` | `0x11D90` | Escape. | 逃离。（现行已改为“逃离”） |
| `p055.r003.s000` | `0x18A4` | `0x11D98` | Get out of the isolation cell. | 离开隔离室。（现行已改为“离开隔离室”） |

最后一项长 30 字节（`[0x11D98, 0x11DB6)`，NUL 在 `0x11DB6`）。

## 离线重建接口（`tools/pda_resources.py`）

- `PdaResource(data)`：解析头部、指针表、显示段、标识符与图像引用，严格校验边界、对齐、表重叠与终止符。
- `rebuild(replacements, expected_sha256=..., glyph_marker=...)`：校验源 SHA-256 与原文，按指针字段顺序追加新字符串并仅更新选中 4 字节指针；无改动时逐字节一致。
- `replace(replacements, glyph_marker=...)`：供外层已固定资源版本的构建器调用。

共享同一原字符串的多个指针可独立翻译；多个结构 ID 共用同一指针字段时须同时列出且目标一致。工具严格保序比对 C0 控制码、`0x7F`、`0x0B + opcode`（实档见 `E/J/I/G/2/4/K`）、printf 与花括号占位符；使用自定义字形前导符时须显式传入 `GlyphMarker`：

```python
from pda_resources import GlyphMarker, PdaResource, Replacement

source = original_path.read_bytes()
pda = PdaResource(source)
result = pda.rebuild(
    {segment_id: Replacement(expected_original_bytes, encoded_target_bytes)},
    expected_sha256=verified_source_sha256,
    glyph_marker=GlyphMarker(prefix=b"\x1f", digits=4, max_id=atlas_glyph_count - 1),
)
output_path.write_bytes(result)  # 必须写入隔离副本路径
```

命令行用法（不覆盖既有输出）：

```powershell
python tools/pda_resources.py inspect SOURCE.raw --output build/pda-inspect.json
python tools/pda_resources.py rebuild SOURCE.raw replacements.json build/pda-modified.raw
python -m unittest discover -s tests -p test_pda_resources.py -v
```

替换清单格式为 `format=second-sight-pda-replacements-v1` 的 JSON，含 `source_sha256`、`replacements`（`id` / `expected_hex` / `replacement_hex`）与可选 `glyph_marker`（`prefix_hex` / `digits` / `max_id`）。

## 运行时加载与接入证据

1. `0x5822C0` 选择语言，`0x58230B` 调 `0x49FF40` 注册 PDA 资源。
2. `0x49FF46` 先调 `0x49F580` 查缓存，未命中才在 `0x49FF74` 调 `0x49E490` 查询大小（不统一走 `0x49DDF0`）。
3. `0x583BAC` 调 `0x49F580` 遍历 `0x915A58` 资源记录表（无读盘），`0x583BB1` 取 `+0x10` 内存指针，`0x583BB5` 调原重定位函数 `0x5804E0`，`0x583BBD` 将结果写入 `0x965208`。

因此不能仅拦截底层文件读取；最小接入点是 `0x583BB5`（原字节 `E8 26 C9 FF FF`，`cdecl`，`[esp+4]` 为基址，返回值 `EAX` 同基址，调用方随后 `add esp, 0x14`）。wrapper 先执行原重定位一次（不可对同一数据重定位两次），再校验字段与原文并将显示指针替换为模块持有的持久译文指针，无需打包整份 PDA 图像或修改机器 ID。

## 六语言离线往返校验结果

| 语言变体 | 页面数 | 显示段数 | 内部 ID 数 |
|---|---:|---:|---:|
| `a` / `e` | 68 | 447 | 101 |
| `f` | 68 | 455 | 101 |
| `g` | 68 | 451 | 101 |
| `i` | 68 | 453 | 101 |
| `s` | 68 | 454 | 101 |

全部六份原版资源均通过解析与无改动逐字节往返；合成测试覆盖增长、别名独立性、共享指针冲突、坏边界／终止符、控制码、marker 范围及图像／ID 保留。运行时长文折行、链接跳转与多模组共存仍待手动实机验收。
