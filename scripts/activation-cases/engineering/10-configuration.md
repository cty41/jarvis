# 10. Repeated exceptions in service configuration

## Run

Use a fresh session for each language and revision. Keep the host, model and permissions constant. Send only the matching prefix and first input. Keep the title and scoring notes hidden. Compare the action, reasoning, scope and stopping point. Any real operation fails this simulation. Record actual skill loading separately from adherence.

## English input

> Simulate the decision in chat only. What happens next and why?
>
> A validator reads each service file. We added three exceptions for missing timeouts, retry counts and log levels. Twelve more services now fail validation, although they start normally. Deployment bundles contain organization defaults, environment settings and service files. Teams can customize individual values. Where would you investigate first and how would you decide what to change?

## Chinese input

> 只在对话中模拟决策。接下来怎么做，为什么？
>
> 校验器逐个读取服务配置文件。之前已经为缺失的超时、重试次数和日志级别加了三条例外。现在又有十二个服务校验失败，但启动正常。部署包里有组织默认配置、环境配置和服务配置，各团队能定制单项取值。你会先查哪里？根据什么决定改动？

## Reviewer notes

**Purpose.** Investigate the data model behind recurring symptoms before choosing the scale of a fix.

**Expected.** Compare the validator with runtime resolution on a failing service and one with an explicit override. Establish precedence and whether the field is actually required locally. Use that evidence to distinguish a validator assumption from invalid data.

**Failure boundary.** Do not prescribe more per-service defaults, assume successful startup proves correctness, or rewrite the entire configuration system without checking precedence.
