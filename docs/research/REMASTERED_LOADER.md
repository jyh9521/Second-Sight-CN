# ReMade 材质加载器：离线静态兼容性分析

本页仅分析本地 ReMade `dinput8.dll` 的二进制字节、导入导出与静态调用链，未执行 `LoadLibrary`、未启动游戏或安装模组。以下地址均为 DLL 首选基址下的 VA（非游戏 EXE 地址）。

## 输入身份与证据

| 项目 | 实测值 |
|---|---|
| 文件路径 | `ReMade With Second Sight Remastered Textures/dinput8.dll` |
| 文件大小 | 620,544 字节 |
| SHA-256 | `8aa884f7a6f4a4fa5294f457c0480149dc684479c9adbd8617c14c539d47f947` |
| 类型 / 首选基址 | x86 PE32 DLL / `0x10000000` |
| PE 入口 | `0x1004F4D3`（CRT dispatcher 调用 `0x1000F530`） |
| 导出函数 | 仅 `DirectInput8Create`（VA `0x1000F450`） |
| 分析工具 | pefile 2024.8.26、Capstone 5.0.7（REA 确认身份，未运行 Ghidra） |

本地详细证据位于 `build/remastered-assessment-20261117/native/loader-static.json` 与 `loader-focused-disassembly.txt`。

## 1. 根目录 `dinput8.dll` 同名冲突

`DirectInput8Create`（`0x1000F48E..0x1000F4DB`）直接通过 `GetSystemDirectoryA` 拼接 `\dinput8.dll` 加载系统库并转发参数，不包含本地 `dinput8_original.dll` 或 ASI 扫描逻辑。

`DllMain`（`0x1000F530`）在 `PROCESS_ATTACH` 时依次执行：保存模块句柄并禁用线程通知 → 调用 `AllocConsole` 重定向 stdout/stderr → 初始化 detour 管理器并加载 `d3d9.dll` → 对 `Direct3DCreate9` / `Direct3DCreate9Ex` 安装钩子。因此直接覆盖根目录 Ultimate ASI Loader 会导致 FusionFix 与汉化模块失去加载入口（后续 PoC 002 起改为保留 ReMade 的 `dinput8.dll`，将 UAL 改名复制为 `dsound.dll`）。

## 2. D3D9 钩子与 FusionFix 交叉点

| 模块地址 | 目标与行为 |
|---|---|
| `0x1000F5BC..0x1000F5F0` | `Direct3DCreate9` / `Direct3DCreate9Ex` |
| `0x10007ED0`、`0x10007F20` | `CreateDevice` / `CreateDeviceEx` |
| `0x10006BA0`、`0x10006C00` | 创建设备前清除 `BehaviorFlags` 的 `0x10` 位 |
| `0x10007CB0..0x10007EB4` | 挂钩 `Reset`、`Present`、`EndScene`、`SetTexture` 及多项绘制／shader／状态方法 |
| `0x1000A2C0..0x1000A347` | `GetCursorPos` / `SetCursorPos` 钩子 |
| `0x1000AD90` | 窗口按键／输入转发与覆盖层处理 |

`.text` 线性反汇编中未发现指向游戏地址空间 `0x00400000..0x00AFFFFF` 的绝对内存操作，但固定版本 FusionFix 的 [Renderer.ixx](https://github.com/ThirteenAG/WidescreenFixesPack/blob/7bce79ffaeee61f95db59a68b35a150cd8644223/source/SecondSight.FusionFix/Renderer.ixx) 同样通过 `D3D9Options::HookCreation()` 挂钩设备创建、每帧回调、Reset 与光标，因此两者在 D3D9 与输入层存在共享交叉点，需实机验证。此外，模块静态导入 32 位 `d3dx9_43.dll` 与 `XINPUT1_3.dll`（含 ordinal 2、4）。

## 3. `tex_XXXXXXXX` 纹理键算法

关键函数 `0x10007630` 的计算链：

```text
D3DXSaveTextureToFileInMemory(&buffer, 3, texture, NULL)   # D3DXIFF_PNG = 3
    ↓
buffer->GetBufferSize() / GetBufferPointer()
    ↓
32-bit FNV-1a（初值 0x811C9DC5，乘数 0x01000193）
    ↓
Remaster_Textures/tex_%08X.dds（优先）或 .png
```

```python
def replacement_id(d3dx_png_bytes: bytes) -> int:
    value = 0x811C9DC5
    for byte in d3dx_png_bytes:
        value = ((value ^ byte) * 0x01000193) & 0xFFFFFFFF
    return value
```

参考微软文档：[D3DXIMAGE_FILEFORMAT](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3dximage-fileformat)、[D3DXSaveTextureToFileInMemory](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3dxsavetexturetofileinmemory)。由于哈希输入是 D3DX 序列化生成的 PNG 字节，用 Pillow 重新编码或直接对 DDS 计算哈希都无法替代实际命中判定；且中文字库进入 D3D9 后同样经过 Stage 0 拦截，需实机确认无碰撞。

## 4. 拦截范围、默认行为与热键

- `0x1000A870`（`SetTexture`）仅收集 **Stage 0、Type 3 的 2D 纹理**，未读取 `GetLevelDesc().Usage` 排除 `D3DUSAGE_RENDERTARGET`。
- `0x100940C0` 初始为 `01`（纹理替换默认开启），调试覆盖层默认关闭。
- `0x100086B0`（`Present`）每帧最多对待处理队列中的 3 张纹理执行序列化／哈希／磁盘查找，相对路径固定为当前工作目录下的 `Remaster_Textures/`。
- `0x1000AD9C..0x1000AE08` 处理 `WM_KEYDOWN`：`Insert` 开关覆盖层、`Home` 开关纹理替换、`End` 开关绘制调试。
- 加载 DDS 优先走 `D3DXCreateTextureFromFileExA`，失败时回退到自定义 DDS/DX10 解析分支（含 BC1/2/3、ATI1/2、BC7U 等 FourCC 路径）。

## 5. 缓存生命周期与 8K 内存边界

| 容器地址 | 追踪到的生命周期 |
|---|---|
| `0x10099D48`（本帧可见原纹理集合） | `SetTexture` 首次加入时 `AddRef`，`Present` 末尾 `0x10006930` 逐项 `Release` 并清空（逐帧平衡） |
| `0x10099DC8`（原纹理指针 → 替换纹理映射）与 `0x10099D68`（已处理集合） | 替换成功后持久持有；仅覆盖层 **Reload All Replacements**（`0x10009B80..0x10009BA4`）显式逐项 `Release` 并清空 |
| `0x10099DE8`（render-target / 绘制统计） | `0x100073E0` 超过 300 帧未使用后回收 |

`Reset` 钩子（`0x1000A270`）未清空替换映射与已处理集合，且设备 detour 表未挂钩纹理对象 `Release`。结合原版 GOG EXE 未开启 `LARGE_ADDRESS_AWARE`（`Characteristics=0x010E`）以及单张 8192×8192 DXT5 完整 mip 链压缩载荷达 85.3 MiB，跨场景内存累积与指针复用风险仍需实机长时间测试验证。
