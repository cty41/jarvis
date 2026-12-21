# Session Handoff Output Contract

Read this file before drafting a handoff. `SKILL.md` is the writing discipline;
this file is the contract for the artifact it produces.

Provenance: the marker string and the five-section layout follow RFC 0002 —
HANDOFF.md from `mohitagw15856/pm-claude-skills` (MIT).
https://github.com/mohitagw15856/pm-claude-skills/blob/8b9a530b5825ac250c28e9a8f239b3389155a641/docs/rfcs/0002-agent-handoff-file.md

## File shape

```markdown
# HANDOFF
<!-- agent-handoff v1 · updated: 2026-07-20T14:30:00Z · by: claude-code -->

## Decisions
...

## Live state
...

## In flight
...

## Landmines
...

## Next action
...
```

There is nothing between the marker line and `## Decisions` — no preamble, no
summary, no note about redactions.

## Marker grammar

The marker is one HTML comment line, verbatim:

```text
<!-- agent-handoff v1 · updated: ISO8601-TIMESTAMP · by: HOST-IDENTITY -->
```

- Required tokens: `agent-handoff`, `v1`, `updated:`, `by:`.
- The `·` separators are U+00B7. Keep them.
- `updated` must be ISO 8601 with an offset or a trailing `Z`. It is what lets a
  reader decide whether to trust the file's freshness.
- `by` must be the host identity (`qoder`, `claude-code`, `codex`, `cursor`) or
  `unknown` when it cannot be determined. Never a person's name, a machine
  username, or an absolute path.
- Tools detect a handoff file by this marker; humans ignore it.

## Heading form

The upstream RFC's *example* writes `## Decisions (with reasons)`, but its
*contract clause* names the headings bare. Jarvis uses the bare form so the
document is machine-checkable; the parenthetical intent is carried by the
writing rules in `SKILL.md` instead.

## Sections

### `## Decisions`

- **Holds:** choices made this session, each with its reason and the
  alternatives that were rejected and why.
- **Never holds:** opinions, plans not yet decided, or a narrative of how the
  decision was reached.
- **Empty rule:** `- None this session.`
- **Example:** `- Chose Postgres over SQLite because reporting needs window functions. Rejected: SQLite (no partial indexes).`

### `## Live state`

- **Holds:** positions and values — file paths, current values, what passes,
  what is assumed but untested. Each bullet marked `Verified:`, `Assumed:`, or
  `Unresolved:`.
- **Never holds:** a transcript, a changelog, or large pasted logs.
- **Empty rule:** `- Nothing to carry forward.`
- **Example:** ``- Verified: `src/auth/*` migrated to the new middleware; `legacy-auth.ts` still imported by 2 call sites (grep `legacyVerify`).``

### `## In flight`

- **Holds:** work started but not finished, each item naming a file and the
  operation still to perform.
- **Never holds:** a topic name alone. "Working on the rate limiter" resumes as
  archaeology.
- **Empty rule:** `- Nothing in flight.`
- **Example:** ``- Add the middleware to `routes/upload.ts` and `routes/export.ts`.``

### `## Landmines`

- **Holds:** traps, dead ends already tried, flaky tests, files that look
  editable but are generated, the redaction record, and anything that must not
  be started without permission.
- **Never holds:** generic advice or style preferences.
- **Empty rule:** `- None known.`
- **Example:** ``- `npm test` flakes on `payments.spec` about 1 run in 5 — the test, not the code.``

### `## Next action`

- **Holds:** exactly one concrete action the next agent can execute
  immediately.
- **Never holds:** a list of tasks, or a restatement of `## In flight`.
- **Empty rule:** this section is never omitted; when there is nothing to
  resume, write `- Nothing to resume.`
- **Example:** `- Wire the rate limiter into the two remaining routes, then run the full suite.`

## Redaction convention

Six placeholders are available:

- `[REDACTED:api-token]`
- `[REDACTED:credential]`
- `[REDACTED:personal-id]`
- `[REDACTED:email]`
- `[REDACTED:private-url]`
- `[REDACTED:machine-path]`

The record of what was removed is a bullet inside `## Landmines`, for example
`- Redacted 1 api-token and 1 email from this session's context.` It is never a
preamble above `## Decisions`.

## Size budget

Roughly 5% of the transcript. For a long session that means 40–120 lines.
Anything larger is a transcript wearing a handoff's clothes.

Deletion test: remove a line and ask whether the next agent loses a decision, a
value, a location, or a trap. If not, the line should not be there.

## Location and interop

The upstream RFC defaults to `HANDOFF.md` at the repo root, or `.agent/HANDOFF.md`
to keep the root clean. Jarvis creates a new `./handoff/<summary>-YYYYMMDD-HHmmss.md`
for each handoff. The summary describes the main work and the local timestamp
matches the marker to the second. On collision, refresh both timestamps in
the next second and retry without overwriting.

An explicit filename such as repo-root `HANDOFF.md` takes precedence.
Overwrite that file unless the user explicitly requests appending.
