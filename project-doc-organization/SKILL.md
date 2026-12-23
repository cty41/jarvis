---
name: project-doc-organization
description: "Use when the user explicitly asks to organize, move, or reconcile project documentation (design docs, plans, usage guides). Prefer the project's existing layout; do not restructure or delete files without authorization."
---

# Project documentation organization

Keep .agents/ documentation short, current and discoverable. Separate design, planning, implementation and OKF responsibilities.

## Quick Reference

| Content | Location | Lifecycle |
|---|---|---|
| Current design and usage | .agents/docs/ | Maintain continuously. Merge or remove stale material with authorization |
| Temporary ideas | .agents/docs/brainstorm.md | Unverified. Promote when mature and remove original entries when authorized |
| Active executable plans | .agents/plans/ | Delete with authorization after implementation and transfer of lasting knowledge |
| Cross-system synthesis and navigation | .agents/knowledge/ | Maintain under OKF-lite rules |
| Implementation facts | Code, assets and tests | Final authority for current behavior |

## When to use

- Creating, moving, merging or deleting designs, plans and guides.
- Handling the plan lifecycle after implementation.
- Reconciling conflicting documents on one subject.
- Choosing between docs, plans, knowledge and code comments.

## Classification rules

### `.agents/docs/`

Keep current system design, data flow, constraints and usage. Prefer one authoritative document per topic. Do not accumulate phase audits, temporary verification results or plans absorbed by implementation.

brainstorm.md is an explicit exception for unverified temporary ideas only. Never treat it as design authority. Move mature ideas to authoritative designs, confirmed gaps to project-known-gaps.md and create a formal plan only after deciding to proceed.

### `.agents/plans/`

Retain only settled plans requiring execution. Require clear scope, tasks, acceptance and handoff context. Keep drafts out. Completed plans cannot serve as current designs.

### `.agents/knowledge/`

Store OKF-lite concepts, indexes and logs for summaries, relationships and navigation. Do not duplicate entire designs or plans, or substitute the index for code, assets or tests. See knowledge-maintenance.

## Workflow

1. Follow existing project conventions first. Do not create a directory hierarchy or brainstorm.md just because this skill mentions .agents/.
2. Write or merge design conclusions into the agreed authority only when explicitly asked to organize them.
3. Save only settled plans with user authorization to save.
4. During implementation use the plan as task entry and verify outcomes from code, assets and tests.
5. Require authorization before cleanup deletes or moves files. Git history never implies permission.
6. Update affected index scopes via knowledge-maintenance only when the project already uses OKF or .agents/knowledge/.

## References

- Use relative links between Markdown documents.
- Never cite deleted phase plans as current authority.
- Provide verifiable code, asset or test paths for implementation claims.
- Keep images only for visual relationships that text cannot accurately express. Screenshots alone do not verify functionality.

## Anti-patterns

| Wrong | Correct |
|---|---|
| Keeping completed plans permanently | Transfer lasting knowledge before authorized deletion |
| New design per stage | Update the authoritative topic document |
| Historical audits as current behavior | Verify code, assets and tests |
| Entire designs in indexes | Summarize and link to primary sources |
| New archives for deleted content | Use Git history |
| Treating brainstorm entries as approved requirements | Resolve the design or verify the gap |

## Checklist

- [ ] Document types match locations.
- [ ] No `brainstorm.md` entry treated as current design or an implementation commitment.
- [ ] No competing current authorities per topic.
- [ ] Active plans still require work.
- [ ] Lasting knowledge transferred from completed plans and residual work recorded in consolidated gaps or new plans.
- [ ] Related links, knowledge scopes and indexes synchronized.
