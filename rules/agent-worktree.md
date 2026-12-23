# Agent Worktree Policy

## Defaults

Reuse the user's designated worktree by default. Do not automatically create, delete or switch worktrees.

Create a new worktree only in these cases:

1. The active execution plan explicitly requires one for isolation.
2. The user explicitly requests a new worktree.
3. The current worktree has a conflict that cannot safely be preserved and a new one is the sole safe path forward.

Large changes, convenience and potential concurrency alone do not qualify.

## Frozen checkouts

- Keep final tags, archived sources and other frozen checkouts read-only by default. Use only for evidence. Never restore them as active implementation or editing entry points.
- Put verification scripts and tests in the regular project structure, never scattered through frozen checkouts.

## Reuse and deletion

- Reuse existing worktrees first. Do not duplicate equivalent paths or branches.
- Never automatically delete an existing worktree. Before deletion, moving or overwriting verify branch, uncommitted changes and continued user activity.

## Before creation

When creation is necessary first record:

- Rationale and corresponding plan or user instruction.
- Source commit, source branch and target branch.
- Absolute destination.
- Expected lifetime and cleanup criteria.
- Dirty files in the current worktree that must be preserved.

Afterwards tell the user which worktree is primary to avoid opening the wrong project or branch.

## Project-specific constraints

Projects may add worktree rules such as canonical paths and editor isolation to their AGENTS.md or .agents/rules/. These are cross-project defaults only.
