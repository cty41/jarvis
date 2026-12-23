---
name: knowledge-maintenance
description: "Use when querying, ingesting, superseding, or linting a project knowledge index (OKF-lite bundle). This is for a project index, not a personal notes vault."
---

# Knowledge Maintenance (OKF-lite)

Maintain the .agents/knowledge/ OKF-lite bundle to navigate current designs, active plans, code and tests.

## Quick Reference

| Action | Entry |
|---|---|
| Query | .agents/knowledge/index.md, reading progressively from the root |
| Impact | pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <bundle> report --worktree |
| Sync scope (preview before authorized --write) | pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <bundle> sync --worktree --scope <scope> |
| Validate | pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/validate_bundle.py --repo-root <project> --bundle <bundle> |
| Tool tests | Use the managed dev interpreter in the Lint example below when tests apply. |

## Locating OKF tools

- Default to tools/okf-lite/ under the global skills checkout (<skills-checkout>), with its base environment prepared. Never assume it exists in the target project.
- Always specify --repo-root <project> and --bundle <project>/.agents/knowledge (or OKF_BUNDLE). Avoid running against the wrong directory.
- **Project overlays take priority.** Read project AGENTS.md command mappings (such as Tools/okf/*) and .agents/rules/knowledge-maintenance.md first. Follow their tooling, commands, frontmatter contracts, scope vocabulary and prohibitions instead of default paths.

## When to use

- Query or update current cross-system status.
- Sync affected scopes after changes to code, assets, tests or authoritative documents.
- Ingest external material, supersede concepts or repair indexes, frontmatter or links.
- Preserve discoverability and historical relationships while cleaning documents and plans.

## Authority boundaries

- Current design comes from the topic authority in .agents/docs/. brainstorm.md holds temporary ideas only.
- Current tasks come only from active plans in .agents/plans/ with pending work.
- Current behavior comes from code, assets and tests.
- OKF-lite provides summaries, relationships, verified revisions and navigation.

After plan completion derive outcomes from implementation and authoritative docs. Never reference a deleted plan as current fact. Preserve historical concepts and relationships through superseded or archived status without physical deletion.

## Workflow

### 1. Progressive query

Start at the root index. Read only relevant child indexes and concepts. Follow repo_paths to primary sources. Never load the entire bundle first. Stop query work here without sync, validator or tool unit tests.

### 2. Impact detection

For worktree changes first run:

```powershell
pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <project>/.agents/knowledge report --worktree
```

Handle only scopes affected by this task. Exclude unrelated edits by others. Use scope vocabulary mapped in the project's AGENTS.md. Never assume a default list in this skill repository.

### 3. Update concepts and relationships

- Only one active entry per scope.
- Valid frontmatter paths, status, revision and fingerprint.
- Express relationships in Markdown body links too.
- Add new concepts to child indexes and directories to parent indexes.
- Set superseded_by on replaced concepts with superseded status and a body link. Mark completed slices archived.

### 4. Log and sync

Record Creation, Update, Deprecation or Lint in root log.md only when knowledge state changes. After updating prose handle each affected scope separately:

Preview without --write first. Confirm scope and permission before writing only the current scope:

```powershell
pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <project>/.agents/knowledge sync --worktree --scope <scope>
pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <project>/.agents/knowledge sync --worktree --scope <scope> --write
```

### 5. Validate

Validate the affected bundle as needed after writing. Tool repository unit tests are not prerequisites for queries or ordinary updates:

```powershell
pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/validate_bundle.py --repo-root <project> --bundle <project>/.agents/knowledge
```

## Anti-patterns

| Wrong | Correct |
|---|---|
| Scan the entire bundle first | Progress from root to child index to concept |
| Treat index as implementation authority | Verify implementation and tests under repo_paths |
| Duplicate an entire design or plan | Summarize and link to the authority |
| Treat completed plans as current evidence | Rebuild conclusions from docs, code, assets and tests |
| Present brainstorm ideas as current status | Verify and promote into designs, gaps or plans |
| Delete obsolete concepts | Retain historical relationships via superseded or archived |
| Sync all reported scopes | Sync only those affected by this task |

## Checklist

- [ ] Read progressively and verified primary sources.
- [ ] At most one active concept per catalog_scope.
- [ ] repo_paths, body links, indexes and logs synchronized.
- [ ] Completed plans no longer serve as current factual sources.
- [ ] Impact detection, scope sync, validator and unit tests passed where required by the workflow.

## Standalone defaults when no project overlay applies


### Concept frontmatter (OKF-lite)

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

### Reserved files

- index.md provides progressive navigation. The root index may declare okf_version in frontmatter. Child indexes use no frontmatter.
- log.md records changes in descending ## YYYY-MM-DD order.
- Read-only queries never write logs. Log Creation, Update, Deprecation or Lint only when knowledge state changes.

### Workflow

#### Query

1. Start at .agents/knowledge/index.md.
2. Open relevant concepts progressively without loading the whole bundle.
3. For current implementation questions verify code and tests referenced by repo_paths.
4. Default to read-only. Ordinary questions never modify the knowledge base.

#### Ingest

1. Search for the existing catalog_scope.
2. Read original material and affected primary sources.
3. Update existing concepts and avoid duplicate pages per session.
4. Update relationships, directory indexes and root log.
5. Run pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/validate_bundle.py --repo-root <project> --bundle <bundle> using the project's mapped tool location.

#### Source Change Sync

Use this source-change workflow only after a change to code, assets, tests, designs, plans, rules, authoritative documents or tools that affects monitored sources. Routine edits to index prose alone follow the ordinary update workflow above. Project overlays take precedence, including their required gates. Read-only queries stop before any sync. For ingest run the bundle check above without adding tool tests.

1. Run pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <bundle> report --worktree.
2. Include only changes introduced by this task. Exclude unrelated pre-existing changes.
3. Read affected concepts and actual diffs. Update changed conclusions.
4. For each genuinely affected scope run pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/catalog_impact.py --repo-root <project> --bundle <bundle> sync --worktree --scope <scope> --write after authorized preview.
5. For this source-change workflow run bundle validation and unit tests. Always test changes to the tools themselves.

sync automatically updates only timestamps, source fingerprints and root log. The agent must check prose semantics. Map uncovered monitored paths to existing scopes, create concepts or explicitly ignore after review.

#### Supersede

1. Keep the old file.
2. Set old status to superseded and fill superseded_by.
3. Explain the relationship in both directions in the bodies.
4. Update index and log.

#### Lint

Substitute the checkout, project and bundle paths. Run the validation line for bundle checks. Run the remaining block for required tool tests only. Verify the reported test count is positive.

```powershell
pwsh -File <skills-checkout>/scripts/run.ps1 base tools/okf-lite/validate_bundle.py --repo-root <project> --bundle <bundle>
$checkout = '<skills-checkout>'
. "$checkout/scripts/environment.ps1"
if (!(Test-JarvisEnvironment dev)) { throw 'Prepare scripts/setup.ps1 -Group dev in the Jarvis checkout' }
& (Get-JarvisPython dev) -B -X utf8 -m unittest discover -s "$checkout/tools/okf-lite" -p "test_*.py"
if ($LASTEXITCODE) { throw 'OKF-lite tests failed' }
```

Treat broken links inside the bundle as errors.

### Prohibitions

- Do not treat all of .agents/ as the index bundle.
- Do not convert individual chat messages into concepts.
- Do not duplicate full source code or extensive design excerpts in the index.
- Do not infer current behavior solely from synthesis pages.
- Ordinary ingest must never automatically change AGENTS.md, rules or skills.
