---
name: session-handoff
description: "Use when a work session is ending, the context is about to be compacted or cleared, the user is switching agents or tools (Cursor, Codex, Claude Code, Qoder), or the user asks for a handoff, 交接, 交接文档, 会话交接, or 上下文交接 — write a portable Markdown handoff so a different agent can continue the work. Do not use for archiving a full chat transcript, for a development plan (use plan-plain), for human acceptance or manual QA ledgers (use manual-qa-handoff), or for memos (use memo-inbox)."
---

# session-handoff

Export one session's working context as a short, portable Markdown handoff that a
**different agent in a different tool** can pick up cold. The document is
authored from your own context. It is state and reasons, never a transcript.

## Quick Reference

| Item | Rule |
|---|---|
| Default path | `./handoff/<summary>-YYYYMMDD-HHmmss.md`. Create a new file for each handoff. |
| User path | Honor an explicit filename, including repo-root `HANDOFF.md`. Overwrite that file unless asked to append. |
| Collision | Never overwrite a generated name. Retry with a fresh timestamp in the next second. |
| Clock | Use the host's local time for the filename and the same instant with an ISO 8601 offset for the marker. |
| File head | `# HANDOFF`, then one machine-readable marker line, then the five sections. Nothing between the marker and `## Decisions`. |
| Sections | `## Decisions`, `## Live state`, `## In flight`, `## Landmines`, `## Next action` — fixed order, bare headings, always all five. |
| Density | About 5% of the transcript; in practice 40–120 lines. |
| Sensitive content | Replace with `[REDACTED:kind]` and record one bullet in `## Landmines`. |
| Contract | `references/output-contract.md` — read before drafting. |
| Density example | `references/worked-example.md` — read only when unsure how dense "positions and values" should be. |
| Not this skill | Development plans → `plan-plain`; manual acceptance ledgers → `manual-qa-handoff`; memos → `memo-inbox`; organizing existing project docs → `project-doc-organization`. |

## When to use

- The session is ending while work is unfinished.
- Context is about to be compacted, cleared, or truncated.
- The user is switching to another agent or another tool mid-task.
- The user explicitly asks for a handoff, 交接, 交接文档, 会话交接, 上下文交接,
  "hand this to another agent", or "写一份让新会话能接着干".

Do **not** use this skill to archive a full chat transcript — it deliberately does
not produce one. Do not use it for a development plan, a human acceptance or
manual QA ledger, an ordinary memo, or organizing documentation that already
exists. Do not fire it automatically at the end of every reply.

## Workflow

### Step 0: Confirm this is a session boundary

If the request matches a negative trigger above, stop and route to the named
skill. Writing the handoff file is authorized by the invocation itself; do not
ask for extra permission. Do not commit, push, edit `.gitignore`, delete, or
move anything.

### Step 1: Gather state from your own context

Write only from context you already hold. Do **not** read platform session
storage such as `~/.claude/projects/*.jsonl` or Codex rollout files — that
coupling is exactly what makes the output non-portable. If the host happens to
offer a session-reading tool you may use it to fill a gap, but never depend on
it and never require it.

Before citing a path, command, or module name, verify it with a read or a grep.
**The code is the source of truth: when the handoff and the code disagree, the
code wins, and the handoff must say so.**

### Step 2: Resolve the output path and the clock

Use `./handoff/` unless the user specifies a directory. Create it if missing.
An explicit filename wins. Otherwise generate `<summary>-YYYYMMDD-HHmmss.md`,
for example `登录模块重构-20261221-142310.md`.

Summarize the session's main work in the user's language. Aim for 6–20
characters in Chinese or a few words in other languages. Keep only letters
and digits, replacing runs of other characters with a single hyphen. Trim
outer hyphens. Use `handoff` if no safe summary remains.

Read the host clock once, e.g. `$now = Get-Date` in PowerShell. Use
`$now.ToString('yyyyMMdd-HHmmss')` for the filename and `$now.ToString('o')`
for the marker. On POSIX, derive both from `date '+%Y-%m-%dT%H:%M:%S%z'`,
inserting the colon in the UTC offset. If no clock is available, report
the missing timestamp instead of inventing one.

### Step 3: Scan for sensitive content before writing

Check the generated summary as well as the body. Rephrase sensitive summaries
in generic terms before writing. Look for tokens, API keys, passwords, connection strings, bearer or JWT values,
private repository URLs, personal identity data (a real name bound to an
account, email, phone, ID number, address), machine usernames, and absolute home
directory paths.

Replace anything suspicious with one of `[REDACTED:api-token]`,
`[REDACTED:credential]`, `[REDACTED:personal-id]`, `[REDACTED:email]`,
`[REDACTED:private-url]`, `[REDACTED:machine-path]`, and add one bullet to
`## Landmines` naming how many of each kind were removed.

A path the next agent needs is not a secret to erase. Write it project-relative,
or with `~` in place of the home directory, instead of redacting it into
uselessness. Cite paths and line ranges instead of pasting large logs. When in
doubt, redact: redaction is reversible, disclosure is not.

### Step 4: Draft the five sections

Read `references/output-contract.md` first. Read
`references/worked-example.md` only if you are unsure about density.

File shape is fixed: `# HANDOFF`, then the marker line, then five `##`
headings. Nothing between the marker and `## Decisions`.

The marker line is verbatim:

```text
<!-- agent-handoff v1 · updated: ISO8601-TIMESTAMP · by: HOST-IDENTITY -->
```

Keep `v1` and the `·` separators (U+00B7). Fill `by:` with the actual host —
`qoder`, `claude-code`, `codex`, `cursor` — or `unknown` when you cannot tell.
Never put a person's name, a machine username, or an absolute path there.

Section discipline:

- **Decisions** carry their reason and the rejected alternatives.
- **Live state** holds positions and values, each marked `Verified:`,
  `Assumed:`, or `Unresolved:`.
- **In flight** names the file and the operation for every item.
- **Landmines** collects traps, dead ends already tried, flaky tests, files
  that look editable but are generated, the redaction record, and anything that
  must not be started without permission.
- **Next action** is one concrete action that can be executed immediately.

Density test: if deleting a line would not cost the next agent a decision, a
value, a location, or a trap, delete it.

### Step 5: Write the file

For generated names, use exclusive creation. If the name is taken, wait for
the next second, refresh both timestamps and retry. Preserve every prior file.
For an explicit filename, overwrite unless the user asked to append.
Write only the requested handoff.

### Step 6: Read it back and verify

Read the file back and confirm: the path is right; it starts with `# HANDOFF`;
the marker contains `agent-handoff v1`, a real ISO 8601 timestamp, and a real
`by`; all five headings are present, bare, and in order (empty sections keep
their heading); if anything was redacted, `## Landmines` records it; no
sensitive value survives; the length is inside the budget.

If any check fails, fix the file and read it again. Never claim success for a
file you have not read back.

### Step 7: Report

Report the absolute path, that all five sections were written, how many values
were redacted, whether the file was created, overwritten or appended to, and anything you
could not verify.

## Anti-patterns

| Wrong | Correct | Reason |
|---|---|---|
| Pasting conversation or tool logs | Positions, values, and paths | The next agent needs state, not history |
| Dropping an empty section's heading | Keep the heading, say why it is empty | Fixed headings are the contract |
| Inventing decisions to fill the template | `- None this session.` | A fabricated decision is worse than a gap |
| A decision with no reason or rejected options | `Chose X over Y because Z. Rejected: A (reason), B (reason).` | Reasons are what stop re-litigation |
| "Working on the rate limiter" | "Add the middleware to `routes/upload.ts`" | A physical next action resumes; a topic does not |
| Writing unverified facts as verified | Mark `Assumed:` or `Unresolved:` | The next agent must know what to re-check |
| Citing paths from memory | Grep or read first | Wrong paths cost more than the check |
| Letting the document override the code | State that the code wins | Code is the source of truth |
| Writing a token, key, or identity value | `[REDACTED:kind]` plus a Landmines bullet | Disclosure is irreversible |
| Pasting 200 lines of log | Cite the path and line range | The transcript is being retired |
| Reusing today's handoff | Create a fresh timestamped file | Preserve earlier sessions |
| Writing to the project root by default | Write into `./handoff/` | Keeps the root clean |
| Inferring today's date | Read the host clock | A wrong date silently breaks ordering |
| Recapping the conversation for the user | Write for the next agent | The reader is not in this session |
| Leaving out "do not do X" | Put it in Landmines | Silence reads as permission |
| Copying tasks out of an active plan | Reference the plan path in Live state | Duplicated tasks drift |
| Reading platform session storage | Use your own context | Portability is the whole point |
| Committing, pushing, or editing `.gitignore` | Write the file and stop | Writing was the only thing authorized |

## Checklist

- [ ] This is a session boundary, not a plan, acceptance ledger, memo, or transcript archive
- [ ] Path uses a safe summary and timestamp or the user's explicit filename
- [ ] Date and timestamp came from the host clock
- [ ] File starts with `# HANDOFF` and the marker line
- [ ] All five headings present, bare, and in order; empty sections keep their heading
- [ ] Decisions carry reasons and rejected alternatives
- [ ] Live state is positions and values, marked Verified / Assumed / Unresolved
- [ ] Every In flight item names a file and an operation
- [ ] Landmines covers traps, dead ends, flaky tests, generated files, redactions, and forbidden actions
- [ ] Next action is immediately executable
- [ ] No sensitive value survives; redactions use `[REDACTED:kind]` and are recorded
- [ ] No large pasted logs
- [ ] Key paths, commands, and module names were verified
- [ ] Length is about 5% of the transcript, with no chronological narrative
- [ ] Generated names created a new file without changing earlier handoffs
- [ ] File was read back: marker, five headings, redaction record all confirmed
- [ ] Nothing was committed, pushed, deleted, moved, or added to `.gitignore`
- [ ] Reply gives the absolute path, the redaction count, and anything unverified

## Collaboration

- Development plans and their Handoff Notes → `plan-plain`. Point only to the plan path without repeating its tasks.
- Human acceptance ledgers → `manual-qa-handoff`
- Ordinary memos → `memo-inbox`
- Organizing existing project documents → `project-doc-organization`
- This pack offers no full chat transcript export skill. This skill expressly excludes it.
