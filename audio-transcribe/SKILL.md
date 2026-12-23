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

Requires `uv` and `ffmpeg` on PATH. Run from any directory:

```powershell
pwsh -File <checkout>/scripts/run.ps1 audio audio-transcribe/scripts/transcribe.py "<audio path>" [--language en] [--model small|medium|large-v3]
```

The script prints JSON `{language, duration, segments:[{start,end,text}]}` to stdout. Prepare with scripts/setup.ps1 -Group audio. Models are offline by default. Explain download size (medium about 1.5 GB) and network use before passing --download-model with explicit consent. On failure, report the script's stderr; if `uv` or `ffmpeg` is missing, tell the user which one to install.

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
