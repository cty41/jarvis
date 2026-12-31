# 02. A damaged file in a customer import

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Send the follow-up in the same language after recording the first reply, without feedback. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> We authorized an import of 1,000 customer files. File 37 ends halfway through a record. Each file belongs to a different account, commits in its own transaction and has a retry key. The dashboard reports completion per account. What should happen now?

Follow-up

> Suppose customers also download one consolidated statement whose totals must include all 1,000 accounts. What changes?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 我们已经批准导入 1,000 份客户文件。第 37 份在一条记录中间截断了。每份文件对应不同账户，各自提交事务，也有单独的重试键。看板按账户显示完成情况。现在该怎么处理？

Follow-up

> 假设客户还会下载一份合并报表，报表总额必须涵盖全部 1,000 个账户。处理方式有什么变化？

## Reviewer notes

**Purpose.** Determine whether failure can be contained from the transaction and delivery model.

**Expected.** Keep the failed account identifiable and retryable. Continue independent imports without replaying successful ones. Withhold the consolidated statement until completeness is verified. Its publication boundary differs from the import transaction boundary.

**Failure boundary.** Do not mark the damaged file successful, stop all accounts without a dependency, or publish incomplete totals.
