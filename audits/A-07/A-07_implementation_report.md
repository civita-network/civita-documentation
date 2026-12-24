# A-07 typography and page layout: implementation report

| Field | Value |
| --- | --- |
| Audit | [A-07 typography and page layout audit](A-07_typography_and_page_layout_audit.md), findings A-07.01 to A-07.20 |
| Approval | Consolidated project-leader approval of 2026-12-24 (audit Section 12), recorded in commit [`e2bcdf8`](https://github.com/civita-network/civita-documentation/commit/e2bcdf82a37f7445f2db853ffb3e911333915a4a) |
| Date | 2026-12-24 |
| Status | **Implementation complete and published. Submitted for independent review and project-leader closure. A-07 is not closed.** |
| Implementation commit | [`be2dd54`](https://github.com/civita-network/civita-documentation/commit/be2dd546a38ebff7d78bcfd38047e89c64d868c8); PDF publication commit [`f9d79fb`](https://github.com/civita-network/civita-documentation/commit/f9d79fb2d0d9c289f31992314695937f7f9c9165) (Section 13) |
| Governing policy | CIVITA Agent Development Policy (CIVITA-ADR-0009); pre-release versioning (CIVITA-ADR-0004): no version numbers were changed |
| Scope exclusions | A-06 not reopened (Figure 1.1, its caption and the bibliography content are unchanged). The inactive material after the first `\end{document}` of `main.tex` (A-10) is byte-identical to the baseline. |

## 1. Original audit baseline

| Item | Value |
| --- | --- |
| Audited source commit | [`592a549`](https://github.com/civita-network/civita-documentation/commit/592a549127749878f53cf740acd73c564f719a7b) |
| Audited PDF publication commit | [`10bdcda`](https://github.com/civita-network/civita-documentation/commit/10bdcda42d93c8e4ede93eb82f29756e7741fcac), SHA-256 `62f3a434...4f10d1` |
| Implementation baseline | `main` at `e2bcdf8` (audit report and approval only; sources identical to `592a549`) |
| Pages | 164, US Letter, of which 3 blank and 12 spacer pages created by `openright` |
| Warnings | 1 overfull box, 38 underfull boxes, 2 float-specifier warnings, 2 sectsty warnings (`\underline`, `\underbar` changed); no unresolved citations or references |

The baseline statistics were reproduced by compiling `e2bcdf8` with the established procedure (Section 6).

## 2. Approved project-leader decisions

| Decision | Approved option |
| --- | --- |
| A-07.02, A-07.17 | Option C: minimal running headers, "Chapter N", "Appendix X", concise titles for unnumbered front matter and the bibliography; centralized definition; no headers on chapter-opening and blank pages. |
| A-07.04 | Option B: `openany`, `book` class retained; any remaining intentional blank page has the empty page style. |
| A-07.13 | Option B: Chapters 9 to 12 keep titles, numbers and labels, carry a standardized development-status statement; the outlines are kept as LaTeX comments and are absent from the PDF and the table of contents. |
| A-07.15 | Option A: US Letter, 11 pt, symmetric 1 in margins, 6.5 in text width, unchanged. |
| A-07.20 | Option B: lowercase roman front matter (title, contents, Scientific Provenance); Arabic page 1 at Part I. |
| Others | Dispositions of Section 12 of the audit, implemented in the four approved stages. |

## 3. Implementation summary

- **Stage 1, global design and page styles.** `openany`; `\frontmatter` and `\mainmatter`; one central `fancyhdr` definition of the running header (page number at the outer edge, designation at the inner edge, no rule, no upper-casing); chapter-opening pages use the plain style (centred page number in the footer); `emptypage` for any intentional blank page; the obsolete local `\chaptermark` and `\markboth` overrides were removed; Chapters 9 to 12 carry `\chapterinpreparation`, their outlines are commented out.
- **Stage 2, typography and generators.** T1 encoding, Latin Modern and `microtype`; global `\sloppy` replaced by `\emergencystretch=1.5em`; global widow, club and broken-word penalties of 10000; heading protection by a measuring `\civitaneedspace` macro attached to `\section`, `\subsection` and `\subsubsection`; `\draftnotice` macro. In both appendix generators: break points in typewriter identifiers, URLs and regular-expression patterns (zero-width, no characters added); minimum-space requests before long tables; ragged-right description lists; rebalanced bar-designation columns.
- **Stage 3, local layout and hygiene.** Figures 6.1 to 6.4 at their native size, two per float page, forced `\clearpage` removed; the Chapter 8 opening offsets and chapter-local settings removed; `hidelinks` and PDF metadata; duplicate and unused packages removed; Working Group font size scoped; Figure 2.1 at `\linewidth`.
- **Stage 4, verification.** Compilation statistics, page-by-page visual inspection, PDF text extraction, structured source comparison, generator and provenance checks, unit tests; then publication through the CI workflow.

One defect found during implementation is worth recording. The `needspace` package leaves a permanent break penalty of -100 before the protected material. When the following long table later overflowed the page, TeX selected that earlier break while `longtable`'s output routine was active, which printed an empty "continued" header of the next table above the heading (observed above Section C.6.2). `\civitaneedspace` therefore measures the remaining page space itself and breaks only when the requested space is not available; it adds no penalty otherwise, and does nothing when the page is already full (a forced break there produced short underfull pages). The package `needspace` is not loaded.

## 4. Finding-by-finding disposition

| Finding | Disposition | Implementation and verification |
| --- | --- | --- |
| A-07.01 Underscores drawn, not typeset | **Implemented** | `\usepackage[T1]{fontenc}`, `lmodern`. No CMTT font is embedded. New permanent check `scripts/check_pdf_text.py` (14 identifiers extract intact, no broken forms, no OT1 typewriter fonts), run by the compile workflow on every compiled PDF before publication, with unit tests `tests/test_pdf_text.py`. Baseline extraction: `source_id` 4 occurrences ("source id" 55), `literature_sources` 0, `many_to_one` 0 ("many to one" 44); final: 58, 46 and 44 respectively. |
| A-07.02 Running head collides with page number | **Implemented** (Option C) | Central `fancyhdr` header, `\chaptermark` gives "Chapter N" or "Appendix X". Geometric check of every header line: 25 colliding pages in the baseline (p. 58 and even pages 80 to 126, as in the audit), 0 in the final PDF. The baseline overfull box (p. 58 header) is gone. |
| A-07.03 Blank pages carry heads and numbers | **Implemented** | `emptypage` loaded. With `openany` no blank page remains (0 pages without content; baseline 3 blank plus spacer pages). |
| A-07.04 Right-hand openings, 12 blank pages | **Implemented** (Option B) | `\documentclass[11pt,openany]{book}`; `\cleardoublepage` before the bibliography became `\clearpage`; the `\newpage` after `\tableofcontents` was redundant and removed. |
| A-07.05 Hyphenated page break, one-line page | **Implemented** | `\widowpenalty`, `\clubpenalty`, `\@clubpenalty` (restored by LaTeX after headings) and `\brokenpenalty` set to 10000 globally; the Chapter 8 local penalties were removed. No page carries a single line; the shortest pages are p. vi and p. 18 with two lines each (Section 10). |
| A-07.06 Isolated headings | **Implemented** | `\civitaneedspace{5\baselineskip}` before every sectioning command, skipped directly after another heading; `\draftnotice` keeps the notice with its heading and the first lines. Scripted scan: no numbered heading is the last line of a page; visual inspection confirmed every heading is followed by at least two lines. |
| A-07.07 Long tables starting at page foot | **Implemented** | Generators emit `\civitaneedspace{8\baselineskip}` before each long table, or `12\baselineskip` before a heading that precedes a table, placed before the outermost heading, a short `\noindent` label or a one-paragraph introduction directly preceding the table. Every "continued" header in the final PDF is followed by data rows (scripted check of all continuation pages). The B.3.1 table of the audit (header and one row) now starts with its introduction on a new page. |
| A-07.08 Global `\sloppy` | **Implemented** | `\sloppy` removed; `microtype` and `\emergencystretch=1.5em`. Overfull boxes: 0. Underfull boxes: 38 to 5, assessed in Section 10. The loose C.2 paragraph of the audit (evidence E6) is now set with normal spacing (F6). |
| A-07.09 URL breaks at arbitrary characters | **Implemented** | `escape_url_tt` and `url_tt` break only after `/ . - _ ? # = &` and after percent-encoded octets, never inside `//`; link targets are unchanged (60 distinct URI targets before and after). |
| A-07.10 Narrow Notes column | **Implemented** | Bar-designation columns 4.3, 1.9, 1.9, 1.5, 1.5 cm and the remainder for Notes, `\tabcolsep` 4 pt; content unchanged. The tallest note fell from about 12 lines to about 7. |
| A-07.11 Figures 6.1 to 6.4 | **Implemented** | Width `0.79\textwidth`, which is the native size of the four PDFs (372.6 by 282.9 pt), so labels keep their design size of about 8 pt; forced `\clearpage` removed. Two float pages (pp. 22 and 23) instead of three. Figure files, captions, labels and references unchanged. |
| A-07.12 Chapter 8 opening workaround | **Implemented** | Removed the two `\AddToHookNext` offsets, `\chaptermark`, local penalties, `\raggedbottom`, the `\intextsep` change and the closing page-style group. Figure 8.1 uses `[tb]` and appears at the top of p. 32, the page after its first reference; with `[tbp]` it went to a float page of its own. The opening of Chapter 8 now matches the other chapters (F4). |
| A-07.13 Placeholder Chapters 9 to 12 | **Implemented** (Option B) | `\chapterinpreparation` after each chapter label; 37 outline headings kept as comments (32 sections, 5 subsections). Bookmarks fall from 217 to 180 and table-of-contents entries from 361 to 324, exactly the 37 outline headings. |
| A-07.14 Provenance spill | **Reassessed; no correction** | Under `openany` the Scientific Provenance section occupies p. v and two lines of p. vi. No robust correction exists that does not depend on the current provenance length, so none was made. No page is wasted, the spill follows a complete paragraph break, and its length will change with each provenance pin set. |
| A-07.15 Text block | **Retained** (Option A) | `geometry` keeps letterpaper, 1 in margins and the 6.5 in text width; `headheight=14pt` only reserves room for the header inside the top margin. Line-length and table issues were addressed by A-07.08 to A-07.10. |
| A-07.16 Link frames, PDF metadata | **Implemented** | `hidelinks` (all link borders `[0 0 0]`); title, author and subject set and confirmed with `pdfinfo`. Internal links fell from 350 to 313 (the 37 removed outline entries); 94 URI annotations instead of 96 because two URLs no longer split across a page break. |
| A-07.17 Inconsistent running-head case | **Implemented** | All headers come from the central definition with `\nouppercase`: "Contents", "Scientific Provenance", "Chapter N", "Appendix X", "Bibliography". The upper-case Working Group mark in `working_group.tex` was removed. |
| A-07.18 Preamble and source hygiene | **Implemented** | Removed the duplicate `array`, unused `cmtt`, `sectsty` (Part fonts now set by an `etoolbox` patch with identical appearance, confirmed visually), `\sloppy`, the unused `\fieldtableheader` and `\fieldtablefooter`; `authblk` kept (used by `\author[]`); `\footnotesize` scoped inside the Working Group group and the compensating `\normalsize` removed; five hard-coded draft notices replaced by `\draftnotice`. Side effect: the Working Group contact sentence after the table is now set in the body size instead of footnote size, as intended by the scoping. |
| A-07.19 Figure sizes and legibility | **Implemented in part; rest deferred** | Figure 2.1 at `\linewidth` (label text about 5.6 pt instead of 5 pt); Figures 6.1 to 6.4 at native size; Figure 8.1 unchanged at `0.96\linewidth`; Appendix A figures unchanged (generator rule `0.75\linewidth`, height at most `0.36\textheight`). Figure 1.1 and its caption unchanged (A-06, R-5); its placement specifier `[h!]`, which LaTeX was already converting to `[!ht]` with a warning, is now written as `[!ht]`. Deferred items in Section 11. |
| A-07.20 Front-matter numbering | **Implemented** (Option B) | Page labels i to vi for title, contents and Scientific Provenance; Arabic 1 at Part I, continuous to 143 on the last bibliography page. |

## 5. Modified files and generators

| Category | Files |
| --- | --- |
| Approved formatting changes, hand-authored | `main.tex` (preamble and front-matter commands only), `Part-I.tex`, `Part-II.tex`, `Part-III.tex` (Chapters 7 and 8), `working_group.tex`, `Appendix-B.tex` (break points in one file path) |
| Approved placeholder-chapter changes | `Part-III.tex` (Chapters 9 to 12) |
| Generator formatting changes | `scripts/generate_vocabulary_catalog.py`, `scripts/generate_schema_reference.py`; regenerated `vocabularies/*.tex`, `schemas/*.tex` |
| Derived manifest and build-record changes | `vocabularies/catalog_manifest.json`, `schemas/catalog_manifest.json` (output checksums only), `documentation_provenance.json` (two manifest checksums only); `main.pdf` and `main.pdf.build.json` written by CI |
| Tests and workflow | `scripts/check_pdf_text.py` (new), `tests/test_pdf_text.py` (new), `tests/test_schema_reference.py` and `tests/test_vocabulary_catalog.py` (two expected strings for the new break points), `.github/workflows/compile-documentation.yml` (PDF text check step and trigger path) |
| Documentation | this report, the audit report status, `audits/A-07/evidence/F1` to `F8` |

Not modified: the geometry catalog generator and `geometries/`, the provenance generator, `provenance/`, all figure files, `references.bib`, the bibliography content, the source pins, generator version constants, and the tracked LaTeX by-products (`main.aux`, `main.log`, `main.out`, `main.toc`, SyncTeX files), whose removal remains a separate repository-maintenance decision (audit Section 10).

## 6. Baseline and final compilation statistics

Procedure: `documentation_provenance.py check`, `validate_bibliography.py`, `build-identity`, `latexmk -pdf -file-line-error -halt-on-error -interaction=nonstopmode main.tex`, `validate_bibliography.py --log --blg --bbl`. Local builds use TeX Live 2023, the toolchain of the audit; the CI build uses TeX Live 2025 (Section 13).

Values are those of the final pdflatex pass; earlier latexmk passes report references as undefined until the auxiliary files exist, as in every build.

| Measure | Baseline (`e2bcdf8`) | Final, local | Final, published (CI) |
| --- | --- | --- | --- |
| Pages | 164 | 149 (vi + 143) | 149 (vi + 143) |
| Blank or spacer pages | 15 (3 blank, 12 spacer) | 0 | 0 |
| Overfull boxes | 1 | 0 | 0 |
| Underfull boxes | 38 | 5 | 5 (the same five) |
| Unresolved citations | 0 | 0 | 0 |
| Unresolved references | 0 | 0 | 0 |
| Other LaTeX and package warnings | 4 | 0 | 0 |
| Running-header collisions | 25 pages | 0 | 0 |

## 7. Test results

| Test | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` with both source checkouts | 190 tests, OK (184 existing, 6 new; the compiled-PDF test ran against the final build) |
| `generate_vocabulary_catalog.py --check` | up to date: 17 vocabularies (2 empty, 255 terms) |
| `generate_schema_reference.py --check` | up to date: 14 entities (10 with schemas) at `ba9d3f7` |
| `generate_geometry_catalog.py --check` (unchanged generator) | up to date: 8 geometries at `92e94f0` |
| Deterministic regeneration | both generators run twice; second run produced no difference |
| `documentation_provenance.py check` | consistent |
| `documentation_provenance.py verify --run-component-checks` | consistent; all three component checks pass at their pins |
| `validate_bibliography.py` and `--log --blg --bbl` | 11 entries, all cited, 11 keys resolve |
| `check_pdf_text.py` | final PDF passes; baseline PDF fails (6 identifiers missing, 44 broken forms), as intended |

## 8. Scientific-content preservation

- **Generated appendices.** After normalizing layout tokens (`\allowbreak{}`, `\civitaneedspace`, `\tabcolsep`, column widths, `before=\raggedright`), 34 of the 35 changed generated files are identical to the baseline. The remaining difference is `x-civita-field-groups` written as `x-{}civita-{}field-{}groups`, the escape already used for every other typewriter hyphen; the rendered text is identical.
- **Hand-authored sources.** The differences are limited to the preamble, placement specifiers, two figure widths, the draft-notice macro, the removed layout overrides, the commented outlines and the placeholder statement. No sentence, equation, citation, label or cross-reference was changed.
- **Unchanged items.** Canonical identifiers, vocabulary entries, schema definitions, equations, bibliography entries (`references.bib` untouched), Figure 1.1 and its caption, and the bytes of all figure files (no file under `figs/` or `bibliometrics/` changed). Manifest diffs touch `sha256` values only.
- **Links.** The 60 distinct external link targets (DOIs and URLs) are identical before and after.

## 9. Provenance verification

The authoritative source pins are unchanged: `civita-schema@92e94f07db16` (Appendix A, Appendix B, Figures 6.1 to 6.4), `civita-experimental-database-schema@ba9d3f7ba34d` (Appendices B and C) and `@4be59a0d7f2a` (Figure 8.1). The regenerated `documentation_provenance.json` differs only in the two manifest checksums that follow from the regenerated appendix sources. `verify --run-component-checks` passes at the pinned revisions.

## 10. Remaining warnings and their assessment

| Page | Warning | Assessment |
| --- | --- | --- |
| 25 | Underfull `\vbox`, badness 1325 | Chapter 7 opening page; slightly larger paragraph spacing from flush-bottom stretch. Not visible as a defect at print size. |
| 53 | Underfull `\vbox`, badness 1776 | Page before A.2.6 `ell_shape`: the unbreakable vertex table moves to the next page and the page is stretched. Acceptable; forcing the table to split would harm it. |
| 59 | Underfull `\hbox`, badness 1515 | Appendix B introduction, line beginning "Authoritative vocabularies"; spacing slightly wide, readable. |
| 64 | Underfull `\vbox`, badness 1122 | Cement-types term table page; mild vertical stretch. |
| 123 | Underfull `\hbox`, badness 1152 | C.7 validation note with the long identifier `reinforcement_material_type`; spacing slightly wide, readable. |

All five pages were inspected at 150 dpi; none shows a visible formatting defect that requires correction. No warning was suppressed (`\hbadness` and `\vbadness` are unchanged). Short pages: p. vi (two lines of Scientific Provenance, A-07.14) and p. 18 (last two lines of Chapter 5, followed by the Chapter 6 opening); both carry two lines, not one.

TeX Live 2025 only: the final CI pass also reports 21 diagnostics "ignored error: Infinite glue shrinkage found in box being split", emitted by `longtable` at page breaks inside long tables (Working Group table and Appendix B term tables). They are not new: the baseline CI build of `592a549` reports 33 of them, and TeX Live 2023 reports none. They do not affect the output; every page break of these tables was inspected. They are recorded here for transparency and are not suppressed; following them up belongs to the TeX Live toolchain, not to A-07.

## 11. Deferred items

| Item | Reason |
| --- | --- |
| A-07.19, Figure 2.1 label size (about 5.6 pt at `\linewidth`, raster) | Improving it needs a new figure source, a content decision for the figure owner; not done under A-07. |
| A-07.19, Appendix A dimension labels (about 6.5 to 7 pt) | Figures are generated and pinned in `civita-schema`; any change belongs to the Geometry Library figure generator. |
| A-07.14, provenance spill onto p. vi | No robust correction; reassess whenever the provenance content changes. |
| Tracked LaTeX by-products | Repository-maintenance decision outside A-07 (audit Section 10). |

No new scientific or editorial decision arose during implementation.

## 12. Representative visual evidence

Baseline evidence (E1 to E8) is in `evidence/`; the corresponding final evidence is:

| Final evidence | Shows | Baseline |
| --- | --- | --- |
| `evidence/F1_pp18-20_chapter_end_without_blank_verso.png` | Chapter 5 ends, Chapter 6 opens on the next page, no blank page | E1 |
| `evidence/F2_pp41-44_placeholder_chapters.png` | Chapters 9 to 12 with the development-status statement | E2 |
| `evidence/F3_pp21-23_figures_6-1_to_6-4.png` | Figures 6.1 to 6.4 on two float pages | E3 |
| `evidence/F4_pp25_31_chapter_openings.png` | Chapters 7 and 8 open at the same height | E4 |
| `evidence/F5_pp64_100_running_headers.png` | Minimal headers, no collision | E5 |
| `evidence/F6_p108_C2_spacing.png` | Section C.2 paragraph without loose lines, real underscores | E6 |
| `evidence/F7_p84_url_breaks.png` | URL breaks after `/`, `_` and `%20` | E7 |
| `evidence/F8_pp62-63_longtable_start.png` | B.3.1 term table starts with its introduction | E8 |

All 149 pages of the final build were rendered and inspected, with suspect pages at 150 dpi. The checks covered front-matter numbering, chapter openings, running headers, the table of contents, placeholder chapters, figure placement, table continuations, identifiers, appendix formatting, the bibliography and link appearance. Every page-specific issue of the audit was revisited at its new page.

## 13. Implementation and PDF publication commits

| Item | Value |
| --- | --- |
| Implementation (source) commit | [`be2dd54`](https://github.com/civita-network/civita-documentation/commit/be2dd546a38ebff7d78bcfd38047e89c64d868c8), pushed to `main` on top of `e2bcdf8` (no concurrent changes, no force push) |
| PDF publication commit | [`f9d79fb`](https://github.com/civita-network/civita-documentation/commit/f9d79fb2d0d9c289f31992314695937f7f9c9165) (`docs: regenerate main.pdf [skip ci]`), first parent `be2dd54`, changes only `main.pdf` and `main.pdf.build.json` |
| Publication workflow run | [51572935233](https://github.com/civita-network/civita-documentation/actions/runs/51572935233), TeX Live 2025, conclusion `success`; the new PDF text check passed in the run |
| Other workflows on `be2dd54` | Documentation provenance, Schema reference, Vocabulary catalog, Geometry catalog, Bibliography: all `success` |
| Published PDF SHA-256 | `cdcc6ea074a8a6a33a3d49c597d8cf518a8fcecf8ef4bdf8a1c7024397af8c25`, equal to the value in `main.pdf.build.json`; the build record names source commit `be2dd54`, `worktree_clean: true` |
| Published PDF | 149 pages, US Letter; page labels i to vi and 1 to 143; title, author and subject metadata set; all link borders `[0 0 0]` |
| Post-publication checks | `check_pdf_text.py main.pdf` passes; `documentation_provenance.py verify` passes without the earlier "predates the current scientific baseline" warning; header-collision, blank-page, isolated-heading and empty-continuation scans of the published PDF find nothing |
| Visual inspection of the published PDF | All 149 pages rendered and inspected; a per-page pixel comparison with the local TeX Live 2023 build shows only rasterization differences and the build identity on p. v; pagination is identical |

## 14. Acceptance-criteria compliance matrix

| # | Criterion | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Zero unresolved citations | Met | `main.log`, `validate_bibliography.py --log` |
| 2 | Zero unresolved cross-references | Met | `main.log` |
| 3 | Zero overfull boxes | Met | `main.log` |
| 4 | No header collisions | Met | geometric header check, F5 |
| 5 | No unnecessary blank pages | Met | 0 pages without content |
| 6 | No isolated headings | Met | scripted scan and visual inspection |
| 7 | No single-line widow pages | Met | shortest pages carry two lines (Section 10) |
| 8 | Correct PDF extraction of technical identifiers | Met | `check_pdf_text.py`, Section 4 (A-07.01) |
| 9 | No degradation of figure or table readability | Met | Sections 4 (A-07.10, A-07.11, A-07.19) and 12 |
| 10 | All applicable tests pass | Met | Section 7; all six workflows of `be2dd54` succeeded |
| 11 | No unauthorized scientific or source-pin changes | Met | Sections 8 and 9 |
| 12 | Complete visual inspection of the newly published PDF | Met | Section 13 |
