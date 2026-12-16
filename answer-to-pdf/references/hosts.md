# 当前线程取文

优先使用宿主提供的完整最终消息，核对当前线程与轮次标识。若有长度上限或分页，核实完整性再使用。将原始 UTF-8 字节直接接入标准输入，不经模型重打。不可用时请用户提供原文文件或粘贴原文，明确记录为手动来源。

## Codex
已实测 Windows 本地 JSONL 的 task_complete.last_agent_message 与当前线程 API 最终正文一致。仅在宿主上下文能确定当前线程 ID 时使用。用当前线程的日期和精确 ID 定位 CODEX_HOME（默认 ~/.codex）下 sessions/YYYY/MM/DD/rollout-时间-ID.jsonl，禁止猜测最近日志或读取其他线程。ID 或记录格式不符就停止。

从任意工作目录调用已安装入口，以下参数名代表已核实的值。

```powershell
$exporter = Join-Path $HOME '.agents/skills/answer-to-pdf/scripts/export.mjs'
node $exporter --log $currentLog --id $currentThreadId --title $topic
node $exporter --log $currentLog --id $currentThreadId --match $promptFragment --title $topic
node $exporter --log $currentLog --id $currentThreadId --turn 2 --title $topic
```

仅使用已完成轮次。当前请求尚未完成，不会被误选。回退、压缩丢失、分支继承无法确认或有多个提问无法对应时改用宿主直接提供的完整原文。缺依赖参见工具说明。

## Cursor 与 Qoder
自动读取、手动传入、宿主内 PDF 输出均待实机验证。两者分别用同一组合成提问测试默认上一条、重复提示词及指定轮次。比较输入字节、导出画面和链接，分别记录三项结果。没有当前线程读取接口时使用标准输入，不依赖 Codex 日志。

## 连续导出与取名
默认向前跳过连续纯下载链接或只说明 PDF 交付状态的回执，直到最近一条实质回答。不要因提到 PDF 或附带下载链接跳过分析。遇到截断、失败、归属不明确时停止并确认。显式 --turn 或 --match 仍按原始序列定位，不过滤回执，轮次从 1 开始。

日志不完整时优先读取当前线程的宿主消息。把已完成的原始消息按从旧到新排列为 JSON 数组，以 UTF-8 从 stdin 传给 node $exporter --messages --title $topic。每项含 prompt（用户原话）、text（最终回答原文）、truncated（是否截断）。直接从宿主数据映射，禁止模型重抄。只取到回执时继续向前分页，轮次定位需要从开头取全，缺失正文不可越过。单条粘贴原文用普通 stdin，不传 --messages。

--out 保留用户指定路径。--title 仅传文件名主题，脚本清理非法字符并自动编号。未提供标题时脚本尝试首行唯一一级标题或正文短句。禁止自动传入通用文件名。

## 多轮与文档混排

仅处理当前线程中用户指定的回答。完整读取一次后，对每个选择分别调用 scripts/export.mjs 导出的 select，按指定次序记录来源与原始正文。日志可先用 codexTurns(log, id) 验证身份。显式轮次使用字符串形式的 turn，从 1 开始。每个提示词用 match 单独查重。来源不足时指出具体哪一轮，不能用其他轮次补缺。分别核实每个文件的版本、编码、相对图片指向和授权范围，再按[合集操作](collection.md)排入 sections。
