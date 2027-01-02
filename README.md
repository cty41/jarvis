# Jarvis

English · [简体中文](README.zh-CN.md)

Reusable [Agent Skills](https://agentskills.io/specification) for local hosts including Codex, Cursor and Claude Code. Review the files before installing. Keep personal data, credentials and machine configuration outside this repository.

## Install and inspect

Run from a stable checkout using PowerShell 7.2+. Windows is the tested platform. macOS and Linux support remains unverified. Keep the checkout in place because the installer links directories.

```powershell
pwsh -File scripts/install-user.ps1 -DryRun
pwsh -File scripts/install-user.ps1
pwsh -File scripts/smoke.ps1
pwsh -File scripts/doctor.ps1 -Json
```

The default user installation links 17 skills under ~/.agents/skills and manages a short skill-selection block in CODEX_HOME/AGENTS.md (normally ~/.codex/AGENTS.md). The index itself loads only on demand. Pass -SkipSkillSelection on each install or removal to leave this block untouched. Project installs never change user rules. Ordinary user removal removes the owned block. No Python or package installation is required for instruction-only use. Interactive installation also checks prerequisites. Smoke verifies link ownership and reachability. Doctor reports link, runtime, configuration and functional evidence separately. It can launch a headless browser with synthetic text. It never reads private libraries, fetches models or proves actual host activation.

- Add `-IncludeClaude` for ~/.claude/skills in user scope. Hosts scanning both roots may see duplicates.
- Use `-Scope Project -ProjectRoot <project>` for project links. Pass the same scope to smoke and `-ProjectRoot <project>` to doctor.
- Use `-Json` for machine output. Run doctor separately after JSON installation.
- Repeat installation after pulling updates. Run doctor and repeat setup for stale groups. To recover, restore a consistent known-good checkout and lockfiles, then prepare those groups again.
- Preview removal with `-Remove -DryRun`, then remove with the same scope and `-Remove`. Unowned links, broken links, real directories, user data, configuration, environments and models are preserved. Inspect conflicts before retrying.

## Choose capabilities

| Skills | Purpose | Preparation |
|---|---|---|
| eli5, deep-research | Accessible explanations and direct research. Delegate only when explicitly authorized and worthwhile | Host tools including research access where needed |
| brainstorming, plan-plain | Confirm designs as a whole by default and write actionable plans | Planning alone never authorizes implementation |
| grill-me, grilling | Explicitly requested design interviews | Keep both skills together |
| manual-qa-handoff, session-handoff | Human acceptance and portable session context. Direct invocation or a handoff request exports Markdown with a clickable absolute path unless chat-only or read-only. Automatic transitions never write | Project access as authorized |
| skill-wallpaper | Generate a Jarvis skill reference PNG, optionally apply on Windows | wallpaper, local fonts |
| project-doc-organization, skill-writing | Maintain documents and author skills | Follow project rules |
| memo-inbox | Explicit local notes | base and [local configuration](memo-inbox/SKILL.md) |
| knowledge-maintenance | OKF-lite project index | base, tools/okf-lite and Git for impact analysis |
| life-knowledge | Local knowledge vault | Bundled PowerShell kit and an explicit vault path or profile |
| answer-export | Original, conclusions or collection in Markdown (default), PDF or both | base or pdf |
| audio-transcribe | Local recordings | audio, FFmpeg and a cached Whisper model |

### Capture a regression case

`eval-capture` is included by default, with no runtime dependencies. Ask
“Turn that correction into an eval” or “Extract cases from these two excerpts.”
Only specified, accessible history is considered. Optional Scope Guard can
offer capture once after an important correction when already active. No
background monitoring or guaranteed activation. Drafts stay in chat unless
saving to a specific destination is authorized. Keep private cases private.
After pulling updates, rerun the default installer for a new link or copy
the skill directory, then start a fresh session. Scope Guard alone does not install it.

## Prepare only the groups you need

Install uv before setup. Each command below is independent. Setup may download Python 3.13 and packages from PyPI. It uses uv.lock and separate environments under the user's local application data directory, keyed by checkout and group. The pdf group also downloads integrity-checked KaTeX and Mermaid archives from registry.npmjs.org. The Python renderer requires no system Node.js or npm.

```powershell
pwsh -File scripts/setup.ps1 -Group base
pwsh -File scripts/setup.ps1 -Group pdf
pwsh -File scripts/setup.ps1 -Group audio
pwsh -File scripts/doctor.ps1 -Skill answer-export
pwsh -File scripts/run.ps1 base memo-inbox/scripts/memo_inbox.py --help
```

Resolve linked skills to their real checkout. Run scripts via the absolute path to scripts/run.ps1 with a group and a checkout-relative script name. Inputs and targets resolve from the caller's working directory. For a copy deployment retain the checkout structure including scripts, lockfiles, shared tools, referenced skills and assets. Re-run setup on the destination. A single SKILL.md supports instruction-only reading.

- [PDF examples](tools/pdf-render/README.md). Set JARVIS_CHROMIUM to a trusted executable if discovery fails. Check final pagination and glyphs.
- [Transcription](audio-transcribe/SKILL.md) uses cached models by default. Only pass --download-model after approving network use and size (medium about 1.5 GB). Request both original and translation for the former bilingual behavior.
- [Wallpaper](tools/wallpaper/README.md) uses the wallpaper group with Pillow. [Archive](tools/imgur-archive/README.md) needs Windows, Tk and network access for public collections. The archive tool remains standalone. The skill-wallpaper link is installed by default. See [wallpaper operation and recovery](tools/wallpaper/README.md) for details. Refreshing generates a new PNG only. Explicit application requires matching Windows monitors and one recoverable static background. Use explicit dimensions elsewhere. Keep the full checkout and rerun setup for the wallpaper group after upgrades. Removal unlinks the skill and preserves images and desktop settings.

## Optional Scope Guard

For complex work, install scope-guard alongside plan-plain. Target All (default), Codex, Cursor or Qoder with -HostTarget. This optional user-scope path targets Windows desktop hosts. Avoid simultaneous manual and managed installation of the same rule.

```powershell
pwsh -File scripts/install-user.ps1 -ScopeGuard -IncludeRules -DryRun
pwsh -File scripts/install-user.ps1 -ScopeGuard -IncludeRules
pwsh -File scripts/install-user.ps1 -ScopeGuard -Status -Json
pwsh -File scripts/smoke.ps1 -ScopeGuard -HostTarget All -Json
```

Omit -IncludeRules for links alone. Codex and Cursor share ~/.agents/skills. Qoder uses ~/.qoder/skills. The installer manages only its marked block in CODEX_HOME/AGENTS.md (default ~/.codex). Preserve personal edits and resolve override or ownership conflicts. Use -RulesOnly for existing links. Paste the [short rule](scripts/user-instructions/scope-guard.md) into Cursor User Rules and Qoder User Rules (Always Apply) manually. Reload each host and check activation in a fresh session.

Preview removal with -ScopeGuard -Remove -DryRun. Omit -DryRun to remove, adding -RulesOnly to keep links. Remove manual IDE rules separately. Preserve ~/.jarvis/scope-guard.json for ownership checks. Shared and pre-existing links are protected.

## Contributing and testing

Follow [AGENTS.md](AGENTS.md). Develop against the common Python baseline. Prepare dev and pdf for validation. Install Pester 5.5+ and, for legacy compatibility tests only, Node 22.16+ and run npm ci in tools/pdf-render.

```powershell
pwsh -File scripts/setup.ps1 -Group dev
pwsh -File scripts/setup.ps1 -Group pdf
pwsh -File scripts/validate.ps1
```

-Quick permits missing PDF groups during development. Inspect all skips, including environment-specific tests and the optional external skill validator. Before publishing run the full checks, isolated install and removal, and [host behavior cases](scripts/activation-cases.md). Platform and host results must be reported separately.

## License and attribution

Original work © cty41 under the [MIT License](LICENSE). Some methods were originally ported from the author's `tactics` project (MIT). Brainstorming adapts obra/superpowers, eli5 adapts DreambigOu/ELI5, and deep-research adapts google-gemini/demolab under Apache-2.0. See [third-party notices](THIRD_PARTY_NOTICES.md) and the [vault kit license](life-knowledge/kit/LICENSE). Personal notes, health records and other local data are outside this distribution.

## Direct Python after setup

PowerShell 7 drives installation, setup, diagnosis and the checked launcher. uv resolves the locked environment during setup. After setup use the printed Python entry directly from any directory, e.g. `"<pdf-python>" -X utf8 -B "<checkout>/answer-export/scripts/export.py" --format pdf --out "<external.pdf>"` with UTF-8 stdin. Substitute the actual paths. Keep all arguments following the script unchanged. This bypasses the launcher's freshness check. Repeat setup after updates, moving the checkout or reverting versions. Only Windows was exercised here.

## Global user rules

Use PowerShell 7 on Windows desktop with the existing installer prerequisites. No extra runtime or model is needed. Only skill-selection for Codex is enabled by default during user installation. Other rules are opt-in. Select one ID at a time for rule-only operations.

```powershell
./scripts/install-user.ps1 -GlobalRule concise-output -HostTarget Codex -DryRun
./scripts/install-user.ps1 -GlobalRule concise-output -HostTarget Codex
./scripts/install-user.ps1 -GlobalRule concise-output -Status -Json
./scripts/install-user.ps1 -GlobalRule concise-output -HostTarget Codex -Remove
```

- [concise-output](scripts/user-instructions/concise-output.md) works without a skill when enabled. Detail follows the question and the context readers need, with no default length target. Explicit length and depth requests, evidence and complete deliverables still take priority.
- [scope-guard](scripts/user-instructions/scope-guard.md) directs complex tasks to the skill. Install links first with `-ScopeGuard -HostTarget Codex` (select the intended host), then substitute `scope-guard` in the examples. The original `-ScopeGuard -IncludeRules` workflow and record still work. Rule-only removal preserves links. Do not mix the two command forms.
- The default target All includes Codex, Cursor and Qoder. Codex manages a marked block in CODEX_HOME/AGENTS.md (default ~/.codex/AGENTS.md). Cursor User Rules and Qoder User Rule (Always Apply) require manual paste, replacement and removal of the selected text. Status cannot verify manual settings. Reload each host and verify in a new session. Other hosts may use the English text manually. No automatic support is claimed for them or for other operating systems.
- After pulling updates, repeat the install command. Keep ~/.jarvis/scope-guard.json and ~/.jarvis/global-rules/ records. For conflicts, back up the instructions and records, inspect overrides and changed markers, then restore matching originals before retrying. Never delete ownership records to force an update.
- `manual-existing` preserves an identical unmarked paragraph. Check for paraphrases yourself. To opt into management, back up the file, remove only the confirmed manual paragraph, preview and install. On failure, check for concurrent edits before restoring the backup.

## Document export and on-demand selection

The 17 default entries include compatibility names. Scope Guard is optional. “Export the last reply” preserves the original as Markdown. “Export our final conclusions” synthesizes revisions and qualifies assumptions. Request PDF, both formats or an A5 booklet explicitly. The answer-to-pdf skill is retired. Remove only its verified old directory link on upgrade. Keep the checkout’s answer-to-pdf directory for internal scripts. Outputs stay local. Dual outputs reserve the same numbered stem without overwriting existing files. A PDF failure in dual mode retains successful Markdown.

Keep the full linked checkout. Prepare base for Markdown or pdf for PDF and both. Check doctor.ps1 -Skill answer-export for both modes. Run from the checkout with UTF-8 stdin. Redirect bytes directly for originals, avoiding object pipelines that change newlines.

    pwsh -File scripts/run.ps1 base answer-export/scripts/export.py --out report.md
    pwsh -File scripts/run.ps1 pdf answer-export/scripts/export.py --format both --out report.md

A+D covers Jarvis only. Match descriptions first. Consult the [index](skills-index.md) only for unresolved complex choices, reuse it and fall back to descriptions if missing. Review scripts/skill-index.json on additions, removals, renames and trigger changes. After reviewing each flagged description and its hint, run scripts/build_skill_index.py --review NAME with base to acknowledge that single entry in scripts/skill-descriptions.json. This never rewrites hints. Run scripts/build_skill_index.py with base to regenerate or --check to compare. Removing this rule alone lasts until the next ordinary user install unless you pass -SkipSkillSelection. Host benefit is unverified. Preview, enable, check or remove as needed. Remove it from the original checkout before relocation and re-enable from the new location. Installation alone does not prove activation.

    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex -DryRun
    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex
    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex -Status
    pwsh -File scripts/install-user.ps1 -GlobalRule skill-selection -HostTarget Codex -Remove

## On-demand audio
With PowerShell 7, inspect first with `pwsh -File scripts/prepare.ps1 audio -Json`. After consent add only the needed switches. `-Install` prepares Python and locked packages via uv/PyPI. `-InstallFFmpeg` uses the displayed WinGet, Homebrew or Debian apt command without requesting elevation. Otherwise supply `-FFmpeg <absolute executable>`. Reopen the shell if PATH is stale. `-Model small|medium|large-v3` overrides medium or a saved choice. Offline loading is now automatic. -VerifyModel remains accepted. Use -DownloadModel for missing files or separately authorize -RepairModel to force a full refresh of a damaged selected model after checking memory and runtime (Hugging Face, roughly 0.5/1.5/3.1 GB respectively). Recheck space and cache settings after a failure. Use `-Save` to persist explicit verified choices under jarvis/audio.json in XDG_CONFIG_HOME, APPDATA or ~/.config in that order. Rename that file to reset. Unlinking preserves environments, software and cached models.
For real recognition add `-Sample <approved speech file> -ExpectedLanguage en -Duration 11 -Keyword1 Americans -Keyword2 country` with values matching the sample. No sample ships with the pack. Verify status and issues separately from functional evidence.

## First use and recovery
Default links do not prepare optional runtimes. PowerShell 7.2+ is required. A ready environment runs without uv. When setup needs uv and none is available, authorized -Install retrieves uv 0.12.2 from PyPI (19–23 MB), checks the pinned wheel SHA-256 and extracts only uv to the checkout-specific user cache. No global PATH changes. Manual setup requires uv or -BootstrapUv. Windows x64 tested. Windows ARM64 and macOS/Linux x64 and ARM64 untested. Other platforms need manual uv. From the checkout run `pwsh -File scripts/prepare.ps1 markdown -Json`, substituting `pdf`, `both` or `audio` as needed. The default check is offline and may launch an offline browser for PDF. Read status and issues even on exit zero. Doctor lists Markdown and PDF separately. "not enabled" needs no action until use. For "repair required" restore missing files or fix explicit paths first, then repeat with authorized preparation switches after an upgrade. "ready" indicates prerequisites only.
Use -Install only after approving the reported group (Python distribution and locked PyPI packages, size varies). Markdown uses base only. PDF and both use pdf only, including pinned registry.npmjs.org assets. Reuse an installed browser or set JARVIS_CHROMIUM to a valid executable. With separate permission add -InstallBrowser to install Chromium via Playwright if absent (potentially hundreds of MB). When details show packages and assets ready, retry with -InstallBrowser alone. The environment stamp covers Python only. Supply fonts for the source language and rerun. Browser caches, fonts and optional environments survive unlinking. No automatic retries of uncertain writes.
