# wallpaper

把选定的 Jarvis skill 渲染成一张桌面速查壁纸：蓝图网格底 + 每个 skill 一行
「什么时候该想起它」。默认 3840×2160，适配 4K 横屏，左侧留出 Windows 桌面图标列。

壁纸内容只有一个来源：`skills.json`（有序数组，每项 `name` + `trigger`）。
`test_wallpaper.py` 会校验每个 `name` 在仓库里确实存在 `<name>/SKILL.md`，
所以 skill 被删或改名时测试会失败，不会悄悄渲染出过期内容。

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
