# GitHub Actions 目录门禁失败与修复记录

## 失败原因确认

持续收到的 GitHub Actions 构建失败邮件触发了本次排查。核对工作流运行、job、step 与完整日志后确认：失败发生在严格译文目录门禁，**并非 C++ 编译失败**：

| 运行 | 源码提交 | 工程 job（`offline`） | 目录 job（`catalog-acceptance`） |
|---|---|---|---|
| [44050722902](https://github.com/jyh9521/Second-Sight-CN/actions/runs/44050722902) | `a74c4b3be5c721cf287e2d9a632c255a599c115c` | `133927552542`，success | `133927553070`，failure |
| [44037912405](https://github.com/jyh9521/Second-Sight-CN/actions/runs/44037912405) | `af73f71f47e361179f252bb1601eadd5abc9976f` | `133885167524`，success | `133885166632`，failure |

两次失败的命令均为：

```powershell
python -X utf8 tools/translation_checks.py --locale-dir locales/zh-CN
```

远端日志输出：

```text
EDITORIAL FAIL: errors=51; punctuation + glossary; no game execution
##[error]Process completed with exit code 1.
```

注：同一命令在本地直接运行 Python 返回退出码 **2**，GitHub PowerShell step 包装后上报退出码 **1**，两者分别如实记录。

这 51 项发现全部来自逐句标点审计（45 处明确句号问题与 6 处语境待审，涉及 27 条记录）。中文标点唯一以 [STYLE.md](../locales/zh-CN/STYLE.md) 为准；排查处理原则是修正译文数据或补齐有证据的精确语境记录，不通过 `continue-on-error`、删除 job、关闭通知或宽泛豁免来掩盖失败。

## 修复策略

本次修复保留 [.github/workflows/offline.yml](../.github/workflows/offline.yml) 中的工程与严格目录两个 job，未改动编译参数或放宽检查级别。日志中另有旧版 `checkout`／`setup-python` 的 Node 运行时弃用警告，它未导致工程 job 失败，与本次目录数据问题分开处理。

## 远端恢复验证

目录修复提交 `64c0e7501755d0bfed407cee5eb206f66b04cde6` 触发的运行 [44057388724](https://github.com/jyh9521/Second-Sight-CN/actions/runs/44057388724) 全部通过（**success**）：

| job | ID | 结果 |
|---|---|---|
| `offline` | `133950138196` | success：241 项测试、文档／覆盖检查、MSVC 构建及合成宿主全部通过 |
| `Strict catalog gate` | `133950138871` | success：`EDITORIAL PASS: errors=0; punctuation + glossary; no game execution` |

具体修订见[严格目录句末校验修复](EDITORIAL_REPAIR.md)。本次通过仅绑定该提交，后续运行时改动仍需核对各自对应的新 Actions 运行结果。

## 本地证据位置

本地 `build/ci-repair/`（不提交到 GitHub）保存了原始查询与日志：

- `runs-before.json`：修复前最近 10 次运行状态
- `jobs-44050722902.json`、`jobs-44037912405.json`：失败 job／step 详情
- `job-133927553070.log`、`job-133885166632.log`：失败 job 原始日志
- `catalog-baseline.json`：本地复现命令、输出与退出码
- `run-44057388724.json`、`jobs-44057388724.json` 及对应两份 job 日志：修复提交的远端通过证据

查询全程使用既有仓库授权，不打印或保存凭据，也未启动游戏或修改邮件通知设置。
