# Knowledge index maintenance (OKF-lite)

## Goal

Use the project’s existing command mapping if present. Otherwise substitute the Jarvis checkout, project root and bundle paths in the examples. Verify test discovery reports a positive count.

.agents/knowledge/ is this project's OKF-lite bundle for cross-system navigation, current state synthesis and relationships. Do not duplicate or replace designs, plans, code or tests.

## Order of authority

| Question | Primary source | Role of the index |
|----------|------------|------------|
| Design intent | Authoritative topic document in .agents/docs/ | Summarize conclusions and connect systems |
| Active execution plan | .agents/plans/ | Show status, dependencies and replacements |
| Current implementation | Code, assets and tests | Provide entry points and last verified revision |
| Agent workflow | AGENTS.md, rules and skills | Provide progressive navigation without automatically rewriting rules |

Resolve conflicts by checking primary sources and updating the index. Never overwrite primary facts with synthesis.

.agents/docs/brainstorm.md is an unverified temporary inbox. It has no design authority and is never automatically promoted into indexed concepts or known gaps.

.agents/plans/ holds only pending work. After implementation move lasting conclusions to authoritative docs and unfinished items to consolidated gaps or approved new plans. With cleanup authority delete completed plans and retain Git history. Preserve historical concepts as archived or superseded.

## Concept frontmatter (OKF-lite)

Every non-reserved concept document must include the required fields illustrated below:

```yaml
---
type: System
title: Example System
description: One sentence describing this concept's responsibility.
timestamp: 2026-01-01T00:00:00+00:00
status: active
catalog_scope: example-system
repo_paths:
  - src/Module/Example
verified_revision: d5f1730d3527
source_fingerprint: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
---
```

Rules:

- Core required fields are type, title, description and timestamp.
- Allowed status values are draft, active, superseded and archived.
- At most one active concept per catalog_scope.
- Current implementation claims require valid repo_paths and verified_revision.
- Automatically synchronized concepts also carry source_fingerprint, recording source state in the worktree for pre-commit or CI freshness checks.
- A superseded concept must set superseded_by and link to its replacement in the body.
- Use Markdown links for internal relationships.
- Cite external facts under # Citations at the end. Never copy entire external articles with unclear licensing.
- Consumers must preserve unknown frontmatter fields.

## Reserved files

- index.md provides progressive navigation. The root index may declare okf_version in frontmatter. Child indexes use no frontmatter.
- log.md records changes in descending ## YYYY-MM-DD order.
- Read-only queries never write logs. Log Creation, Update, Deprecation or Lint only when knowledge state changes.

## Workflow

### Query

1. Start at .agents/knowledge/index.md.
2. Open relevant concepts progressively without loading the whole bundle.
3. For current implementation questions verify code and tests referenced by repo_paths.
4. Default to read-only. Ordinary questions never modify the knowledge base.

### Ingest

1. Search for the existing catalog_scope.
2. Read original material and affected primary sources.
3. Update existing concepts and avoid duplicate pages per session.
4. Update relationships, directory indexes and root log.
5. Run pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/validate_bundle.py --repo-root <project> --bundle <bundle> using the project's mapped tool location.

### Source Change Sync

After changing code, designs, plans, rules or tools:

1. Run pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <bundle> report --worktree.
2. Include only changes introduced by this task. Exclude unrelated pre-existing changes.
3. Read affected concepts and actual diffs. Update changed conclusions.
4. For each genuinely affected scope run pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <bundle> sync --worktree --scope <scope> --write after authorized preview.
5. Run bundle validation and unit tests.

sync automatically updates only timestamps, source fingerprints and root log. The agent must check prose semantics. Map uncovered monitored paths to existing scopes, create concepts or explicitly ignore after review.

### Supersede

1. Keep the old file.
2. Set old status to superseded and fill superseded_by.
3. Explain the relationship in both directions in the bodies.
4. Update index and log.

### Lint

```powershell
pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/validate_bundle.py --repo-root <project> --bundle <bundle>
$checkout = '<skills-checkout>'
. "$checkout/scripts/environment.ps1"
if (!(Test-JarvisEnvironment dev)) { throw 'Prepare scripts/setup.ps1 -Group dev in the Jarvis checkout' }
& (Get-JarvisPython dev) -B -X utf8 -m unittest discover -s "$checkout/tools/okf-lite" -p "test_*.py"
if ($LASTEXITCODE) { throw 'OKF-lite tests failed' }
```

Treat broken links inside the bundle as errors.

## Prohibitions

- Do not treat all of .agents/ as the index bundle.
- Do not convert individual chat messages into concepts.
- Do not duplicate full source code or extensive design excerpts in the index.
- Do not infer current behavior solely from synthesis pages.
- Ordinary ingest must never automatically change AGENTS.md, rules or skills.
