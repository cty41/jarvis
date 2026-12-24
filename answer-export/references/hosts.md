# Current-thread sources

Prefer complete final host messages. Verify current thread and turn IDs. Check completeness before using paginated or length-limited data. Pipe original UTF-8 bytes directly to stdin without model retyping. If unavailable ask for the original file or pasted text and explicitly record manual provenance.

## Codex
In a local Windows test JSONL task_complete.last_agent_message matched the current thread API's final body. Use only when host context establishes the current thread ID. Locate sessions/YYYY/MM/DD/rollout-time-ID.jsonl under CODEX_HOME (default ~/.codex) by current thread date and exact ID. Never guess the latest log or read other threads. Stop on ID or record format mismatch.

Call the installed entry from any working directory. Variables below represent verified values including the linked checkout.

```powershell
$runner = Join-Path $checkout 'scripts/run.ps1'
pwsh -File $runner pdf answer-export/scripts/export.py --format pdf --log $currentLog --id $currentThreadId --title $topic
pwsh -File $runner pdf answer-export/scripts/export.py --format pdf --log $currentLog --id $currentThreadId --match $promptFragment --title $topic
pwsh -File $runner pdf answer-export/scripts/export.py --format pdf --log $currentLog --id $currentThreadId --turn 2 --title $topic
```

Use only completed turns. The unfinished current request is excluded. Switch to complete host originals for rollback, compaction loss, uncertain branch inheritance or unmappable multiple prompts. See tool instructions for missing dependencies.

## Cursor and Qoder
Automatic retrieval, manual input and in-host PDF output await real tests. For each host use the same synthetic questions to test previous by default, repeated prompts and explicit turns. Compare input bytes, rendered appearance and links and record all three separately. Without current-thread access use stdin and never rely on Codex logs.

## Consecutive exports and naming
By default walk back past consecutive pure download links or standalone Markdown, PDF and dual-format delivery receipts to the latest substantive answer. Never skip analysis mentioning PDF or containing a download link. Stop and clarify on truncation, failure or uncertain attribution including an ambiguous standalone link. Explicit --turn and --match address the unfiltered original sequence including receipts, starting at 1. Apply the same evidence threshold in both languages. Keep numbered filenames such as report (1).pdf intact. Treat a neutral link label after an export request as uncertain. A positive delivery notice may stand alone, precede or follow the link. Treat “View PDF” like “查看 PDF”. Stop on partial delivery or standalone failure notices with or without links. Retain substantive explanations of failures.

Prefer current-thread host messages for incomplete logs. Send completed originals oldest first as a UTF-8 JSON array on stdin to the same runner with --messages --title $topic. Each item contains prompt (user's words), text (original final reply) and truncated (truncation flag). Map host data directly without model transcription. Page back if only receipts are available. Fetch from the beginning for numbering. Never skip missing bodies. For one pasted original use plain stdin without --messages.

Preserve requested paths via --out. Supply only the filename topic via --title. The script sanitizes illegal characters and numbers collisions. Without a title it tries a unique opening H1 or short phrase from the body. Never automatically supply a generic filename.

## Mixing turns and documents

Process only requested current-thread answers. Read the complete source once and call select from answer-to-pdf/scripts/export.py for each choice separately. Record sources and original bodies in requested order. For logs first verify identity with codex_turns(log, id). Pass explicit one-based turn as a string. Check each prompt independently for duplicates with match. Identify the exact unavailable turn without substitution. Verify each file's version, encoding, relative image targets and authorization before placing it into sections per [collection instructions](collection.md).
