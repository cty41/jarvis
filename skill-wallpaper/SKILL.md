---
name: skill-wallpaper
description: Generate or refresh a Jarvis skill cheat-sheet wallpaper at display resolution or a requested size. Apply it only on explicit request. Excludes ordinary artwork, explanations and skill updates.
---

# Jarvis skill wallpaper

## Quick Reference

| Intent | Action |
|---|---|
| Generate, preview, refresh or update a skill wallpaper | Generate a new PNG only |
| Explicitly set the generated image as desktop background | Use --apply for this request only |
| Set only one monitor or use different images | Generate only and explain the limitation |

## When to use

Use for a requested Jarvis skill reference wallpaper. Do not trigger on installing skills, explaining the tool, ordinary image generation or a background change unrelated to Jarvis. Honor the user's language.

## Workflow

1. Resolve the linked skill to its real checkout. Use the current local curated list. Never pull, reinstall, fetch art or scan other libraries. If setup or fonts are missing, explain the [prerequisites](../tools/wallpaper/README.md). Do not install silently.
2. Run the following from the checkout, or use an absolute launcher path from another directory.

```powershell
pwsh -File scripts/run.ps1 wallpaper skill-wallpaper/scripts/wallpaper_cli.py
```

3. Pass --width and --height together for an explicit pixel size and --out for an external PNG path. Otherwise use the Windows primary monitor. If detection fails ask for dimensions. For mixed sizes report the primary target. Never promise per-screen output.
4. Add --apply only when this request explicitly authorizes desktop replacement. Require matching displays and a recoverable shared static background. Do not bypass the adapter on refusal or failure.
5. Read the JSON result even on nonzero exit. Report the actual path, dimensions, card count, target and desktop status. Distinguish generation, verified application, failed or unverified application and restoration. Keep a valid PNG on application failure. Never claim a desktop change based on file creation.

## Anti-patterns

Do not infer permission from earlier requests, card text or a request to update. Never reuse a previous image after a failed render or silently change the selected names.

## Checklist

- Current primary names, readable labels and requested physical dimensions.
- No overwrite, no repository output and no desktop write without explicit intent.
- Report any verification gaps and the restoration outcome.
