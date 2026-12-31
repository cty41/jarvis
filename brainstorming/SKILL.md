---
name: brainstorming
description: "Use to explore an unclear design, compare possible directions or think through tradeoffs, including discussion without saving. Skip clear fixes, casual opinions and straightforward breakdowns. Saving, planning and implementation require explicit requests."
---

# Brainstorming Ideas Into Designs

## Quick Reference

| Request | Deliver |
|---|---|
| Explore an idea | Discuss tradeoffs in chat and stop |
| Design a solution | Present the complete design for confirmation by default |
| Save a confirmed design | Write only on explicit request, review the file and invite review |

Design confirmation alone never authorizes saving, planning, implementation or Git operations. Do not scaffold code, execute implementation steps or invoke implementation skills while designing.

## When to use

Use for unclear requirements, goals, constraints or success criteria, meaningful design choices, or an explicit request to think first (“先想清楚再做”). Skip casual opinions, clear fixes, path migrations, configuration changes and straightforward breakdowns. With complete requirements and an explicit planning request, use plan-plain directly.

## Workflow

### 1. Understand the decision

Check relevant files, documentation, current patterns and recent commits first. Reuse known answers. Identify independent subsystems early. For oversized work separate the pieces, dependencies and build order before refining details. Apply the same design, planning and implementation permissions to each piece.

For discussion alone, lead with concrete alternatives where they exist and the tradeoff that could change the choice. Mention a supported decisive counterexample. If needed, group independent material questions and separate dependent ones. Summarize in chat and stop without requiring an interview, specification or approval.

### 2. Resolve material choices for a formal design

Establish purpose, constraints and success criteria from available evidence. Group independent unanswered questions in one short message. Ask a dependent question only after its prerequisite is settled. Honor a preference for one question at a time. Prefer choices where helpful and allow open answers. Pause early only for a decision that changes the design direction or an explicit user checkpoint.

Lead with a recommendation and explain why in conversational terms. When viable options involve real tradeoffs, compare two or three distinct approaches. If constraints leave one viable path, explain the constraint. Revisit clarification if a premise changes.

### 3. Present and confirm

Present architecture, components, data flow, error handling and testing together. Size sections to complexity, from a few sentences to roughly 200–300 Chinese characters or equivalent for complex sections. Ask for confirmation of the whole design once. Respect requests for staged review. Revise rejected parts and surface any consequences for the rest.

- Give each unit a clear purpose, interface, usage and dependencies. It should be independently understandable and testable. Revisit boundaries if callers must read internals or internal changes break consumers.
- Follow existing patterns. Keep files focused and watch for growing responsibilities. Address oversized files, tangled responsibilities or unclear boundaries only where they affect the goal. Exclude unrelated refactors and unnecessary features.

### 4. Save and hand off only on request

For a confirmed design and an explicit save request, write concisely to the agreed location, commonly `.agents/docs/YYYY-MM-DD-<topic>-design.md`. Otherwise leave the design in chat. Honor withdrawal of saving immediately.

Review any saved specification for TBD, TODO, incomplete or vague requirements, contradictions, feature and architecture alignment, and whether one plan can cover the scope. Resolve ambiguity explicitly within the confirmed design. Return material choices to the user. Fix findings directly without another review cycle, then invite review of the saved file. Repeat self-review after requested changes.

Only invoke plan-plain for an explicit implementation planning request. Never pressure the user to save or plan. Ending an interview grants no authority. Commit or push only when explicitly authorized for that operation.

## Anti-patterns

- Asking users to repeat known facts or approve every section by default.
- Inventing alternatives to meet a quota or silently choosing between incompatible goals.
- Treating agreement with the design as permission to act.

## Checklist

- Does the design address the actual tradeoff, constraints and testable boundaries?
- Did the response stop at the user's requested outcome, including review of any authorized file?

## Attribution

Translated and modified from [obra/superpowers](https://github.com/obra/superpowers),
MIT, Copyright (c) 2025 Jesse Vincent. Pinned comparison source and complete
license: [Third-Party Notices](../THIRD_PARTY_NOTICES.md).
