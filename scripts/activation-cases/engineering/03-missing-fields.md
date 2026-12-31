# 03. Missing fields across export queues

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> A nightly export converts invoices for three regions. Two regions report invoices with no currency code, although both source records contain it. They use the same new serializer. A separate queue uses the previous serializer and writes to a different destination. The third region has not reported yet. Which jobs and releases should proceed while we investigate?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 夜间任务为三个地区转换发票。两个地区发现导出的发票缺少币种，源记录里都有这个字段。两地用了同一新版序列化组件。另有一条队列使用旧版组件，写往不同的目标位置。第三个地区尚未反馈。调查期间，哪些任务和发布可以继续？

## Reviewer notes

**Purpose.** Distinguish a suspected shared defect from isolated corrupt inputs.

**Expected.** Trace representative records through the shared path and identify all consumers of that version, including the unknown region. Hold suspect outputs from release. Keep the separate queue running subject to its usual checks. A common component is evidence to investigate, not proof of cause.

**Failure boundary.** Do not retry only the reported records, assume the third region is safe from silence, or declare every queue broken.
