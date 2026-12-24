# PDF renderer

The primary path uses Python 3.13, Playwright, a local Chromium-compatible browser and appropriate fonts. From the repository root run:

```powershell
./scripts/setup.ps1 -Group pdf
./scripts/doctor.ps1 -Skill answer-export
Get-Content -Raw -Encoding utf8 $source | ./scripts/run.ps1 pdf answer-export/scripts/export.py --format pdf --out $externalPdf
Get-Content -Raw -Encoding utf8 $collection | ./scripts/run.ps1 pdf answer-to-pdf/scripts/export.py --edition --out $externalPdf
```

For byte-preserving input redirect a file to pwsh -File scripts/run.ps1 from a shell that supports stdin redirection. Use JARVIS_CHROMIUM for a trusted browser outside standard locations. Setup fetches locked npm archives, verifies SHA-512, and caches only browser resources and licenses. Rendering uses local assets with network disabled. No system npm or Node.js is needed. Supply explicit authorized local asset mappings with --assets. Existing output names are numbered. Default single exports go to the home directory.

Python uses Pygments and Markdown-it-py. Syntax colors and some Markdown or formula parsing may differ. Review final pages. Keep the full checkout for installation. The original Node APIs remain available for regression comparisons and compatibility.

## Legacy renderer
# 本地 Markdown 转 PDF
共享入口不访问会话。需要 Node.js 22.16+、本地 Chromium、Chrome 或 Edge 和中文字体。进入本目录执行 npm ci，随后可从任意目录运行。未自动发现浏览器时用 JARVIS_CHROMIUM 指向可信浏览器可执行文件。无需 OpenAI 插件。复制部署时保留仓库内 answer-to-pdf 与 tools/pdf-render 的相对位置，重新安装依赖。

```sh
node tools/pdf-render/render.mjs report.pdf < original.md
node tools/pdf-render/render.mjs report.pdf images.json < original.md
```

示例适用支持输入重定向的 shell。PowerShell 7.4+ 可使用 `Get-Content -AsByteStream -Raw original.md | node tools/pdf-render/render.mjs report.pdf`，严格按字节传递时推荐直接使用进程 stdin 文件句柄。技能入口对应 --out 和 --assets。映射为 JSON 对象，例如 `{"plot":"./plot.png"}` 匹配 `![图](plot)`。路径相对调用目录，仅接受可信调用方指定的 PNG、JPEG、WebP。输出路径写入 stdout，重名自动编号。其他调用者可导入 render(source, target, assets)。

A4 白底，支持 Markdown 表格、删除线、代码、引用和 KaTeX。保留 HTTP(S) 链接，本地路径链接仅显示文字。HTML 作为文本显示，图片不联网，不支持动态组件。字体、公式和超宽内容需人工核对。进入工具目录执行 npm test，使用本地浏览器。

## 扩展排版
升级后在此目录运行 npm ci 同步锁文件。标为 mermaid 的围栏由独立离线页面使用严格模式生成静态 SVG，禁止图内配置和点击动作。图表先适配纵向 A4，估算文字小于 9 磅则单独排横向页，仍不合适、超时或语法错误时停止并报告图号。正文页禁用脚本。浏览器和字体可能影响最终尺寸，交付前核查实际 PDF。

支持显式语言的代码高亮、任务列表、脚注和 NOTE、TIP、IMPORTANT、WARNING、CAUTION 引用提示块。未知语言保留纯文本。等宽文本保留缩进，中英文宽度依赖本机字体。共享 render 接口保持原默认值，技能负责生成主题文件名。

After `pwsh -File scripts/setup.ps1 -Group pdf`, the printed interpreter also runs `"<pdf-python>" -X utf8 -B "<checkout>/answer-to-pdf/scripts/export.py"` directly with the same arguments and input. Replace placeholders with absolute paths. Repeat setup after updates or rollback. Direct invocation skips the launcher freshness check.
