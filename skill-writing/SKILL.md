---
name: skill-writing
description: "Use when creating, editing or reviewing skills for progressive disclosure and portability."
---

# Skill Writing Guide

Skills must follow progressive disclosure so agents can locate and use them correctly.

## Quick Reference

| Element | Required | Purpose |
|------|------|------|
| Frontmatter | Yes | Only name and description for Codex/OpenCode portability |
| Quick Reference | Yes | One-line table entries for quick lookup |
| When to use | Yes | Explicit triggers |
| Workflow | Yes | Steps with code examples |
| Anti-patterns | Recommended | Warn against mistakes |
| Checklist | Recommended | Check completeness |

## When to use

- Create new skill files.
- Modify existing skills.
- Review skill conformance.

## Workflow

### Jarvis authoring language

When working on Jarvis, write every new or revised instruction in English,
including descriptions, headings, prompts, references and checklist items.
Keep one authoritative version. Preserve localized trigger phrases, example
inputs, literal paths and required output strings. Keep the surrounding
explanation in English. Follow the user's language for replies.

Review the changed prose even when automated checks pass. For a legitimate
localized literal, check its role before updating its file-specific count in
`scripts/localized-literals.json`. Report findings without editing files
when asked only for a review.

### Step 1: Frontmatter

```markdown
---
name: my-skill
description: "Use when [trigger] — [core value]"
---
```

Use only name and description. Codex relies on these for discovery. OpenCode also discovers .agents/skills/<name>/SKILL.md and exposes these fields. Keep allowed-tools, argument-hint, tools and host-specific fields out of portable frontmatter. Put tool limits in Workflow.

The description must state purpose and trigger conditions because the body becomes visible only after loading.

### Step 2: Quick Reference

```markdown
## Quick Reference

| Operation | API / command |
|------|-----------|
| Action 1 | API1 |
| Action 2 | API2 |
```

### Step 3: When to use

```markdown
## When to use

- Scenario 1
- Scenario 2
- Scenario 3
```

### Step 4: Workflow

````markdown
## Workflow

### Step 1: [step name]

[explanation]

```csharp
// Code example
```

### Step 2: [step name]
...
````

### Step 5: Anti-patterns

```markdown
## Anti-patterns

| Wrong | Correct | Reason |
|---------|---------|------|
| Mistake 1 | Correct action 1 | Reason 1 |
| Mistake 2 | Correct action 2 | Reason 2 |
```

### Step 6: Checklist

```markdown
## Checklist

- [ ] Check 1
- [ ] Check 2
- [ ] Check 3
```

## Anti-patterns

| Wrong | Correct | Reason |
|---------|---------|------|
| No Quick Reference | Include Quick Reference | Enable quick lookup |
| No When to use | Include When to use | Make activation clear |
| No code example | Include a code example | Show how to implement correctly |
| No anti-patterns | Include anti-patterns | Avoid repeated mistakes |

## Checklist

- [ ] For Jarvis, all operational prose is in English and every localized literal has a specific purpose.
- [ ] Frontmatter includes name and description.
- [ ] Only name and description. Exclude host-specific fields such as allowed-tools and argument-hint.
- [ ] Quick Reference table present.
- [ ] When to use specifies trigger conditions.
- [ ] Workflow provides a step-by-step guide.
- [ ] Code example present. For instruction-only skills a fenced invocation example needs no additional runtime.
- [ ] Anti-patterns included (recommended).
- [ ] Checklist included (recommended).

For Jarvis extensions also follow the repository extension principles. Verify semantic parity against the original clauses and declare runtime groups, probes and tests for bundled code.
