# Jarvis — authoring rules

Jarvis is a general-purpose, user-level, cross-project skill pack. It contains
reusable methods only. Personal notes, health records, and machine-specific
paths stay in the user's local libraries, never in this repository.

## First, decide which kind of request this is

- **Using Jarvis skills:** the skills are installed in a user or project skill
  root and are triggered by their own `description`. Do not restate trigger
  conditions here. For installing or updating, follow [README.md](README.md).
- **Changing Jarvis itself** (adding, editing, or removing skills, the
  installer, or scripts): follow the rules below and run `scripts/validate.ps1`
  when done.
- **Working with ordinary memos** the user explicitly asked to record
  (「记一下」or「归档」): write only to the local default notes library, using
  `memo-inbox`. Do not write memos into this checkout or to git.
- **Working with a personal knowledge vault:** use `life-knowledge` against a
  user-specified local vault path or local profile. Do not copy vault content
  into this repository.
- **Health, mood screening, or illness-tracking requests:** those methods are
  not part of this pack. Do not add personal health data here.

Do not commit or push unless the user asks explicitly, and do not touch
untracked files in this checkout that are unrelated to the skill pack.

## Non-negotiable

1. **Flat only.** A skill is `<skill-name>/SKILL.md` at the repository root.
   Nested skill groups (e.g. `prod/grill-me/SKILL.md`) are invisible to standard
   discoverers (Cursor, Codex, Claude Code, and other Agent Skills hosts) and
   are rejected by the nesting audit in `scripts/validate.ps1`.
2. **Portable frontmatter.** `SKILL.md` frontmatter contains exactly `name` and
   `description`. No tool-specific fields (`allowed-tools`, `argument-hint`,
   `tools`, …). Tool limits belong in the body. This is a conservative profile
   for portability; it does not claim that the Agent Skills standard forbids
   additional fields.
3. **Progressive disclosure.** Every skill provides, in order:
   Quick Reference → When to use → Workflow → Anti-patterns (recommended) →
   Checklist (recommended). Long templates, formal contracts, and examples go
   in `references/` and are read when needed.
4. **No project-specific or personal content.** No mention of a particular
   person's machine paths, family or health facts, or a private repository
   address. Project conventions are parameterized in the skill body or mapped
   by the project's own `AGENTS.md`.
5. **Nothing sensitive.** No tokens, personal data, credentials, or
   machine-specific usernames.
6. **Scripts live with their skill.** Deterministic, error-prone steps belong in
   scripts inside the skill's own directory (`<skill>/scripts/` or a bundled
   kit), referenced relative to the skill. Judgment stays in `SKILL.md`. Every
   bundled script ships with tests that `scripts/validate.ps1` runs.
   `knowledge-maintenance` uses repo-root
   `tools/okf-lite/`; install or copy that closure with the skill. Likewise,
   `answer-export` uses the internal `answer-to-pdf/` engine and shared `tools/pdf-render/` directory. Prepare the base, dev and pdf groups with scripts/setup.ps1. Only legacy verification requires npm ci there.
   `skill-wallpaper` reuses `tools/wallpaper/`, `scripts/skill-index.json` and the selected skill definitions. Keep the checkout layout and prepare the wallpaper group only for rendering.
7. **Rules are templates.** Portable rules live in `rules/` and are not
   installed; projects copy them into their own `.agents/rules/`. A skill that
   refers to a rule uses a relative path.
8. **No reverse private dependency.** Jarvis must not depend on a private
   skill pack, private repository URL, or implicit checkout of one.

## Extension development principles

Apply these rules to new skills, features, shared tools and changes to existing
behavior. Preserve working legacy paths until their replacements pass
compatibility checks. Record exceptions with their rationale, alternatives,
installation cost, supported platforms and maintenance implications.

1. **English first.** Keep one authoritative English version of operational
   instructions, descriptions, references, prompts and agent rules. Use English
   for identifiers, CLI flags, configuration keys, machine values, diagnostics
   and test names. Comments and human documentation may be multilingual.
   Keep translated README files aligned on requirements and limitations.
   For every new or edited Jarvis skill, write all agent-facing prose in
   English, even when the request or expected reply is in another language.
   This includes frontmatter descriptions, headings, procedures, constraints,
   checklists, prompts and loaded references. Never add a parallel translation
   or hide instructions in examples, quotes or code blocks. Preserve literal
   triggers, user data, examples, paths and required output labels in their
   original language. Review every changed instruction for English before
   delivery. For legitimate new localized literals, review their purpose and
   update only the corresponding entries in
   `skill-writing/scripts/localized-literals.json`. Never refresh the entire
   inventory to silence a failure. The automated check detects changes to
   non-Latin text in skill Markdown, not the language or intent of prose.
2. **Follow the user's language.** Respect explicit output preferences and
   preserve source language, meaning, names and formatting unless asked to
   change them. Use UTF-8 and Unicode throughout. Allow localized triggers,
   resources and fixtures. Keep locale assumptions out of reusable logic.
   Check multilingual triggers, non-triggers and output when affected.
3. **Python first.** Use the repository's common Python baseline, uv, shared
   dependency declarations and lockfile for new runtime work. Until these
   exist, document compatibility and avoid introducing independent pins.
   Prefer standard-library unittest for Python tests and JSON for portable
   configuration. Keep platform scripts small and specific to bootstrap or
   OS integration. Justify any additional runtime or isolated version.
4. **Minimize dependencies.** Check existing skills and host capabilities
   first. For deterministic work prefer the standard library, then existing
   packages, then a new package or external program when quality warrants it.
   Avoid speculative frameworks, services, databases and containers.
5. **Reuse proven capabilities.** Keep judgment in instructions and dedicated
   code with its skill. Share genuinely reused code under tools/. Declare its
   files, assets, licenses and dependencies for linked and copied deployments.
   Resolve resources relative to their source, independent of the caller's
   working directory. Document any unsupported distribution mode.
6. **Make installation part of delivery.** Document prerequisites, supported
   versions, setup, diagnostics, repair, upgrades and removal. Check that
   programs actually start. Detect stale dependencies after updates. Keep
   link integrity, runtime readiness and functional verification distinct.
7. **Install on demand.** Separate optional features and development tools.
   Keep unrelated skills usable when a dependency is absent. Avoid global
   package changes, implicit model downloads and credentials for unused
   features. Disclose network access, large downloads and costs before setup.
8. **Protect user state.** Keep user configuration, secrets, caches, temporary
   files and user content outside the checkout. Ship only safe examples.
   Preserve user files and unowned links across updates and removal.
9. **Design for portability and compatibility.** Target Windows, macOS and
   Linux with portable paths and localized OS adapters. Identify untested
   and unsupported combinations. Preserve existing commands, formats,
   profiles, permissions and observable behavior or provide a tested migration
   and recovery path.
10. **Verify delivery.** Review reuse, dependency cost and platform impact
    before coding. Update installation metadata, documentation and validation
    together. Cover static checks, unit tests, missing dependencies and a
    minimal end-to-end example for each affected capability. Exercise fresh
    installs and upgrades when relevant. Report failures, skips and untested
    paths separately. A skipped check never counts as a pass.
    When changing skill triggers, workflows, permissions or observable output,
    consult the [behavior cases](scripts/activation-cases.md#development-regression-cases)
    before choosing checks. Start with the smallest set covering the affected
    behavior and its boundaries. Expand with the impact, reach and difficulty
    of reversing a failure. Report what you exercised and what remains
    unverified. Keep all required checks. Respect planning and read-only limits.
11. **Semantic preservation.** Before translating, migrating or refactoring,
    identify the exact source revision and compare each original clause with
    its replacement in both directions. Preserve triggers and exclusions,
    intent, decision criteria, permissions, obligation strength, prohibitions,
    exceptions, ordering, stop and recovery conditions, output contracts and
    examples that define behavior. Never silently summarize, merge away or
    weaken these details to save tokens or simplify wording. Moving a rule
    to a reference must preserve when and how it is loaded. Record the source
    and destination, evidence and disposition for every clause. Treat each
    behavior change as a separate decision requiring explicit authorization
    and rationale. Resolve ambiguity in favor of the original constraint.
    Test equivalent positive, negative and boundary cases across languages.
    For executable migrations run old and new paths on identical inputs,
    check both against the intended contract and account for every difference.
    Passing independent suites alone cannot establish equivalence.

## Gate

`scripts/validate.ps1` must be green before any push:

- `quick_validate` per skill when the skill-creator validator is installed
  (`~/.codex/skills/.system/skill-creator/scripts/quick_validate.py`);
- nesting audit (no `SKILL.md` deeper than `<root>/<skill-name>/`);
- local relative markdown links resolve;
- installer tests, OKF-lite unit tests, and bundled Pester suites pass.

In a checkout where the pack is installed, `scripts/smoke.ps1` should also be
green — the source of truth always, the links only after installation. Smoke
checks all default skills.

## Versioning

Rolling updates; tag releases only when a stable cut is needed. Update
consumers by pulling this repository and re-running `scripts/install-user.ps1`.

## Attribution

Some skills were originally ported from a personal `tactics` repository (MIT).
Do not remove the attribution note in `README.md`. Third-party material must
keep its own NOTICE entry in `THIRD_PARTY_NOTICES.md`.
