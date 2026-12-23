<!-- policy-id: foreground-interaction -->

# Foreground interaction and focus protection

Controls agent interaction with desktop applications. Deny by default. Never take focus without passing the sole exception gate below. Projects may define a canonical application lifecycle exception in their rules. Without one no automatic foreground action is allowed.

## Quick Reference

| Scenario | Allowed | Prohibited or stop condition |
|---|---|---|
| Screenshots and visual review | Background test outputs, existing images or approved background capture | Never activate an application or use physical mouse or keyboard to fill gaps |
| Interaction testing | Background runtime tests and controlled input injection | Never click real runtime windows. Record pending manual visual QA if state is unavailable |
| Tool/MCP recovery | Read-only configuration, port, process, log and status checks | No connection clicks, keyboard shortcuts or focus changes |
| Canonical application lifecycle (only if project-defined) | Graceful shutdown and restoration by an authorized lifecycle workflow | No window activation, input injection, force termination or opening applications that were not already running |
| Other desktop software | Background APIs, dedicated connectors and file tools | No UI automation or window activation by default |

## Definition

Each of these counts as foreground interaction:

- OS-level desktop UI automation (Computer Use or equivalent).
- Calling activate_window or implicitly activating windows by clicking, keystrokes, typing, dragging or scrolling.
- Switching windows, changing focus or controlling real mouse or keyboard.
- Operating foreground applications for screenshots, visual QA, compilation, tests, builds, reconnection or completing a demo state.

Ordinary instructions to implement a plan, finish testing, perform visual QA or generate screenshots do not authorize foreground interaction.

## Default workflow

1. Check whether the proposed action activates a window or injects real input. If so treat it as foreground interaction.
2. Prefer background APIs, automated testing, controlled input injection, file tools or read-only diagnostics.
3. When background methods cannot supply required evidence, stop and explain completed checks, missing evidence and the smallest manual steps.
4. Never automatically fall back to UI automation for unavailable tools, incomplete screenshots, skills requiring clicks or representative frames.
5. For temporary runtime state you caused, prefer background restoration without stealing focus. Never activate windows to restore state.

## Sole exception gate for foreground actions

Foreground interaction requires all of the following:

1. current-turn-explicit-request — the user explicitly requests desktop window operation in this task. Past permission and ordinary implementation instructions are invalid.
2. Explain the target application, exact actions and focus impact before acting.
3. action-time-confirmation — obtain explicit confirmation for this operation.
4. Stay within confirmed windows and actions. Observe again after state changes. Never reuse stale coordinates or expand scope.

Immediately stop all foreground input on interruption or revocation. The exception grants no permission for authentication, security settings, password management or any tool-prohibited operation.

## Representative cases

| Request or state | Correct response |
|---|---|
| Add a runtime screenshot | Use approved background capture and identify remaining manual QA gaps |
| Reaching this state requires clicking UI | Use virtual input tests or record pending manual QA if no background path exists |
| The tool disconnected, continue testing | Retry in background and diagnose read-only. Stop and request later manual action if recovery fails |
| Please control my window for this step | Explain focus impact, await this confirmation and perform only confirmed actions |

## Checklist

- [ ] The planned background action will not activate or switch foreground windows.
- [ ] Prioritized background APIs, automation or virtual input.
- [ ] Reported insufficient background evidence for manual QA without switching to UI automation.
- [ ] Any exception has an explicit current request, action explanation and action-time confirmation.
- [ ] Did not treat ordinary implementation, QA, capture or reconnection permission as foreground control.
