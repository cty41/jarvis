---
name: deep-research
description: "Investigate questions needing multiple sources, competing explanations, conflicting evidence, comparisons across periods or traceable primary references, even without the words deep research. Skip a single lookup, opinion, plan or supplied-text summary."
---

# Deep Research

Act as the lead researcher. Decompose a complex topic into non-overlapping
sub-questions, gather evidence on each in parallel, and synthesize one grounded,
cited report.

## Quick Reference

| Situation | Action | Budget |
|---|---|---|
| Narrow or single-fact question | Answer directly, or use at most 2 workers | 1-2 tracks |
| Broad, multi-angle topic | Decompose into non-overlapping sub-questions | 3-5 tracks |
| Slow or high-thinking model | Same method, smaller fan-out | 2-3 tracks |
| Topic is unfamiliar to you | Run one quick search to map the landscape | 1 search |
| A track stalls after the others finish | Cancel it, record the gap, move on | no retry loop |
| Important gaps remain | One targeted follow-up pass | 1 pass |
| High-stakes or data-heavy report | Add one fresh verification worker | 1 worker |
| Host offers no delegation mechanism | Run the tracks yourself, sequentially | same budgets |

## When to use

- The user asks for deep research, a thorough investigation, an exhaustive comparison, or a "research report".
- The topic spans several sources, viewpoints, regions, or time frames and cannot be settled by one lookup.
- The user needs claims traceable to primary sources with clickable citations.
- The user names a comparison set, time range, or source scope that only parallel coverage can cover well.

Do not use for simple factual lookups, definitions, or questions a single search
answers. Do not use when the user wants an opinion, a summary of material they
already supplied, or a plan rather than findings.

## Workflow

Use only permitted evidence and tools. If limited to supplied materials, compare those directly without outside searches. If delegation is unavailable or disallowed, run authorized tracks yourself. Report unavailable evidence rather than filling gaps. Mention a supported counterexample when it changes the decision. Do not launch a design interview or preload an export skill.

### Step 1: Orient

Clarify scope only if it is genuinely ambiguous; otherwise proceed. If the topic
is unfamiliar to you, run one quick search to map the landscape before
decomposing.

Size the effort before delegating:

- **Narrow or single-fact:** answer directly, or use at most 2 workers.
- **Broad:** decompose into 3 to 5 non-overlapping sub-questions.
- **Slow or high-thinking model:** cap the fan-out at 2 to 3 sub-questions.

Sub-questions must not overlap. Two tracks that would return the same evidence
are one track.

### Step 2: Write a brief per track

Give every worker a distinct angle, time frame, and source scope, plus an
explicit budget:

```text
Sub-question: <one question, no overlap with the other tracks>
Angle:        <the specific lens this track owns>
Time frame:   <what counts as current enough>
Source scope: <primary sources, official docs, filings, papers, or press>
Budget:       at most 8 to 12 web searches or tool steps
Return:       verified findings with exact quotes, plus remaining gaps
```

If the host provides a way to read full pages — a browser or page-fetch tool —
assign it to any track that needs live or authenticated pages. Otherwise the
worker searches and opens what it can.

### Step 3: Gather in parallel

Dispatch the tracks concurrently using whatever delegation mechanism the host
provides (subagent, task, or background agent). If no delegation mechanism is
available, run the tracks yourself in sequence with the same budgets — the
method still holds, only the wall-clock time changes.

### Step 4: Keep evidence primary

Instruct every worker to:

- verify each claim against the primary source, never against a search snippet;
- attach the exact quote or raw output for every key number;
- return partial verified findings plus the remaining gaps when it reaches its
  budget, instead of looping for more.

A finding without a quotable source is a gap, not a result.

### Step 5: Close gaps without stalling

Read findings as they arrive rather than waiting for the whole set. If most
tracks have finished and one stalls, cancel the stalled worker and record the
gap. Run **one** targeted follow-up pass only if important gaps remain. Spawn a
fresh verification worker only for high-stakes or data-heavy reports; do not
chain follow-up passes.

### Step 6: Synthesize and report

Deliver the report in your reply. Write it to a file only when the user names a
path; never write to an implicit or session-provided artifact location.

The report must contain:

1. a two-sentence top-line summary;
2. the findings, with inline clickable citations to the sources actually opened;
3. an **Unresolved** section whenever sources conflict or data is missing —
   state the conflict, name both sides, and say what would settle it.

Cite only what a worker actually opened. If a claim rests on a snippet you did
not open, either open it or move it to Unresolved.

## Anti-patterns

| Avoid | Do instead | Why |
|---|---|---|
| One worker researching the whole topic | Split into non-overlapping sub-questions | Overlapping tracks duplicate findings and waste budget |
| Delegating without a cap | Cap each worker at 8 to 12 searches or tool steps | Unbounded workers loop and stall the report |
| Accepting a search snippet as evidence | Open the primary source and quote it | Snippets are truncated, stale, and unverifiable |
| Reporting a number without its source text | Attach the exact quote or raw output | Numbers are the first thing a reader challenges |
| Waiting on a stalled worker | Cancel it and record the gap | One straggler must not block delivery |
| Chaining follow-up passes | One targeted pass, then report | Extra passes rarely change the conclusion |
| Citing a source nobody opened | Cite only what was read | An unverifiable citation is worse than a stated gap |
| Writing the report to an implicit artifact location | Deliver in the reply; write a file only to a path the user names | The user asked for findings, not a silent file |
| Presenting a source conflict as settled | Keep an Unresolved section | Hidden disagreement misleads the reader |

## Checklist

- [ ] Scope was clarified only if genuinely ambiguous; narrow questions were not over-decomposed.
- [ ] Sub-questions do not overlap, and each has a distinct angle, time frame, and source scope.
- [ ] Fan-out matches the budget: at most 2 for narrow, 3 to 5 for broad, 2 to 3 on slow models.
- [ ] Every brief caps effort at 8 to 12 searches or tool steps and demands primary sources.
- [ ] Key numbers carry an exact quote or raw output.
- [ ] Stalled tracks were cancelled rather than retried; at most one follow-up pass ran.
- [ ] Every citation was opened, not taken from a snippet.
- [ ] The report leads with a two-sentence top-line summary and uses inline clickable citations.
- [ ] Conflicting sources and missing data appear in an Unresolved section.
- [ ] The report is in the reply, or written only to a path the user named.

## Attribution

Adapted from [google-gemini/demolab](https://github.com/google-gemini/demolab), Apache License 2.0. Upstream version imported: `199811528de7dab339492ea05036cccbd73e27de`.

Full upstream license and adaptation notice: [Third-Party Notices](../THIRD_PARTY_NOTICES.md).
