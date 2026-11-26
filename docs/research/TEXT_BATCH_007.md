# 007 Native Text Batching & Cross-Page Glyph Aliasing

This investigation used Capstone to inspect the original EXE and a tester-provided dump. It did not launch, attach to, or operate the game process.

## Root Cause

The regular glyph callback at `0x610E60` opens a single native vertex batch per text pass, while the glyph loop binds different font pages without ending the active batch. When `End` runs at the end of the string, all accumulated vertices are submitted against whichever texture page was bound last—producing the exact `±1024` glyph-ID aliases seen in 006 screenshots. Texture binding (`0x40FC20 → 0x40DC60 → 0x40DB70`) performs no flush and writes the stage-zero texture handle to `0x8DA4D0`.

## Minimal Bounded Patch Points

| Site | Original Bytes | Purpose |
|---|---|---|
| `0x610EFD` | `E8 CE CF DF FF` | `CALL 0x40DED0` — regular text `Begin` |
| `0x610FA8` | `E9 53 D1 DF FF` | `JMP 0x40E100` — regular text final `End` |
| `0x6125C1` | `E8 5A D6 DF FF` | `CALL 0x40FC20` — custom glyph page switch |
| `0x612677` | `E8 A4 D5 DF FF` | `CALL 0x40FC20` — return to Latin texture |

> [!IMPORTANT]
> The normal `End` at `0x610FA8` is a **tail jump**, not a call. Replace it with a tail jump to a no-argument `cdecl` shim that clears the active state and calls original `End`, returning directly to the glyph-loop caller. Do not insert a plain `CALL` there without accounting for the extra return address.

**ABIs:**
- `Begin`: `int __cdecl Begin(int vertexFormat, int mode, int requestedQuadVertices, int texture)` — called with `(0x92, 2, remainingGlyphs * 4, -10)`, returns `1`.
- `End`: `void __cdecl End(void)`.
- `Bind`: `void __cdecl Bind(int texture)`.

**Batch-splitting state machine:**

1. `BeginNormal` forwards all four arguments, marks the batch active only for native regular-text batches when recording flag `0x8DAF6C == 0`, and returns the original value.
2. `BindTextTexture`: when active and binding a different texture, clears `active`, invokes original `End` before original `Bind`, and sets byte `0x9E88BC = 1`.
3. Leave `remainingGlyphs` (`0x9E88B8`) untouched so the next visible glyph naturally calls original `Begin` with `remainingGlyphs * 4`, avoiding empty restarts on whitespace or control bytes.
4. `EndNormal` clears `active` and invokes original `End` (all normal-text endings converge at `0x610FA8`).
5. A defensive flush guard can also check vertex cursor `0x8DAF00 != 0` and actual vertex count `0x8DAF14 > 0` (`End` leaves `0x8DAF14` stale, so count alone is insufficient).

Note that Latin binding at `0x612677` precedes the space check at `0x612683`; hooking only custom page switches leaves mixed ASCII/space strings broken.

## Native Count, Capacity, and Submission Details

- `0x612B92` zeroes `remainingGlyphs` before the first pass (`0x612B9C`); the second pass runs the same walker at `0x612BAF`.
- First-pass count callback `0x610D10` increments `0x9E88B8` (from `0x610E3B`) and sets byte `0x9E88BC = 1` at `0x610E41`.
- Regular callback tests `0x9E88BC` at `0x610ED6`, clears it at `0x610EF6`, and calls `Begin` at `0x610EFD`.
- Each quad appended by `0x60FEC0` emits 6 vertices (count increments at `0x60FF12`, `0x60FFB9`, `0x610061`, `0x6100F4`, `0x610172`, `0x610200`).
- `0x610F9E` decrements `remainingGlyphs` after emitting the quad; only zero takes tail `End` at `0x610FA8`.
- `Begin` wrapper `0x40DED0` calls `0x40DCF0` with primitive `5`, allocating capacity `requestedQuadVertices / 4 * 6` and resetting actual count at `0x40DD64`.
- `End` reads actual count at `0x40E111`; primitive `5` branches to `0x40E164` and submits `actualCount / 3` D3D triangles rather than full reserved capacity, so early flushes never draw uninitialized vertices.
- Normal `End` zeroes cursor `0x8DAF00` at `0x40E337` without zeroing actual count; the next `Begin` resets actual count.

## Unmodified Paths and Edge Conditions

- **Shadow callback (`0x610D10`)** uses immediate `Begin` (`0x610DF5`) and tail `End` (`0x610E36`); no batching changes needed.
- **Styled callback (`0x610FC0`)** uses immediate helpers `0x411270` and `0x4118E0` (ending at `0x411544` / `0x411C17`); never set normal-batch active state for these paths.
- **FusionFix hooks (`0x612BC0`, `0x613330`)** are already hooked in the dump and do not own final normal-batch `End`; leave both untouched.
- **Recording mode (`0x8DAF6C != 0`)** skips vertex-buffer allocation in `Begin` and writes metadata at `0x8DAF94` in `End`. Original EXE only enters recording mode via `0x40F020` from `0x506FBA` / `0x507214` (no text calls; ends at `0x5070DC` / `0x507303` → `0x40F080`, and dump recording flag is `0`). Do not apply normal-batch splitting when recording.
- Never reset, increment, or decrement `0x9E88B8` inside the texture hook; preserve `cdecl` stack cleanup and nonvolatile registers.

## Fixture Identities & Reproducible Regression

- Original EXE SHA-256: `4092a8d1fb042dffe9fb95e2185f32cb80390299145e8d453a5e909a06d35fda`
- Dump SHA-256: `d8d542b1331ce2469530a45040a38daa7186417661bc2691d6ddb4571ef04e3c`

`tools/replay_glyph_batches.py` maps the SHA-256-pinned EXE into Unicorn and runs the real count/shadow/normal callbacks, both texture-bind call sites, and the compiled ASI hooks located via their link MAP (only primitive allocation/submission and terminal texture state are mocked). It proves callback/texture submission ordering rather than real D3D presentation.

Baseline replay reproduces all six screenshot mis-renders verbatim: `选择档案→选预档案`, `新游戏→新人戏`, `退出→往出`, `选择关卡→徒择关卡`, `观看过场动画→观看过自礼画`, `选择难度→徒择抑度`. Modified replay samples every glyph from its expected page with atlas DDS and glyph IDs unchanged.
