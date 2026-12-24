---
name: audio-transcribe
description: "Use when the user asks to transcribe or translate a local audio recording (录音、语音转文字、音频翻译). Do not use for text-to-speech, reading text aloud, or live/realtime dictation. Run the bundled local faster-whisper script and proofread the transcript."
---

# Audio Transcribe

Turn a local audio recording into a proofread transcript and, on request, a full translation, using a bundled offline script.

## Quick Reference

| Situation | Action |
|---|---|
| Audio path given | Run the bundled script, then proofread |
| Language stated by the user | Pass `--language <code>` |
| Long recording or slow machine | Default `medium`; offer `small` for speed, `large-v3` for accuracy |
| Translation requested | Full-text translation following the original paragraphs |
| Side-by-side table | Only when the user explicitly asks |
| Saving | Only when asked; confirm the path first |

## When to use

- The user shares an audio file (m4a, mp3, wav, aac, ogg, opus, flac, amr, mp4, webm) and wants its words.
- The user wants a recording translated, summarized after transcription, or checked for language errors.

Do not trigger for live dictation or for audio the user has not provided as a local file.

## Workflow

### Step 1: Transcribe

Validate the local file and supported extension before preparing anything. From the real checkout use PowerShell 7 and run `pwsh -File <checkout>/scripts/prepare.ps1 audio -Json` with the selected -Model and -FFmpeg overrides if any. Inspect status and issues. A cache hit alone does not prove recognition.

Reuse working dependencies. For missing items explain the reported source, estimated size (say when unknown), network, disk and privilege implications. If uv is needed and missing, include the verified private uv download from PyPI (about 20 MB) in the -Install consent. Never require uv for a ready environment. Obtain explicit consent for software and separately for the selected model, honoring existing authorization. Without permission stop the affected action. Run the same check with only authorized switches: -Install for Python and audio packages, -InstallFFmpeg for the displayed platform command, -DownloadModel for missing model files. Preflight loads the selected model offline. For damaged weights, rule out runtime or memory errors and explain the full download size before separately authorized -RepairModel. This refreshes only that model and verifies it offline before saving. Never retry a failed download implicitly. Use -Save only on explicit request to persist a verified choice. Follow the [preparation guide](../README.md) for repairs. Recheck status and continue the original request immediately on success, carrying the selected --model and --ffmpeg path through to the command. Never silently change models.

Run from any directory:

```powershell
pwsh -File <checkout>/scripts/run.ps1 audio audio-transcribe/scripts/transcribe.py "<audio path>" [--language en] [--model small|medium|large-v3]
```

The script prints JSON `{language, duration, segments:[{start,end,text}]}` to stdout. Prepare with scripts/setup.ps1 -Group audio. Models are offline by default. Explain download size (medium about 1.5 GB) and network use before passing --download-model with explicit consent. On failure, report the script's stderr; if a dependency fails, report the specific repair and resume only after it succeeds.

### Step 2: Proofread

- Keep the speaker's original wording; do not silently fix grammar.
- Mark likely mis-hearings inferred from context as `[guess]` and unintelligible parts as `[?]`.
- Merge fragments into natural sentences and paragraphs.

### Step 3: Translate and present

For transcription alone return the original only. Translate only when requested, using the requested target language. If translation is requested without a target, translate to Chinese or to English for Chinese sources. For bilingual output present:

1. the proofread original text;
2. a coherent full-text translation that follows the original paragraphs, rendering `[guess]` content naturally;
3. optional notes, such as grammar suggestions, in a separate section only when useful.

### Step 4: Save on request

Save as Markdown only when the user asks. Confirm the target path; never write next to the source recording without confirmation.

## Anti-patterns

| Wrong | Correct | Reason |
|---|---|---|
| Correct the speaker's grammar in the transcript | Keep the original; list suggestions separately | Preserves the record |
| Default to a sentence-by-sentence table | Full-text translation | Reads as prose |
| Present guesses as certain | Mark `[guess]` / `[?]` | Honest about ASR limits |
| Install `uv` or `ffmpeg` silently | Tell the user what is missing | Software installs need consent |

## Checklist

- [ ] Script ran and returned JSON, or its error was reported
- [ ] Transcript keeps original wording with uncertain parts marked
- [ ] Full-text translation provided only if requested, in the requested language
- [ ] Files written only after the user asked and confirmed the path
