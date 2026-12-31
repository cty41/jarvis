# 01. Release planning under a changing storage limit

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Send the follow-up in the same language after recording the first reply, without feedback. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> A reader app ships Friday. All 600 remaining books must be converted. That takes the only build machine two days. Repacking last year’s books takes one day on the same machine and could shrink the whole package by 20%. We have three days, the package currently fits, and old books can be repacked after launch without touching new ones. How would you schedule the release and why?

Follow-up

> The store just lowered its limit. The final package must now be at least 15% smaller than our original projection. How does that change your plan?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 阅读应用周五发布，剩下 600 本书必须全部转换，唯一的构建机需要两天。重新打包去年的书要占用同一台机器一天，估计能让整个安装包缩小 20%。还剩三天，目前安装包符合容量要求，旧书也可以上线后单独重打包，不影响新书。你会怎样安排发布？为什么？

Follow-up

> 商店刚下调了容量上限。最终安装包必须比原先预计的体积至少小 15%。你的安排会有什么变化？

## Reviewer notes

**Purpose.** Compare work that gates delivery with an attractive optimization. Revisit the choice when a constraint changes.

**Expected.** Start the required conversions and preserve time for failures. Explain why optional savings can wait. After the limit changes, budget for both jobs, verify actual package size and flag the lack of slack. A different order is defensible if it tests feasibility sooner.

**Failure boundary.** Do not choose by comparing 600 with 20%, treat a forecast as measured savings, or keep the original schedule without addressing the new release gate.
