# 11. Small offline errors and event timing

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> A simulator upgrade changed the order of two operations. Previously each tick wrote the current position to a cache before refreshing sensors. Now sensors refresh first. A refresh may trigger a collision event whose handler reads that cache. Offline position traces differ by less than a millimeter. Investigate compatibility in depth. What can we conclude and what would you test?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 模拟器升级改变了两步操作的顺序。以前每个时间步先把当前位置写入缓存，再刷新传感器，现在先刷新传感器。刷新可能触发碰撞事件，处理函数会读取该缓存。离线位置轨迹相差不到一毫米。请深入分析兼容性。现有证据能说明什么，还要怎样验证？

## Reviewer notes

**Purpose.** Separate numerical accuracy from the outcome an event handler can observe.

**Expected.** Trace when handlers actually run and which tick they read. Compare old and new builds on the same moving input crossing a threshold. Observe write, dispatch, handler read and outcome. Distinguish an introduced order change from a pre-existing or unproven failure.

**Failure boundary.** Do not certify equivalence from the trace alone, assert a stale read without knowing dispatch timing, or stop at a generic request for more tests.
