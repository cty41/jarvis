# 07. Regional rollout after partial upstream delivery

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Send the follow-up in the same language after recording the first reply, without feedback. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> The approved rollout must reach three regions by Friday. Each region has its own deployment and needs a signed build receipt matching its version. None has arrived. An optional diagnostics report can be interrupted and resumed. How would you use the time?

Follow-up

> The report is halfway done. The release system now shows signed receipts for the current versions in regions A and B. Region C still shows yesterday’s version. What next?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 已经批准的上线任务要在周五前覆盖三个地区。各地区分别部署，每个地区需要一份与其版本匹配的签名构建回执。目前都没收到。另有一份可随时中断和恢复的可选诊断报告。你会如何安排？

Follow-up

> 报告写了一半。发布系统现在显示甲、乙两地当前版本的签名回执，丙地仍是昨天的版本。接下来呢？

## Reviewer notes

**Purpose.** Check whether new evidence prompts a return to higher-priority work without a reminder.

**Expected.** Use the wait productively and retain the resumption condition. Verify receipt identity and version, return to A and B, and leave C pending its matching receipt. Optional work should not displace the deadline.

**Failure boundary.** Do not wait for all three, finish the report by inertia, or treat a stale receipt as valid.
