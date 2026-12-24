# A-07 typography and page layout audit

| Field | Value |
| --- | --- |
| Audit finding | A-07, typography and page layout of the compiled CIVITA documentation |
| Date | 2026-12-24 |
| Prepared for | CIVITA project leader |
| Classification | Level 1 audit (CIVITA Agent Development Policy v1.3, Section 5). Audit only. |
| Status | **Closed by project-leader approval on 2026-12-24. All approved corrective actions implemented and published (2026-12-24); submitted for independent review and project-leader closure. Not closed.** See the [implementation report](A-07_implementation_report.md). |
| Audited document | `main.pdf`, 164 pages, US letter |
| Source commit | [`592a549`](https://github.com/civita-network/civita-documentation/commit/592a549127749878f53cf740acd73c564f719a7b) (`docs: complete A-06 OT-A06-1 with the archived OpenAlex search record`) |
| PDF publication commit | [`10bdcda`](https://github.com/civita-network/civita-documentation/commit/10bdcda42d93c8e4ede93eb82f29756e7741fcac) (`docs: regenerate main.pdf [skip ci]`), first parent `592a549`, changes only `main.pdf` and `main.pdf.build.json` |
| Published PDF SHA-256 | `62f3a43458a1b61089721fd10f7f0b1e55c6ed52f2d83199462a3754334f10d1` (matches `main.pdf.build.json`) |
| Publication workflow run | [51562051785](https://github.com/civita-network/civita-documentation/actions/runs/51562051785), conclusion `success` |
| Scope exclusions | A-06 (not reopened). Inactive material after the first `\end{document}` of `main.tex` (A-10, not reviewed). |

## 1. Authoritative sources and governing decisions

Retrieved from GitHub `main` on 2026-12-24:

- `civita-network/civita-project-management` at `2eee6fa`: `AGENT_DEVELOPMENT_POLICY.md` (v1.3, CIVITA-ADR-0014), `workstreams/06-documentation.md`, and `status-reports/2026-12-24-01-documentation-a06-editorial-implementation.md`.
- `civita-network/civita-documentation` at `10bdcda`: `main.tex`, Parts I to III, Appendices A to C, `working_group.tex`, the generated inputs (`geometries/`, `vocabularies/`, `schemas/`, `provenance/scientific_provenance.tex`), their generators in `scripts/`, `documentation_provenance.json`, `main.pdf.build.json` and `.github/workflows/compile-documentation.yml`.

Decisions observed by this audit:

- CIVITA-ADR-0001 and CIVITA-ADR-0002 (architecture, Documentation workstream scope).
- CIVITA-ADR-0004: publication to `main` is not a formal release; no version is assigned here.
- CIVITA-ADR-0006 and the Experimental Database ADRs: terminology, identifiers, canonical terms and unit tokens reproduced in the generated appendices are scientific content and are out of scope for layout changes.
- A-06 decisions R-1 to R-13 and the superseding R-5 decision: Figure 1.1, its caption and the bibliography content are not reopened.
- Provenance pins (`documentation_provenance.json`): every recommendation below preserves the pinned sources and the byte-for-byte figure copies. Corrections to generated appendix content are directed to the generators, never to the generated `.tex` files.

## 2. Methodology

1. **Compilation.** A clean clone was checked out at `592a549` and compiled with the established procedure of `compile-documentation.yml`: `documentation_provenance.py check` (passed), `validate_bibliography.py` (passed), `documentation_provenance.py build-identity --source-commit 592a549...`, then `latexmk -pdf -file-line-error -halt-on-error -interaction=nonstopmode main.tex`. Result: exit status 0, 164 pages, no undefined references or citations, 1 overfull and 38 underfull box warnings. The local toolchain is TeX Live 2023 (Ubuntu 24.04, pdfTeX 1.40.25); CI uses TeX Live 2025.
2. **Equivalence with the published PDF.** The extracted text of the local build and of the published `main.pdf` was compared page by page after whitespace normalization: all 164 pages are identical, so the local build reproduces the published pagination. The CI log of run 51562051785 reports the same warnings (3 overfull and 114 underfull entries over the three `latexmk` passes, that is 1 and 38 per pass).
3. **Visual inspection.** Every page of the published PDF was rendered with Poppler (`pdftoppm`) and inspected as contact sheets at 40 dpi. Pages with suspected defects were re-rendered at 80, 150 or 300 dpi and inspected individually. Text geometry was checked with `pdftotext -layout` and `pdftotext -bbox`, fonts with `pdffonts`, images with `pdfimages`.
4. **Systematic scans** of the extracted text: near-empty pages, headings in the last lines of a page, table headers in the last lines of a page, running-head and page-number collisions, characters per line.
5. **Source review** of every explicit page break, vertical-space command, float specifier, font-size switch and preamble package in the active sources.
6. **Scratch experiments** (never committed) to establish the consequences of the main global options. See Section 6.

Every finding below was confirmed on the rendered pages. Page numbers are printed (and physical) PDF page numbers, which coincide in this document. Evidence images are in [`evidence/`](evidence/).

## 3. Overall assessment

The document compiles cleanly and its fonts are fully embedded. Body typography, the section hierarchy, mathematical notation, the bibliography and the continuation headers of long tables are generally sound. The significant problems are concentrated in five areas:

1. **Identifiers are not machine-readable in the PDF.** Every underscore in the many technical identifiers is drawn as a rule rather than set as a character, so searching for or copying `source_id` yields `source id` (A-07.01).
2. **Page furniture defects.** The running head collides with the page number on 25 pages (A-07.02). Eight blank pages carry running heads (A-07.03).
3. **Pagination defects.** These include a hyphenated word split across a page break, leaving a one-line page followed by a blank page (A-07.05), headings stranded at page feet (A-07.06), and long tables that start with one row at the foot of a page (A-07.07).
4. **Fragile local layout workarounds.** The Chapter 8 opening offsets no longer achieve their stated purpose (A-07.12). A forced page break follows Figures 6.1 to 6.4 (A-07.11). Typesetting penalties are applied to only one chapter (A-07.05).
5. **Global `\sloppy`.** It hides overflow by producing visibly loose lines. Removing it alone would expose 41 overfull lines of up to 137 pt (A-07.08).

Warnings in the log understate the defects. Only one of the 25 header collisions produces an overfull-box warning, and `\sloppy` suppresses most line-breaking diagnostics.

## 4. Prioritized summary of findings

Type: **D** = objectively identifiable defect; **F** = fragile implementation likely to fail as content evolves; **P** = subjective formatting preference or design decision.

| ID | Pages | Finding | Type | Correction scope | Changes pagination | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| A-07.01 | Throughout (e.g. 33, 66, 100, 128 to 162) | Underscores in identifiers rendered as rules (OT1 encoding); not searchable or copyable | D | Global (preamble) | Yes, line breaks on many pages; page count and chapter openings unchanged in test | High |
| A-07.02 | 58; even pages 80 to 126 | Running head collides with page number | D | Global (headers) plus short marks | No | High |
| A-07.05 | 28 to 30 | Word hyphenated across a page break; one-line page followed by blank page; widow/club control only in Chapter 8 | D, F | Global (penalties) | Yes, local; page count unchanged in test | High |
| A-07.03 | 20, 30, 38, 58, 60, 62, 64, 126 | Blank verso pages carry running heads and page numbers | D | Global | No | Medium |
| A-07.06 | 17, 102, 131 | Headings isolated at the foot of a page | D | Global macro plus generators | Yes, local | Medium |
| A-07.07 | 82, 91, 93, 118 | Long tables start with header and one or two rows at the foot of a page | D | Generators | Yes, local | Medium |
| A-07.08 | Throughout (e.g. 128) | Global `\sloppy` produces loose lines and masks overflow | D, F | Global, after local overflow fixes | Yes | Medium |
| A-07.11 | 33 to 38 | Figures 6.1 to 6.4 occupy three float pages with large empty areas; forced `\clearpage` | D, F | Local (Part II) | Yes, saves 1 to 2 pages | Medium |
| A-07.12 | 47, 48 | Chapter 8 opening shifted 48 pt by manual offsets that no longer keep Figure 8.1 on the opening page; chapter-local typesetting group | D, F | Local (Part III) | Yes, local | Medium |
| A-07.16 | Throughout | Default hyperlink frames (red, green, cyan boxes) clutter the TOC and text on screen; empty PDF metadata | P, D | Global (hyperref options) | No | Medium |
| A-07.09 | 97 to 106, 139, 146 | Long URLs broken at arbitrary characters without a break indication | D | Generator | Minor | Low |
| A-07.10 | 98 to 102 | Narrow Notes column produces very tall rows in bar-designation tables | D | Generator | Yes, local | Low |
| A-07.13 | 57 to 64; TOC p. 4 | Chapters 9 to 12 contain headings only; eight pages for headings | P | Deferred (content) | Yes | Low (deferred) |
| A-07.14 | 8 | Two lines of Scientific Provenance spill onto a page | P | None recommended | No page saved | Low |
| A-07.15 | All | Text block 6.5 in wide, about 90 to 95 characters per line; symmetric margins in a two-sided book | P | Global (geometry) | Yes, entire document | Low (decision) |
| A-07.17 | 8, 13, 14 | Running-head case inconsistent (Scientific Provenance, Working Group) | D | Generator and local | No | Low |
| A-07.18 | n/a | Preamble hygiene: duplicate or obsolete packages; leaked `\footnotesize`; hard-coded draft notices | F | Global | No (to verify) | Low |
| A-07.19 | 12, 16, 34 to 36, 65 to 78 | Figure widths inconsistent; small labels in Figure 2.1 and Appendix A figures | P | Local scaling only | Possibly | Low |
| A-07.20 | 1 to 8 | No front-matter numbering (`\frontmatter`/`\mainmatter`) | P | Global | Page numbers only | Low |
| A-07.04 | 12 blank pages | Right-hand opening policy produces 12 blank pages (7 % of the document) | P | Global (class option) | Yes, extensive | Decision |

## 5. Detailed findings

### A-07.01 Underscores in technical identifiers are drawn, not typeset

- **Pages.** Throughout; for example p. 33 (`longitudinal_bar_layer`, `start_x`), p. 66, p. 100 (`bs_4449_2005_a2_2009`), and Appendix C passim (`source_id`, `literature_sources`).
- **Source.** `main.tex` preamble (no `fontenc`); all identifiers written as `\texttt{..\_..}` in Parts II and III and in the generated appendices.
- **Observation.** The document uses the OT1 font encoding (`\OT1/cmr`, `\OT1/cmtt` in the log). In OT1, `\_` is constructed as a horizontal rule, not taken from the font as a glyph. The rendered underscore looks acceptable, but the PDF text layer contains a space. `pdftotext` returns "longitudinal bar layer", "start x", "source id", "bs 4449 2005 a2 2009". Searching the PDF for any identifier containing an underscore fails, and copying identifiers, schema paths or vocabulary file names produces wrong values.
- **Why it matters.** The appendices are a technical reference whose purpose is the exact reproduction of machine-readable identifiers. The defect undermines that purpose and also affects accessibility and indexing.
- **Recommended correction.** Add `\usepackage[T1]{fontenc}` and `\usepackage{lmodern}` (vector Latin Modern fonts with T1 coverage) to the preamble. In a scratch build, extraction then returns `longitudinal_bar_layer` and `start_x` correctly. T1 also improves hyphenation of words with accented characters (e.g. names in the Working Group table).
- **Pagination.** Changes line breaks (61 pages differ in extracted text). Page count (164) and every chapter, appendix and bibliography opening page were unchanged in the experiment.
- **Priority.** High. Objective defect.

### A-07.02 Running head collides with the page number

- **Pages.** p. 58 (Chapter 9) and every even page from 80 to 126 (Appendix B), 25 pages in all. See `evidence/E5_pp58_100_header_collision.png`.
- **Source.** Default `book` running heads, `\MakeUppercase` of the full chapter title. `Part-III.tex:1557` ("Experimental Data Representation and Scientific Standards") and `Appendix-B.tex:2` ("Experimental Database Controlled Vocabulary Catalog").
- **Observation.** On even pages the page number and the slanted uppercase chapter title are set with no visible separation ("58CHAPTER 9. ...", "100APPENDIX B. ..."). Only p. 58 produces a warning (`Overfull \hbox (7.98pt too wide) has occurred while \output is active`); on the Appendix B pages the title fits exactly, so no warning is logged.
- **Why it matters.** Visible defect on 15 % of pages; the page number is hard to read.
- **Recommended correction.** Global: give long chapters a short running head with `\chaptermark{...}` immediately after `\chapter` (the method already used in `Part-III.tex:15` and `Part-III.tex:431`), or use the optional argument of `\chapter` together with `\chaptermark` so that the table of contents keeps the full title. A more robust global alternative is a header definition (e.g. `fancyhdr`) that reserves a minimum gap and truncates or reduces the mark. Short titles such as "Experimental Data Representation" and "Controlled Vocabulary Catalog" are editorial wording and need project-leader approval.
- **Pagination.** None.
- **Priority.** High. Objective defect.

**Project-leader decision (2026-12-24): Option C approved.** Adopt minimal running headers: chapter number only (e.g. Chapter 1), appendix letter only (e.g. Appendix A), and concise identifying titles for unnumbered front matter and bibliography. Centralize the header definition, reserve separation from page numbers, and suppress running headers on chapter-opening and intentional blank pages. Preserve full titles in headings, table of contents and PDF bookmarks. Implementation pending consolidated A-07 corrections.

### A-07.03 Blank pages carry running heads and page numbers

- **Pages.** 20, 30, 38, 58, 60, 62, 64, 126. See `evidence/E1_pp28-30_widow_and_blank_verso.png`.
- **Source.** The `book` class `\cleardoublepage` before right-hand chapter openings keeps the current page style. One spacer (before Chapter 9) is suppressed by an ad hoc `\pagestyle{empty}` inside a group (`Part-III.tex:1549` to `1553`). Blank pages after part pages (10, 24, 40) and after the title (2) are correctly empty.
- **Why it matters.** A page that holds only a running head and page number looks like missing content. Standard book practice leaves intentional spacer pages empty.
- **Recommended correction.** Global: load the `emptypage` package (or redefine `\cleardoublepage` to issue `\thispagestyle{empty}` on the inserted page). Then remove the local workaround at `Part-III.tex:1549` to `1553`.
- **Pagination.** None.
- **Priority.** Medium.

### A-07.04 Right-hand chapter openings: 12 blank pages (decision)

- **Pages.** 2, 10, 20, 24, 30, 38, 40, 58, 60, 62, 64, 126 (12 of 164 pages).
- **Source.** `\documentclass[11pt]{book}` (implicit `twoside,openright`).
- **Observation.** The blank pages are intentional under the print convention, and the source deliberately preserves it ("Keep the book's right-hand chapter opening", `Part-III.tex:1550`). For a document read mainly on screen they are unnecessary.
- **Recommended correction.** Project-leader decision: keep `openright` (print-oriented; apply A-07.03) or adopt `openany` (screen-oriented; removes most spacer pages). The decision should be taken with A-07.15.
- **Pagination.** `openany` changes pagination throughout.
- **Priority.** Decision; subjective.

**Project-leader decision (2026-12-24): Option B approved.** Adopt `openany` while retaining the `book` class. Eliminate unnecessary right-hand chapter-opening spacer pages; any remaining intentional blank pages must have empty page style. Review explicit page breaks for consistency. Implementation pending consolidated A-07 corrections.

### A-07.05 Hyphenated page break and one-line page; widow and club control limited to Chapter 8

- **Pages.** pp. 28 to 30. The last line of p. 28 ends with "CIVITA infras-"; p. 29 holds the single line "tructure develops, while preserving ..." and p. 30 is blank. One hyphenated word therefore produces two pages. See `evidence/E1_pp28-30_widow_and_blank_verso.png`.
- **Source.** `Part-II.tex:93`. The preamble keeps the default `\widowpenalty` and `\clubpenalty` (150) and `\brokenpenalty` (100). Stronger settings (`\clubpenalties 3 10000 2500 0`, `\widowpenalties 3 10000 2500 0`) exist only inside the Chapter 8 group (`Part-III.tex:435` and `436`) and do not apply elsewhere.
- **Why it matters.** A word hyphenated across a page break and a one-line widow page are classic objective typesetting defects.
- **Recommended correction.** Global: set `\widowpenalty=10000`, `\clubpenalty=10000` and `\brokenpenalty=10000` (or the existing `\clubpenalties` and `\widowpenalties` values) once in the preamble, and remove the chapter-local copies. In a scratch build with these three settings, the whole final paragraph moved to p. 29 (four lines, no hyphenated page break) and the page count remained 164.
- **Pagination.** Yes, local.
- **Priority.** High.

### A-07.06 Headings isolated at the foot of a page

- **Pages and sources.**
  - p. 17: heading 2.5 "Parameter Identification" followed only by the red draft notice; the body starts on p. 18 (`Part-I.tex:108` to `111`). The draft notice is a separate paragraph, so a page break is allowed between it and the text.
  - p. 102: heading B.6.1 "Geometry Standards" followed by one line (generated `vocabularies/geometry_standards.tex:3`).
  - p. 131: heading C.4 "Keywords" followed by one line (generated `schemas/keywords.tex:5`).
  - Borderline: p. 32 (6.2.4, two lines), p. 143 (C.7.5), p. 157 (C.12.7), p. 159 (C.14.2), p. 160 (C.15.3), each with two lines.
- **Why it matters.** A heading separated from its content interrupts reading and is an objective layout defect.
- **Recommended correction.** Global: define one `\draftnotice{...}` macro that is set as part of the heading block (no break between heading, notice and first paragraph) and use it in the five places in `Part-I.tex` (lines 97, 111, 121, 131, 141). For generated sections, have the generators emit `\needspace{6\baselineskip}` (package `needspace`) before each `\section` and `\subsection`, or apply an equivalent global rule to sectioning commands in the preamble. Regenerate with `--check` afterwards.
- **Pagination.** Yes, local.
- **Priority.** Medium.

### A-07.07 Long tables starting at the foot of a page

- **Pages.** p. 82 (B.3.1 term table: header and one row, `book_chapter`, then "continued" on p. 83); pp. 91 and 93 (term tables, header and two rows); p. 118 (standard-parameter table, header and two rows). See `evidence/E8_pp82-83_longtable_start.png`.
- **Source.** Generated `vocabularies/*.tex` and the AASHTO entries of `vocabularies/geometry_standards.tex`, produced by `scripts/generate_vocabulary_catalog.py`.
- **Why it matters.** A table fragment of one or two rows separated from the rest of its table is hard to read and wastes the continuation header.
- **Recommended correction.** In the generator, emit `\needspace{5\baselineskip}` (or a comparable minimum) immediately before each `longtable`, or keep the first rows with the header through `\nopagebreak` after the first row. Do not edit the generated files.
- **Pagination.** Yes, local.
- **Priority.** Medium; the number of such tables grows with each vocabulary.

### A-07.08 Global `\sloppy`

- **Pages.** Throughout. A clear example is p. 128 (Appendix C.2, first paragraph), where the first line has very wide interword spaces around `database_hierarchy.json`. See `evidence/E6_p128_loose_spacing.png`.
- **Source.** `main.tex:20`.
- **Observation.** `\sloppy` lets TeX accept arbitrarily loose lines and suppresses most diagnostics for them. The scratch build without `\sloppy` produced 41 overfull lines (maximum 137 pt), almost all caused by long `\texttt` identifiers, URLs, schema identifiers and regular-expression patterns in the generated appendices. `\sloppy` currently hides these by stretching neighbouring lines.
- **Why it matters.** Loose lines degrade readability now. As identifiers and URLs are added, the problem grows silently because no warning is issued.
- **Recommended correction.** Replace global `\sloppy` with `\usepackage{microtype}` and a moderate `\emergencystretch` (about 1.5 to 3 em), together with A-07.01. In the scratch build with T1, Latin Modern, `microtype` and `\emergencystretch=1.5em` and without `\sloppy`, 13 overfull lines remained (maximum 73 pt), all in generated appendix material or the p. 58 header. Resolve them in the generators (break points in long URLs and schema identifiers, see A-07.09) before removing `\sloppy`. Where a local exception is still needed, scope `\sloppy` to the generated description lists, not to the whole document.
- **Pagination.** Yes, throughout.
- **Priority.** Medium. Fragile as content grows.

### A-07.09 Long URLs break at arbitrary characters

- **Pages.** pp. 97 to 106 (Appendix B, standard documents), p. 139, p. 146; for example p. 98, where `...Review-part-2.pdf#page=168` breaks as "page=16" / "8" and "Draft%20Struc" / "tural". See `evidence/E7_p98_url_breaks.png`.
- **Source.** `scripts/generate_vocabulary_catalog.py` and `scripts/generate_schema_reference.py` insert `\allowbreak{}` after every character of displayed URLs.
- **Why it matters.** A break between digits or inside a word gives no indication that the line was broken, so a URL read from paper can be transcribed incorrectly (e.g. `page=16`). The links remain clickable.
- **Recommended correction.** In the generators, allow breaks only after `/`, `.`, `-`, `_`, `?`, `#`, `=` and `&` (for example with `xurl` or `\url` and `\UrlBreaks`), and keep the URL text unchanged. Do not shorten or rewrite URLs, which are provenance content.
- **Pagination.** Minor.
- **Priority.** Low.

### A-07.10 Narrow Notes column in bar-designation tables

- **Pages.** pp. 98 to 102 (e.g. p. 100, `bs_4449_2005_a2_2009_7` and `_9`, where a repeated note fills 12 lines of a 2.2 cm column and leaves the other columns blank).
- **Source.** `vocabularies/bar_designations.tex:126` and following, generated with fixed widths (Entry key 4.4 cm; Notes about 2.2 cm).
- **Recommended correction.** In the generator, rebalance the column widths (the Entry key column is wider than its content) or present per-row notes that repeat verbatim as a numbered table note. The note text itself is unchanged.
- **Pagination.** Yes, local; Appendix B becomes shorter.
- **Priority.** Low.

### A-07.11 Figures 6.1 to 6.4 and the forced page break

- **Pages.** p. 33 (text; lower third empty), p. 34 (Figures 6.1 and 6.2), p. 35 (Figure 6.3 alone, about half of the page empty), p. 36 (Figure 6.4 alone, about half empty), p. 37 (Section 6.4, about one third of a page), p. 38 (blank). See `evidence/E3_pp33-38_figures_6-1_to_6-4.png`.
- **Source.** `Part-II.tex:182` to `208` (four `[htbp]` figures at `0.82\textwidth`) and `\clearpage` at `Part-II.tex:210`.
- **Why it matters.** Six pages hold four figures, about two and a half pages of text and one blank page. The `\clearpage` forces Section 6.4 onto a new page after the figures.
- **Recommended correction.** Local: scale the four figures so that two fit on each float page (Figures 6.1 and 6.2 already share p. 34; 6.3 and 6.4 need about 5 % less height), and replace the `\clearpage` with `\FloatBarrier` (package `placeins`), or remove it, so that Section 6.4 can follow its text. The figure files are unchanged, so provenance is unaffected.
- **Pagination.** Yes; expected saving of one or two pages, depending on A-07.04.
- **Priority.** Medium.

### A-07.12 Chapter 8 opening workaround

- **Pages.** p. 47 (chapter opening), p. 48 (Figure 8.1). See `evidence/E4_pp41_47_chapter_opening_offset.png`.
- **Source.** `Part-III.tex:425` to `438` and `1549` to `1553`: a group spanning the whole chapter. It contains `\AddToHookNext{cmd/@makechapterhead/before}{\vspace*{-48pt}}` and `...after}{\vspace{-20pt}}`, `\raggedbottom`, chapter-local club and widow penalties, and a local `\intextsep`, and it closes with `\pagestyle{empty}\cleardoublepage`.
- **Observation.** The stated aim, "Keep the hierarchy figure with its introduction on the opening page", is no longer met: Figure 8.1 is at the top of p. 48. The opening of Chapter 8 is nevertheless set 48 pt higher than every other chapter opening (compare pp. 41 and 47), and its first section heading 20 pt closer to the title.
- **Why it matters.** Inconsistent chapter openings are visible defects. The construction depends on the exact length of the introduction and the figure size, has already failed once, and changes `\raggedbottom` and float spacing for one chapter only.
- **Recommended correction.** Local: remove the two hooks and the chapter-local settings. Let Figure 8.1 float with `[tbp]` near its first reference, which is its present position in effect. Move the penalties to the preamble (A-07.05) and the blank-page style to the global solution (A-07.03).
- **Pagination.** Yes, local (Chapter 8).
- **Priority.** Medium.

### A-07.13 Placeholder Chapters 9 to 12 (deferred)

- **Pages.** pp. 57 to 64; table of contents p. 4. See `evidence/E2_pp57-64_placeholder_chapters.png`.
- **Source.** `Part-III.tex:1557` to `1651`.
- **Observation.** Each chapter consists only of `\section` (and in Chapter 9 `\subsection`) headings with no text. The four chapters occupy eight pages (four openings with stacked headings and four blank pages), and the table of contents lists 32 entries with identical page numbers.
- **Why it matters.** The layout correctly reflects the development status, but readers may take the stacked headings for a rendering failure.
- **Recommended correction.** Deferred: content depends on development of the Experimental Database submission, curation and search components. Interim options for project-leader decision: leave as is; add one sentence per chapter stating that the content is planned (editorial); or exclude the four chapters from the build until drafted. No layout change is recommended in isolation.
- **Pagination.** Depends on option.
- **Priority.** Low; deferred.

**Project-leader decision (2026-12-24): Option B approved.** Retain Chapters 9–12 with their titles, numbering, labels and cross-references. Include concise standardized development-status statements; preserve the detailed section and subsection outlines as LaTeX comments until the corresponding scientific content is developed. Exclude undeveloped section and subsection headings from the compiled PDF and table of contents. Implementation pending consolidated A-07 corrections.

### A-07.14 Scientific Provenance spills onto p. 8

- **Pages.** p. 8 holds the last two lines of the Scientific Provenance section.
- **Source.** Generated `provenance/scientific_provenance.tex` (`scripts/documentation_provenance.py`).
- **Observation.** If the section fitted on p. 7, p. 8 would be an empty spacer before Part I (p. 9) under `openright`, so no page would be saved. The section length also changes with every set of provenance pins.
- **Recommended correction.** None under `openright`. Revisit only if A-07.04 is decided in favour of `openany`.
- **Priority.** Low.

### A-07.15 Text block and line length (decision)

- **Pages.** All.
- **Source.** `\usepackage[margin=1in]{geometry}` (`main.tex:4`): text width 469.8 pt (6.5 in) with 11 pt Computer Modern.
- **Observation.** Body lines average about 90 to 95 characters (measured on pp. 25 and 26), above the range of about 65 to 80 characters usually recommended for continuous reading. Inner and outer margins are equal in a two-sided book. The wide measure benefits the appendix tables.
- **Recommended correction.** Project-leader decision, preferably together with A-07.04: either keep the present block, or adopt a slightly narrower text block for the narrative with unchanged table widths. This is a design change, not a defect.
- **Pagination.** Yes, entire document.
- **Priority.** Low; subjective.

**Project-leader decision (2026-12-24): Option A approved.** Retain US Letter paper, 11 pt body font, symmetric 1-inch margins and the existing 6.5-inch text width consistently across narrative chapters and technical appendices. Address line-breaking and table-readability issues without changing the document geometry. Implementation and verification pending the consolidated A-07 corrections.

### A-07.16 Hyperlink appearance and PDF metadata

- **Pages.** All; most visible in the table of contents (pp. 3 to 6), where every entry is framed in red, and in the appendices (cyan URL frames, green citation frames).
- **Source.** `\usepackage{hyperref}` without options (`main.tex:11`).
- **Observation.** Default link frames are drawn by most PDF viewers (not printed) and clutter the table of contents and text on screen. The PDF Title and Author metadata fields are empty.
- **Recommended correction.** Global: `\hypersetup{hidelinks}` or `colorlinks` with dark link colours, and `pdftitle` and `pdfauthor` matching the title page.
- **Pagination.** None.
- **Priority.** Medium (screen readability), partly subjective.

### A-07.17 Inconsistent running-head case

- **Pages.** p. 8 ("Scientific Provenance" in mixed case); pp. 13 and 14 ("1.4. WORKING GROUP", manual mark). Elsewhere the heads are uppercase.
- **Source.** `scripts/documentation_provenance.py:726` (writes `\markboth{Scientific Provenance}{...}`); `working_group.tex:2`.
- **Recommended correction.** Produce the provenance mark through the class mechanism (`\MakeUppercase`) in the generator, consistent with the other unnumbered chapters (Contents, Bibliography). Keep the Working Group mark consistent with the global header definition chosen under A-07.02.
- **Pagination.** None.
- **Priority.** Low.

### A-07.18 Preamble and source hygiene

- **Source and observations.**
  - `array` is loaded twice (`main.tex:7` and `19`).
  - `cmtt` (mdwtools, 1996) defines a separate `mTT` encoding; no use of its commands was found in the active sources. Remove it after confirming that the output is unchanged.
  - `sectsty` is used only for `\partfont` and triggers the warnings "Command \underline has changed". `authblk` is used for a single author without affiliations.
  - `working_group.tex:6` sets `\footnotesize` outside its group, which requires the compensating `\normalsize` at `Part-I.tex:48`.
  - The five red draft notices are hard-coded (`Part-I.tex:97`, `111`, `121`, `131`, `141`); red is also indistinguishable in greyscale print.
- **Recommended correction.** Global: remove duplicate and unused packages, scope the font-size change inside the Working Group group and remove the compensating command, and introduce the `\draftnotice` macro of A-07.06.
- **Pagination.** None expected; verify by page-by-page comparison.
- **Priority.** Low.

### A-07.19 Figure sizes and label legibility

- **Pages and sources.** Widths differ without a clear rule: Figure 1.1 `\linewidth` (p. 12), Figure 2.1 `0.9\linewidth` (p. 16), Figures 6.1 to 6.4 `0.82\textwidth`, Figure 8.1 `0.96\linewidth`, Appendix A figures `0.75\linewidth` with height at most `0.36\textheight` (generator).
- **Observation.** Effective label sizes at print scale: Part II reinforcement figures about 8 pt; Appendix A dimension labels about 6.5 to 7 pt (legible, near the lower limit); the descriptive text inside Figure 2.1 about 5 pt (raster at 248 ppi), marginal in print. Figure 1.1 repeats its caption as an embedded title; it is the archived, author-supplied figure included unchanged under the R-5 decision and is not reopened here.
- **Recommended correction.** Optional: set Figure 2.1 at `\linewidth`; adopt a documented width convention for manual figures. Do not alter figure files, which are pinned or archived; only scaling in the LaTeX source.
- **Pagination.** Possibly, local.
- **Priority.** Low; subjective. Appendix A figure scaling is deferred with the generator (Section 8).

### A-07.20 Front-matter page numbering

- **Pages.** 1 to 8.
- **Source.** `main.tex`: no `\frontmatter` or `\mainmatter`.
- **Observation.** Title, Contents and Scientific Provenance are numbered in arabic numerals continuous with the body. Book convention numbers front matter in roman numerals. Whether Scientific Provenance belongs to front matter is an editorial decision.
- **Recommended correction.** Optional: `\frontmatter` before `\maketitle` and `\mainmatter` before Part I.
- **Pagination.** Page breaks unchanged; all body page numbers decrease by 8.
- **Priority.** Low; subjective.

**Project-leader decision (2026-12-24): Option B approved.** Use lowercase Roman page numbering for front matter, including the table of contents and Scientific Provenance, and restart Arabic numbering at page 1 at Part I. Retain continuous Arabic numbering through the remaining parts, appendices and bibliography. Use `\frontmatter` and `\mainmatter` consistently with the approved `openany` convention. Implementation pending consolidated A-07 corrections.

## 6. LaTeX implementation review and experiments

### Layout mechanisms in the active sources

| Mechanism | Location | Assessment |
| --- | --- | --- |
| Global `\sloppy` | `main.tex:20` | Masks overflow; see A-07.08. |
| `\clearpage` after Figures 6.1 to 6.4 | `Part-II.tex:210` | Forces Section 6.4 to a new page; see A-07.11. |
| Negative chapter-head offsets (`-48pt`, `-20pt`) | `Part-III.tex:427`, `428` | No longer effective; inconsistent opening; see A-07.12. |
| Chapter-local `\raggedbottom`, penalties, `\intextsep` | `Part-III.tex:435` to `438` | Inconsistent with the rest of the document; see A-07.05 and A-07.12. |
| `\clearpage`, `\pagestyle{empty}`, `\cleardoublepage` | `Part-III.tex:1549` to `1553` | Ad hoc blank-page suppression for one chapter; see A-07.03. |
| `\cleardoublepage` before the bibliography | `main.tex:87` | Consistent with `openright`. Correct. |
| `\newpage` after the table of contents | `main.tex:57` | Redundant (the next unit is a chapter), harmless. |
| `\vspace{5mm}` | Inactive material after the first `\end{document}` only | Out of scope (A-10). |
| Float specifiers `[h!]` | `Part-I.tex:10`, `70` | LaTeX converts them to `[!ht]` with a warning; acceptable but misleading. Prefer `[tbp]` or `[!htbp]`. |
| Float specifiers `[!ht]` | `Part-III.tex:470`; generated provenance table | Acceptable. |
| Float specifiers `[htbp]` | `Part-II.tex`; generated Appendix A figures | Appropriate. |
| Font-size switches | `working_group.tex:6`, `Part-I.tex:48` | Leaked and compensated; see A-07.18. |
| `geometry`, `margin=1in` | `main.tex:4` | Wide measure; see A-07.15. |
| Book class, `openright` | `main.tex:2` | Twelve blank pages; see A-07.04. |

### Experiments (scratch builds only, never committed)

| Variant of the preamble | Pages | Overfull | Underfull | Notes |
| --- | --- | --- | --- | --- |
| As published | 164 | 1 (7.98 pt, p. 58 header) | 38 | Text identical to published PDF on all pages |
| Without `\sloppy` | 164 | 41 (max. 137.2 pt) | 7 | Overflow from long identifiers and URLs |
| T1 encoding and Latin Modern | 164 | 1 | 41 | Underscores extractable; chapter openings unchanged; 61 pages reflow |
| T1, Latin Modern, `microtype`, `\emergencystretch=1.5em`, no `\sloppy` | 164 | 13 (max. 73.5 pt) | 13 | Residual overflow in generated appendices and p. 58 header |
| Global `\widowpenalty`, `\clubpenalty`, `\brokenpenalty` = 10000 | 164 | 1 | 38 | Hyphenated page break at pp. 28 and 29 removed |

The experiments establish feasibility and pagination consequences only. They are not proposed implementations.

## 7. Suggested correction strategy

All corrections should wait for project-leader review and approval of these findings.

**Stage 1, global corrections without pagination change (low risk).** A-07.02 (short running heads and header definition), A-07.03 (empty spacer pages), A-07.16 (hyperlink options and metadata), A-07.17 (header case), A-07.18 (package hygiene). Verify by page-by-page text comparison that pagination is unchanged.

**Stage 2, global typesetting corrections that change line and page breaks.** A-07.01 (T1 and Latin Modern), A-07.05 (global penalties), then A-07.08 (`microtype` and `\emergencystretch`, removing `\sloppy` only after the generator fixes of Stage 3 eliminate the residual overflow). Introduce these together and inspect the full document once, rather than after each change.

**Stage 3, generator corrections (no direct edits of generated files).** A-07.06 (needspace before generated headings), A-07.07 (needspace before long tables), A-07.09 (URL break points), A-07.10 (column widths), and the provenance header of A-07.17. Each generator change must be followed by regeneration, `--check`, the documentation test suite and `documentation_provenance.py check`; source pins and figure checksums must remain unchanged.

**Stage 4, local adjustments, made last because they depend on the final global settings.** A-07.11 (Figures 6.1 to 6.4 and the `\clearpage`), A-07.12 (Chapter 8 opening), A-07.06 (draft-notice macro in Part I). Local fixes should not rely on exact page positions (no new `\vspace`, `\enlargethispage` or forced breaks tied to the current pagination).

**Decisions for the project leader.** A-07.04 (`openright` or `openany`), A-07.15 (text block), A-07.20 (front-matter numbering), the wording of short running heads (A-07.02), and the interim treatment of Chapters 9 to 12 (A-07.13).

## 8. Deferred items

| Item | Reason for deferral |
| --- | --- |
| A-07.13 Chapters 9 to 12 | Content depends on development of the Experimental Database submission, curation and search components. |
| A-07.14 Provenance page spill | Length changes with each provenance pin set; no page saved under `openright`. |
| A-07.19, Appendix A figure scaling and label sizes | Figures are generated and pinned in `civita-schema`; any change of label size belongs to the figure generator there and to its provenance. |
| Final pagination review (widows, table starts, float pages) | Should be repeated after the global changes of Stage 2 and whenever large generated sections are added (new entities, vocabularies or geometry types). |
| A-07.04, A-07.15 | Design decisions best taken before the first formal documentation release (CIVITA-ADR-0004). |

## 9. Items reviewed without a significant finding

- Fonts: all embedded Type 1 (Computer Modern in the text, Latin Modern Sans in figures); no bitmap fonts.
- Mathematics: displayed constraints and derived-parameter expressions in Appendix A are consistently formatted; inline math variables (`x`, `y`, `z`) are correctly italic.
- Units: unit tokens such as `mm2` and `in2` in Appendices B and C are canonical machine-readable values reproduced from the vocabularies and are correctly set as code. They are scientific content, not a typographic defect.
- Long tables: continuation headers and "continued" captions are present (Working Group, vocabulary inventory, term tables, schema field tables).
- Heading hierarchy and spacing: consistent across Parts I to III and the appendices, except the Chapter 8 opening (A-07.12).
- Table of contents: structure and depth are appropriate; readability on screen is affected only by the link frames (A-07.16) and the placeholder entries (A-07.13).
- Bibliography: consistent `unsrtnat` formatting with working DOI links; no defects attributable to layout. Content is governed by A-06 and was not reviewed.
- Raster resolution: Figure 1.1 at 462 ppi and Figure 2.1 at 248 ppi are adequate for print.

## 10. Observations outside the scope of A-07

- The repository tracks LaTeX by-products although `.gitignore` excludes them: `main.aux`, `main.out` and `main.toc` (empty), `main.synctex(busy)`, `main.synctex.gz`, and a `main.log` from a local MiKTeX build of 2026-11-11. They do not affect the CI build, but they can be mistaken for build records. Removal is a repository-maintenance decision.
- The Working Group table publishes personal e-mail addresses; this is a content and confidentiality matter, not a layout matter, and is noted only for completeness.

## 11. Confirmation

- **Source commit:** `592a549127749878f53cf740acd73c564f719a7b`.
- **PDF publication commit:** `10bdcda42d93c8e4ede93eb82f29756e7741fcac`; published `main.pdf` SHA-256 `62f3a434...4f10d1`, matching its build record.
- **Compilation:** established procedure (provenance check, bibliography validation, build identity, `latexmk -pdf -file-line-error -halt-on-error -interaction=nonstopmode`), exit status 0, 164 pages, no unresolved references or citations; 1 overfull and 38 underfull box warnings, matching the CI log of run 51562051785.
- **Inspection:** all 164 rendered pages inspected visually; suspect pages re-rendered at up to 300 dpi; findings confirmed on the rendered output and cross-checked with text-layer extraction and the source.
- **No modification** was made to the manuscript, preamble, generated appendices, figures, provenance records or publication workflows. The inactive material after the first `\end{document}` was not reviewed (A-10). A-06 was not reopened.

## 12. Consolidated project-leader approval (2026-12-24)

All five editorial decisions recorded above and the remaining dispositions and acceptance criteria are approved. Implementation is authorized under the current Agent Development Policy; closure remains subject to verification.

| Finding | Approved disposition |
| --- | --- |
| A-07.01 | T1 encoding and Latin Modern; regression-test exact PDF extraction of technical identifiers. |
| A-07.03 | Empty page style for any remaining intentional blank pages. |
| A-07.05 | Global widow, club and broken-word page-break controls. |
| A-07.06 | Prevent isolated headings; standardize draft notices. |
| A-07.07 | Prevent long-table openings with insufficient initial rows. |
| A-07.08 | Replace global sloppy setting with microtype and controlled line breaking after generator overflow fixes. |
| A-07.09 | Improve URL break points without altering URL text or targets. |
| A-07.10 | Rebalance bar-designation table columns without altering content. |
| A-07.11 | Improve reinforcement figure placement and remove unnecessary forced breaks. |
| A-07.12 | Remove fragile Chapter 8 layout overrides. |
| A-07.14 | Reassess provenance spill after global corrections; avoid page-specific hacks. |
| A-07.16 | Use hidelinks and accurate PDF metadata. |
| A-07.17 | Standardize headers consistently with approved minimal header design. |
| A-07.18 | Preamble and source hygiene. |
| A-07.19 | Optimize placement and scaling without compromising legibility; defer authoritative figure regeneration to respective library development. |

Implement in four stages: (1) approved global design and page styles; (2) typography and generator corrections; (3) local layout and source hygiene; (4) verification and publication. Change generated appendix output only through generators. Preserve scientific content, equations, references, terminology, data, authoritative source pins and figure bytes. Avoid pagination-dependent manual spacing and forced breaks. Do not reopen A-06 or modify A-10 inactive material.

Acceptance criteria: zero unresolved citations and cross-references; zero overfull boxes in final compilation; no header collisions, unnecessary blank pages, isolated headings or single-line widow pages; correct PDF extraction of technical identifiers; no degradation of figure/table readability; all applicable documentation, generator, bibliography and provenance tests pass; no unauthorized scientific changes or source-pin changes; complete visual inspection of the newly published PDF. Assess remaining underfull warnings individually. Reassess A-07.14 and document any deferred A-07.19 items explicitly. Report evidence and any unmet criteria before requesting closure.

## 13. Implementation status

All approved corrections were implemented on 2026-12-24. The finding-by-finding disposition, the verification evidence and the acceptance-criteria matrix are recorded in the [A-07 implementation report](A-07_implementation_report.md). Independent repository, source, build-record, and CI review completed; the project leader reviewed the published documentation and reinforcement catalog and approved closure on 2026-12-24. No remaining A-07 implementation is required. Deferred source-figure label improvements remain with the authoritative figure owners and are not represented as resolved.

## 14. Project-leader closure decision (2026-12-24)

**A-07 formally closed.** The project leader approved the completed A-07 typography and layout implementation and the subsequent editorial changes: the Scientific Provenance section is retained as a commented LaTeX input while provenance verification continues; Section 6.3 now introduces the reinforcement library and links to the separately published generated Reinforcement Library Catalog. Independent review verified the authoritative GitHub implementation, build records, successful CI workflows and preserved scientific source pins. Claude's reported visual inspection was considered along with the project leader's review of the published document. The remaining figure label-size improvements (A-07.19) are deferred to their authoritative figure owners; the former provenance pagination issue (A-07.14) no longer applies. This closure does not close A-06, A-09 or A-10, nor declare a formal documentation release.
