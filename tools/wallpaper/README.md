# wallpaper

## skill-wallpaper

The default skill link uses this renderer. Keep the full checkout for linked or copied use, including scripts, dependency locks, the renderer, skills.json, scripts/skill-index.json and selected skill definitions. Use the repository Python baseline, uv and PowerShell 7.2+. Setup may download Python and Pillow. Local CJK and monospace fonts are required. Re-run setup after an upgrade or stale environment. Use the installation and removal commands in the [main guide](../../README.md). Removal leaves images and desktop settings intact.

```powershell
pwsh -File scripts/setup.ps1 -Group wallpaper
pwsh -File scripts/doctor.ps1 -Skill skill-wallpaper
pwsh -File scripts/run.ps1 wallpaper skill-wallpaper/scripts/wallpaper_cli.py --width 2560 --height 1440
```

默认安装只创建技能链接。保留完整仓库及相对路径。使用 PowerShell 7.2+、uv、仓库指定的 Python 及本地中文和等宽字体。准备环境可能下载 Python 和 Pillow。升级或依赖失效后重跑 setup。诊断和链接检查不能代替实际出图。安装和移除见[中文说明](../../README.zh-CN.md)，移除后保留图片及桌面设置。

Generate or refresh to create a numbered PNG in Pictures or specify --out outside the checkout. Windows detects primary physical pixels. Supply both dimensions elsewhere. The limit is 40 megapixels, at least 320 pixels per side and 12 px label text. Only explicit desktop replacement permits --apply. It requires Windows, equal screen sizes and one readable shared static picture. Unknown modes, slideshows and per-screen changes are unsupported. Read-back failures retain the PNG. Recovery requires a confirmed owned change, unchanged monitors and original file. Exit 0 means success, 1 generation failure and 2 an incomplete apply request. Check the JSON result before retrying. Windows detection was exercised. Live application and other platforms remain unverified.

“生成”或“更新技能壁纸”只出图。默认保存到图片目录，重名编号，也可用 --out 指定仓库外路径。Windows 自动读取主屏实际像素，其他系统需同时指定宽高。最多 4000 万像素，每边至少 320 像素，说明文字至少 12 像素。只有明确要求替换时才加 --apply。仅支持同尺寸 Windows 屏幕上的统一静态图片，拒绝轮播、分屏设置或未知状态。读回失败保留新图，仅在确认本次变更且屏幕与旧文件未变时尝试恢复。退出码 0 表示成功，1 表示生成失败，2 表示应用未完成。先核对 JSON 结果再重试。已实测 Windows 检测，真实替换和其他平台未实测。

## Standalone renderer / 独立绘图工具

把选定的 Jarvis skill 渲染成一张桌面速查壁纸：蓝图网格底 + 每个 skill 一行
「什么时候该想起它」。默认 3840×2160，适配 4K 横屏，左侧留出 Windows 桌面图标列。

壁纸内容只有一个来源：`skills.json`（有序数组，每项 `name` + `trigger`）。
`test_wallpaper.py` 会校验每个 `name` 在仓库里确实存在 `<name>/SKILL.md`，
并对照[技能索引](../../skills-index.md)检查默认清单使用的主名称。
例如，导出回答或结论用 `answer-export`，默认生成 Markdown，也可以指定 PDF 或双格式。
默认壁纸只使用主入口，生成时会检查索引。

## 怎么用这张速查表

默认展示 8 个精选技能。清单独立于本机安装状态，生成壁纸不会安装技能。
需要一份可执行的计划时用 `plan-plain`。想判断是否扩大范围、何时审查或提交时，用可选的 `scope-guard`。

例如，导入校验和错误提示约好一起验收，就等两项都完成再统一提醒审查。
审查后修了一个问题，回归通过后通常只需复查这次修复及受影响的路径。
验证和审查都覆盖当前改动且没有阻塞时，可以建议本地提交。提醒不会自动执行提交。

## 运行

```bash
py tools/wallpaper/wallpaper.py --out "$HOME/Pictures/jarvis-skills.png"

# 2560×1440 横屏
py tools/wallpaper/wallpaper.py --width 2560 --height 1440 --out "$HOME/Pictures/jarvis-skills-scope-guard-2560x1440.png"
```

可选参数：`--width` / `--height`（默认 3840×2160）、`--skills <json>`、`--stamp`（脚注写生成日期）。

脚本只写 `--out` 指定的 PNG，**不会**修改系统壁纸设置。产物请放在仓库外，不要提交。

## 设为壁纸（可选，Windows）

```powershell
Add-Type -TypeDefinition @"
using System.Runtime.InteropServices;
public class Wallpaper {
  [DllImport("user32.dll", CharSet = CharSet.Auto)]
  public static extern int SystemParametersInfo(int uAction, int uParam, string lpvParam, int fuWinIni);
}
"@
[Wallpaper]::SystemParametersInfo(20, 0, "$HOME\Pictures\jarvis-skills.png", 3)
```

## 依赖

- Python 3 + Pillow（`pip install pillow`）。Pillow 缺失时渲染测试会 skip，不影响校验闸门。
- 字体按候选列表取第一个存在的：中文用微软雅黑 / PingFang / Noto Sans CJK，
  名称用 Consolas Bold / Menlo / DejaVu Sans Mono Bold。全部缺失时报错并列出候选，不静默回退。

## 测试

```bash
py -m unittest discover -s tools/wallpaper -p "test_*.py"
```

`scripts/validate.ps1` 会自动跑这组测试。
From the checkout, run `pwsh -File scripts/setup.ps1 -Group wallpaper`, then `pwsh -File scripts/run.ps1 wallpaper tools/wallpaper/wallpaper.py --out <external.png>`.

After `pwsh -File scripts/setup.ps1 -Group wallpaper`, the printed interpreter also runs `"<wallpaper-python>" -X utf8 -B "<checkout>/tools/wallpaper/wallpaper.py"` directly with the same arguments and input. Replace placeholders with absolute paths. Repeat setup after updates or rollback. Direct invocation skips the launcher freshness check.
