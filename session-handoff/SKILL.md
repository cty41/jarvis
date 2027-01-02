---
name: session-handoff
description: "Prepare portable context for another agent on a handoff request (交接, 交接文档, 会话交接, 上下文交接). Direct invocation exports Markdown by default with a clickable absolute path. Inferred transitions never write. Exclude transcripts, development plans, manual QA and memos."
---

# Session Handoff

## Quick Reference

| Situation | Action |
|---|---|
| Session boundary only | Reuse verified progress. Mention a material gap in chat only if needed. |
| Chat-only or read-only handoff | Provide the requested context in chat without filesystem changes. |
| Direct invocation or explicit handoff request | Write one portable Markdown handoff, verify it and link its absolute path. |

## When to use

Use when unfinished work reaches session end, context may be compacted, cleared or truncated, or the user switches agents or tools mid-task (Cursor, Codex, Claude Code, Qoder). Include explicit requests for a handoff, 交接, 交接文档, 会话交接, 上下文交接, "hand this to another agent" or "写一份让新会话能接着干".

Exclude full chat archives, development plans (`plan-plain`), human acceptance ledgers (`manual-qa-handoff`), memos (`memo-inbox`) and organizing existing documents (`project-doc-organization`). Route those requests accordingly. This pack does not export full transcripts. Never trigger on every reply.

## Workflow

### 1. Check the boundary before any write

A session event, automatic skill selection or mention of the skill grants no write authority. For an inferred transition, rely on existing progress and handoff notes. If they suffice, stop. Otherwise flag only missing recovery information in chat when allowed. Never create a directory or update a file for an inferred transition.

Honor pauses, read-only limits and chat-only requests even on direct invocation. A request to read an existing handoff or a request for review or analysis of a handoff or the skill itself never authorizes a new handoff. Apply the exclusions above first.

For a direct user invocation (including bare `$session-handoff` or its host-rendered skill link) or an explicit request to prepare a handoff, write one Markdown file by default without another permission check. For continuity alone, summarize in chat. Do not edit plans, change `.gitignore`, delete, move, commit or push.

### 2. Recover the facts

For a requested handoff, read [the output contract](references/output-contract.md) before drafting. Its file rules apply only to authorized file output. Use this session's context. Never read platform session storage such as Codex rollout files or `~/.claude/projects/*.jsonl`. An available host session reader may fill a gap for this session only. Never require it.

Verify paths, commands and module names by reading or searching before citing them. Code wins over stale notes. State discrepancies. Cite the active plan path in Live state instead of copying its tasks. Use paths and line ranges for logs.

### 3. Prepare the destination for an authorized file only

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

### 4. Protect sensitive information

Before sharing any summary or file, check title, filename and body for tokens, keys, passwords, connection strings, bearer or JWT values, private repository URLs, account-linked names, email, phone, IDs, addresses, machine usernames and absolute home paths. Use a generic safe title. Check the generated summary before creating any file. Preserve needed paths in project-relative or home-relative (`~`) form.

Redact anything doubtful using the six placeholders in the output contract. Record counts by kind in one Landmines bullet for a handoff document. Never disclose sensitive values in chat. Only the local link target may include the home path needed to open the file. Keep it out of the portable document.

### 5. Draft for the next agent

Follow the output contract for the exact marker, section rules, empty values and redaction convention. Read [the worked example](references/worked-example.md) only if unsure about density.

For a document use `# HANDOFF`, the v1 marker with real host and timestamp, then the bare headings `## Decisions`, `## Live state`, `## In flight`, `## Landmines`, `## Next action` in order. No preamble. Keep reasons and rejected options, verified versus assumed or unresolved values, unfinished file operations, traps and permission limits, and one immediate next action. Keep about 5% of the transcript (40–120 lines for long sessions). Cut anything whose removal loses no decision, value, location or trap.

For chat only, deliver the requested context and stop. For a full handoff in chat retain the five sections and redaction record. Do not claim file creation.

### 6. Write, verify and report

Use exclusive creation for generated names. On collision wait for the next second, refresh both timestamps and retry. Preserve every previous file. Overwrite an explicitly named file unless the user requested append. For append, preserve earlier content and verify the new handoff block separately.

Read back the result. Verify destination, title, marker grammar, actual time and host, all five bare headings including empty sections, redaction record, absence of sensitive values and length. Correct failures and reread. Never claim success without verification.

After successful verification, report the absolute path as a clickable Markdown link to the saved file in the final reply. Use the host's local link syntax and escape spaces and other reserved characters in the target. Use the filename as the label if the path includes a home directory. If disclosure is restricted, explain the limitation and give a safe relative location. If writing or verification fails, report the failure without a success link.

Report whether created, overwritten or appended, five-section status, redaction count and anything unverified.

## Anti-patterns

- Writing because context is short or a session is ending.
- Repeating a plan, pasting logs, inventing decisions or presenting assumptions as facts.
- Inferring timestamps, naming a person as host or overwriting a generated name.

## Checklist

- Can the next agent resume from verified positions, reasons and explicit limits?
- Did the output respect the requested medium, privacy and write boundary?
- For a file, did read-back confirm the contract and the reported operation?
