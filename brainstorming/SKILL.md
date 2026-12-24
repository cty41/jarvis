---
name: brainstorming
description: "Use to explore an unclear design, compare possible directions or think through tradeoffs, including discussion without saving. Skip clear fixes, casual opinions and straightforward breakdowns. Saving, planning and implementation require explicit requests."
---

# Brainstorming Ideas Into Designs
## Quick Reference
Help the user turn uncertain ideas into a complete design and specification.

Understand the current project first. For formal design refine requirements one question at a time, then present the design for confirmation. For exploratory discussion use the short path below.

<HARD-GATE>
Until the user confirms the design do not invoke implementation skills, scaffold code or execute implementation steps. If the user only wants discussion without saving, give the current design conclusions in chat and stop.
</HARD-GATE>

## When to use

- Requirements, goals, constraints or success criteria are unclear.
- Multiple design directions require tradeoffs.
- Settle design before action to avoid rework.
- The user explicitly asks to think it through first (“先想清楚再做”).

**Skip this skill for:**
- Fully clear requirements ready for plan-plain.
- Direct planning or task breakdown requests with complete information.
- Clear bug fixes, path migrations and configuration changes.

## Workflow
### Discussion only

When exploring an idea without a specification, start with concrete alternatives and the tradeoff that could change the choice. Ask at most one material question at a time if needed. Flag a decisive counterexample when supported. Summarize in chat and stop. Do not force an interview, a written plan or design approval.

### Formal design checklist
For a requested design or specification complete in order:

1. **Explore context** — relevant files, documents and recent commits.
2. **Clarify one question at a time** — purpose, constraints and success criteria.
3. **Propose two or three approaches** with tradeoffs and a recommendation.
4. **Present the design** in sections suited to its complexity. Obtain confirmation for each.
5. **Save on demand** only when explicitly requested at the agreed project location, commonly .agents/docs/YYYY-MM-DD-<topic>-design.md.
6. **Review any saved specification** for placeholders, contradictions, ambiguity and scope.
7. **Hand off only when needed** — invoke plan-plain only on explicit implementation planning requests. Never automatically commit.

## Formal Design Process Flow

```text
Explore project context
    ↓
Clarify one question at a time
    ↓
Offer two or three approaches
    ↓
Present design ← revise if rejected
    ↓
Write the design only if requested
    ↓
Review any saved specification and invite user review
    ↓
Stop for discussion only. Invoke plan-plain only if explicitly asked for implementation planning
```

Concluding the design in chat is sufficient. Do not automatically write files, commit or invoke plan-plain. Only plan-plain may follow for implementation planning. Writing and committing each require explicit authorization.

## The Process

### Understanding the idea

- Inspect current files, documentation and recent commits first.
- Assess scope before asking. Flag independent subsystems immediately and avoid refining details prematurely when work needs splitting.
- Help split oversized work into subprojects. Identify independent pieces, relationships and build order. Each follows its own brainstorming → plan-plain → implementation cycle under the same permissions.
- For manageable work refine one question at a time. Ask only about gaps, never repeat answered questions.
- Prefer multiple choice but allow open questions.
- Ask one question per message. Split deeper topics across messages.
- Focus on purpose, constraints and success criteria.

### Exploring approaches

- Present two or three distinct approaches and tradeoffs.
- Present conversationally with a recommendation and rationale.
- Lead with the recommended approach and its reasons.

### Presenting the design

- Present the design when you understand what to build.
- Size sections to complexity, from a few sentences to roughly 200–300 Chinese characters or equivalent for complex sections.
- Ask whether each section is correct before proceeding.
- Cover architecture, components, data flow, error handling and testing.
- Be ready to return to clarification.

### Design for isolation and clarity

- Split systems into smaller units with a clear purpose and interface, independently understandable and testable.
- For each unit explain what it does, how to use it and its dependencies.
- Can a caller understand it without reading internals? Can internals change without breaking consumers? If either fails, revisit boundaries.
- Small, clearly bounded units fit reasoning context more easily. Focused files improve editing reliability. Growth often signals excessive responsibilities.

### Working in existing codebases

- Explore existing structure before proposing changes. Follow current patterns.
- Include targeted improvements when existing problems affect this task, such as oversized files, unclear boundaries or tangled responsibilities.
- Avoid unrelated refactoring. Serve the current goal.

## After the Design

### Documentation

- Save the confirmed design only on explicit request to the agreed location, commonly .agents/docs/YYYY-MM-DD-<topic>-design.md.
- Write clearly and concisely.
- Never automatically run git commit or git push. Commit only on explicit request.

### Spec Self-Review

Review the saved specification with fresh eyes:

1. **Placeholders:** Check for TBD, TODO, incomplete sections and vague requirements. Fix every instance.
2. **Consistency:** check for contradictions between sections and alignment of architecture with features.
3. **Scope:** can one implementation plan cover it or should it be split?
4. **Ambiguity:** if a requirement admits two interpretations choose one and state it explicitly.

Correct findings directly without another review cycle.

### User Review Gate

After the saved document passes self-review ask the user to review it. Repeat self-review after requested changes. For chat-only conclusions stop after giving them. Never pressure the user to save or start planning.

### Transition to implementation

- Invoke plan-plain only when explicitly asked for an implementation plan.
- Do not invoke any other implementation skill. Only plan-plain may follow for planning.
- Ending an interview, discussion or design confirmation never grants writing, commit or execution permission.

## Key Principles

- **One question at a time** — avoid overwhelming the user.
- **Prefer multiple choice** — easier to answer than open-ended questions.
- **YAGNI** — remove unnecessary features from all designs.
- **Explore alternatives** — always compare two or three approaches before settling.
- **Confirm incrementally** — present the design and obtain confirmation before continuing.
- **Backtrack flexibly** — return to clarification when something does not make sense.

## Anti-patterns

| Wrong | Correct | Reason |
|------|------|------|
| Mandatory brainstorming for everything | Trigger only for unclear needs | Avoid overdesign and wasted time |
| Multiple questions at once | One at a time | Prevent missed or incomplete answers |
| Design without comparison | Compare two or three approaches before narrowing | Avoid premature lock-in |
| Wrong design location | Follow .agents/docs/ conventions | Match project organization |
| Unauthorized writing, commit or plan-plain | Stop after discussion and invoke plan-plain only for explicit planning requests | Writing and committing require explicit authority |

## Checklist for formal designs

- [ ] Explored project context.
- [ ] Clarified key questions one at a time.
- [ ] Offered two or three approaches and obtained a choice.
- [ ] Presented and confirmed each section.
- [ ] For discussion alone provided conclusions without writing or committing.
- [ ] Saved only on request, reviewed and invited user review if saved.
- [ ] No automatic Git commit.
- [ ] Invoked plan-plain only for explicit implementation planning.

## Attribution

Translated and modified from [obra/superpowers](https://github.com/obra/superpowers),
MIT, Copyright (c) 2025 Jesse Vincent. Pinned comparison source and complete
license: [Third-Party Notices](../THIRD_PARTY_NOTICES.md).
