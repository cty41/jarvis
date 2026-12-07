# Worked Example

Read this only when you are unsure how dense "positions and values" should be.
Do not read it on every handoff.

## A complete handoff

```markdown
# HANDOFF
<!-- agent-handoff v1 · updated: 2026-07-20T14:30:00+08:00 · by: qoder -->

## Decisions
- Chose Postgres over SQLite because the reporting queries need window functions.
  Rejected: SQLite (no partial indexes we need), DynamoDB (team has no operational experience).
- Kept the session cookie instead of switching to bearer tokens.
  Reason: three internal clients read the cookie directly. Rejected: bearer tokens (would break them).

## Live state
- Verified: `src/auth/*` migrated to the new middleware; login and refresh flows pass.
- Verified: `legacy-auth.ts` still imported by 2 call sites — grep `legacyVerify`.
- Assumed: the SSO path works; it was never exercised by a test.
- Unresolved: whether `config/prod.ts` is regenerated on deploy or by hand.

## In flight
- Rate limiter: 3 of 5 endpoints done. Add the middleware to `routes/upload.ts` and `routes/export.ts`.
- `migrations/0042_reports_index.sql` written but not applied to staging.

## Landmines
- `npm test` flakes on `payments.spec` about 1 run in 5 — it is the test, not the code. Re-run before trusting a red.
- `config/prod.ts` looks editable but is generated from `config/prod.template.ts`.
- Tried adding a partial index on `events.payload`; it timed out on a 40M-row table. That route is a dead end.
- Redacted 1 api-token and 1 email from this session's context.
- Do not start the billing migration; the schema owner has not approved it.

## Next action
- Add the rate-limiter middleware to `routes/upload.ts`, then run the full suite.
```

## Too much vs. just right

| Too much | Just right | Why |
|---|---|---|
| "At 14:02 the user asked me to look at auth. I read `src/auth/index.ts`, then `src/auth/session.ts`, then I noticed..." | "`src/auth/*` migrated to the new middleware; login and refresh flows pass. (Verified)" | The reader needs the position, not the journey |
| A 200-line stack trace pasted inline | "`payments.spec` flakes about 1 run in 5 — the test, not the code." | One line carries the trap; the log lives in the transcript |
| "Working on the rate limiter" | "Add the middleware to `routes/upload.ts` and `routes/export.ts`." | A physical next action resumes; a topic name does not |
| "We decided to use Postgres." | "Chose Postgres over SQLite because reporting needs window functions. Rejected: SQLite (no partial indexes)." | Reasons and rejected options are what stop re-litigation |

## Why this works

- The reader arrives with zero prior context and can act after one read.
- Every line is a decision, a value, a location, or a trap. Nothing else survives.
- Nothing has to be re-derived: the next agent does not repeat the dead end or
  re-open a settled choice.
- The marker line lets a tool find and date the file without parsing prose.
