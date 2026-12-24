---
name: grill-me
description: User-invoked entry to a relentless interview that sharpens a plan or design. Use only when the user explicitly asks to be grilled, interviewed, challenged, or stress-tested; the model must not start it unprompted.
---

# Grill Me

## Quick Reference

User-facing entry into the grilling interview. This skill only routes: run the
`grilling` skill's workflow (ground the design tree, compute the frontier, ask
decision-ready questions in numbered rounds, finish at the shared-understanding
gate).

## When to use

Invocation boundary: the user asks explicitly to be grilled/stress-tested. Never
start the interview unprompted, and never route here from ordinary planning or
review work.

## Workflow

Use one interview only. Reuse grilling if already loaded. A request for the largest flaw alone calls for a direct critique, not an interview.

Verify explicit intent, then load grilling and follow its workflow. If absent, report the missing skill and stop.
