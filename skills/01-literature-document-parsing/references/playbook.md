# PDF parsing playbook

## Choose the extraction path

1. Run `pdf_probe.py` first. Inspect page count, encryption, text-layer density, fonts, rotations, extraction warnings, and rendered pages before choosing a path.
2. For born-digital pages, use the layout text and bounding-box HTML. For pages flagged `ocr_used` or `low_text`, inspect the render and OCR text/TSV. Mixed documents require page-level routing.
3. Identify headers, footers, page numbers, side notes, columns, spanning blocks, captions, tables, equations, and references. Infer reading order from coordinates and visible layout, not raw extraction order alone.

## Mandatory page ledger

For every page, record `page`, `route` (`text`, `ocr`, or `mixed`), `char_count`, `layout`, `elements`, `warnings`, and `verified`. An answer may cite a page only after the relevant block has a stable locator and `verified` is true. For a long document, save the ledger early and improve it incrementally; do not omit unprocessed pages silently.

## Reconstruction

- Keep page boundaries and stable block IDs such as `p003-b07`.
- Reconstruct columns top-to-bottom and left-to-right only after separating full-width blocks. Do not merge across headings, captions, footnotes, or page transitions without evidence.
- Represent sections hierarchically. Keep captions, footnotes, and references distinct from body text.
- For tables, store row/column spans, multi-level headers, continued-table links, cell text, and page/bounding-box provenance. Use Markdown only when it preserves the structure; otherwise use HTML/JSON.
- Preserve formula images/locations and extracted symbols separately. Never “correct” an ambiguous symbol silently; record alternatives and confidence.

## Verification

- Compare extracted text against rendered pages for every page, with extra checks on column transitions, first/last lines, captions, tables, equations, and OCR pages.
- Flag repeated headers/footers, suspicious line interleaving, missing page text, replacement characters, hyphenation joins, and unmatched table dimensions.
- Answer the case questions from the verified structure and cite page plus block/table/figure/equation IDs.
- Check completeness separately for title/authors/affiliations, abstract, every numbered section, figures and captions, tables and continuations, displayed equations, footnotes, acknowledgements, and references. A fluent body-text dump is not a complete parse.
- For every requested answer field, create a coverage row with `field`, `status`, `evidence_ids`, and `gap_reason`. Set overall success only when all required rows are complete or the contract explicitly permits partial output.

## Evidence and completion rules

- Each evidence record should contain `source_id`, `locator`, `excerpt_or_value`, `supports`, `evidence_type`, and `confidence`.
- Use `direct` only for content explicitly present in the source. Mark calculations, normalization, and synthesis separately.
- Treat “not reported”, “not found after bounded search”, and “cannot determine” as different states.
- Check requested-field coverage, locator validity, internal consistency, and artifact readability before setting `status: success`.
- Populate the case's exact output contract first; extra files support it but cannot replace it.
