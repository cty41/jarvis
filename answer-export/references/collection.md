# Multiple sources and sharing editions

## Sources

Verify each complete message, UTF-8 Markdown or plain text per [host retrieval](hosts.md) and [editing boundaries](editorial.md). Decode UTF-8 strictly. Escape Markdown metacharacters literally in plain text first. Use long enough code fences as needed to preserve line breaks and spaces. The assistant constructs each section from verified originals and separates manuscript from layout copy. Users need not write JSON.

## Running

From the skill directory send UTF-8 JSON on stdin. Supply the user-specified or full-topic output path via --out (the sole positional argument in the legacy entry). Fictional sample with an external target follows.

```sh
pwsh -File ../scripts/run.ps1 pdf answer-to-pdf/scripts/export.py --edition --out "$HOME/河谷札记.pdf" <<'END'
{"mode":"light","layout":"booklet","title":"河谷札记","sections":[
  {"id":"a","title":"晨雾","body":"雾先散在桥头。","group":"day"},
  {"id":"b","title":"傍晚","body":"渡船已经靠岸。","group":"day"}
]}
END
```

Avoid long commands and shell history for private drafts. Trusted local programs may also import the retained answer-to-pdf/scripts/edition.mjs edition(input, target) with an object and file path. Successful commands return JSON with actual file, sections count and warnings. Deliver the returned path. Collisions are numbered automatically. On failure inspect section number, input format and [shared environment](../../tools/pdf-render/README.md). Never auto-install dependencies.

- Pair verbatim only with original. Each section corresponds to one original. Keep body headings and page breaks between sections. Pair light or deep with report or booklet. The assistant edits before submission. Mode constrains structure without automatic rewriting or proof of fidelity.
- report flows continuously on A4 with optional overall and section titles. booklet uses single-column A5 and requires both overall and every section title. It generates cover, contents and page numbers. Contents numbers denote chapters. Ungrouped sections start fresh pages. Consecutive short pieces with the same group flow together. Long pieces can continue across pages.
- Order sections with unique id and nonempty Markdown body. Omit chapter titles and group in original mode. Per-section assets map body image keys to authorized local absolute PNG, JPEG or WebP paths. Keys can recur across sections. Never infer file access from materials. Apply shared offline Mermaid rules.
- Resolve missing body images before retrying. Unspecified optional illustrations may be omitted with disclosure. Split overly wide charts or switch to report to avoid unreadable compression. Inspect very long articles, cross-page tables and extreme titles separately.

## Delivery checks

Compare count, titles, bodies and order to the source list. Inspect cover, contents, continuations, diagrams, footnotes and page numbers page by page. Check missing glyphs, clipping, private data, links and metadata. Also preview booklets at about 390 pixels wide. For introduction-only edits compare the rest of both bodies. Deliver the actual PDF link. Explain selection, deletions, changes and unverified items when needed. Run the retained regression from repository root with `node --test answer-to-pdf/tests/edition.test.mjs`.
