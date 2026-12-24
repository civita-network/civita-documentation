# Archived inactive legacy material from `main.tex` (A-10)

> **Obsolete, inactive historical source. Not authoritative.**
> This material is not part of the CIVITA documentation. It was never
> typeset in the published manual, it defines no CIVITA scientific
> specification, and it must not be cited, restored into `main.tex`, or used
> as a source of scientific definitions. Current definitions are maintained in
> the CIVITA schema and library repositories and documented in the active
> manuscript and its generated appendices.

[`main_tex_inactive_material.tex`](main_tex_inactive_material.tex) holds,
byte for byte, everything that followed the first (active) `\end{document}`
of `main.tex`. TeX stops reading a file at `\end{document}`, so this text had
no effect on `main.pdf`. It was removed from `main.tex` under documentation
audit finding A-10; see the
[A-10 archival report](../../audits/A-10/A-10_legacy_latex_archival_report.md).

## Extraction record

| Field | Value |
| --- | --- |
| Original source file | `main.tex` of [`civita-network/civita-documentation`](https://github.com/civita-network/civita-documentation) |
| Source commit (`main` at extraction) | [`3ab3ba4a8e796b7f364a08c8595c69c5a97625d0`](https://github.com/civita-network/civita-documentation/blob/3ab3ba4a8e796b7f364a08c8595c69c5a97625d0/main.tex) |
| Last commit that changed `main.tex` before extraction | [`1d96d2e9c137782f22928ef5d73f261fce237ca8`](https://github.com/civita-network/civita-documentation/commit/1d96d2e9c137782f22928ef5d73f261fce237ca8) (same blob) |
| Git blob of the original `main.tex` | `1c7201b1fccdbb057ccca25dbda2929bc08061e5` |
| Original `main.tex` | 6,658 lines, 270,984 bytes, SHA-256 `1c8e330dd998675547a1e48e0b5b15a0cfdd84d9e6da771fe798cb125cd2e254` |
| Extraction boundary | After the newline that ends line 202 (`\end{document}`, the first and active one); byte offset 7,952 |
| Extracted range | Lines 203 to 6,658 of the original file, inclusive (6,456 lines, 263,032 bytes) |
| Archived file | `main_tex_inactive_material.tex`, SHA-256 `d85377530a5d256ddddccde556d6385f77aa7f1771226c42426ed9fc6824982a` |
| Retained active `main.tex` | Lines 1 to 202 (7,952 bytes), ending with `\end{document}` and a newline, SHA-256 `a67b5b74f9b125bedcb4405e0f8e500f3614365d98803b5d60cd7293bd182b4e` |
| Encoding and line endings | UTF-8, LF; unchanged |
| Archival date | 2026-12-24 |
| Earliest commit containing the material's opening marker (`UP TO HERE`) | [`5cc761e`](https://github.com/civita-network/civita-documentation/commit/5cc761e) (2026-11-22, "Updates from Overleaf") |

The concatenation of the retained `main.tex` (7,952 bytes) and the archived
file (263,032 bytes) is byte-identical to the original `main.tex` at the
source commit. Check it from a checkout with history:

```sh
git show 3ab3ba4a8e796b7f364a08c8595c69c5a97625d0:main.tex | sha256sum
# 1c8e330dd998675547a1e48e0b5b15a0cfdd84d9e6da771fe798cb125cd2e254
git show 3ab3ba4a8e796b7f364a08c8595c69c5a97625d0:main.tex | tail -n +203 \
  | cmp - archive/legacy-main-tex-inactive-material/main_tex_inactive_material.tex
sha256sum archive/legacy-main-tex-inactive-material/main_tex_inactive_material.tex
```

[`archive_record.json`](archive_record.json) records the same values in
machine-readable form, and `tests/test_legacy_archive.py` checks the archived
file against them.

## What the file contains

The file is preserved exactly, including its comments, equations,
preliminary sections, historical notes, labels, and a second
`\end{document}` near its end (followed by three empty lines). It begins with
the line `UP TO HERE \\` and a commented draft introduction, followed by
earlier drafts of the shared definitions and geometry library, a deprecated
spreadsheet submission workflow, earlier parametrization libraries, field
references for the Excel template tabs, and placeholder parts for the
Computational Database, Parameter Identification, Validation, and
Benchmarking modules.

These descriptions reflect earlier stages of CIVITA development and were not
reconciled with the current specifications. Where they differ from the active
manuscript, the authoritative schemas, libraries, and vocabularies, or the
approved decisions, the archived text is superseded.

The file is not compiled. Its `\includegraphics` paths, `\label`s, and
`\ref`s refer to the repository as it was when the text was written and are
not maintained: `figs/geometries/double_notched_prism.pdf` does not exist,
and the five figures listed below, which only this text referenced, are now
kept in this archive. The archived LaTeX was not edited to point to them.

## Archived legacy-only figures (A-10, decision D-5)

Under decision D-5 (Option B, approved by the project leader on 2026-12-24),
the five figures referenced exclusively by the archived text were moved from
`figs/` into [`figs/`](figs/) of this archive directory, keeping their
original relative paths and their exact bytes. Before the move, no active
LaTeX source, generated file, generator, manifest, provenance declaration,
build or publication workflow, regression test, or other CIVITA repository
(including `civita-website` and `civita-browser`) depended on their paths.
They are historical, are not part of the compiled documents, and must not be
restored into the active manuscript.

Source commit (`main` before the move):
[`3f408202dfdb0c840602a8ad6ed77efb07d10164`](https://github.com/civita-network/civita-documentation/tree/3f408202dfdb0c840602a8ad6ed77efb07d10164/figs).
All five were added in
[`be1a9f3`](https://github.com/civita-network/civita-documentation/commit/be1a9f308d43ef897f13663892b2c70b0f1e3815)
and never changed afterwards. Archival date: 2026-12-24.

| Original path | Archived path (in this directory) | Line of the archived `.tex` | Bytes | SHA-256 |
| --- | --- | --- | --- | --- |
| `figs/reinforcements/external_reinforcement.png` | `figs/reinforcements/external_reinforcement.png` | 2560 | 111,088 | `cb25b8c378710ea511f8b0313827ce16954c2fb72f54e8b2bd33ccbf81c8dec3` |
| `figs/supports/pad_support.png` | `figs/supports/pad_support.png` | 2687 | 30,172 | `84c6af2de3ed29512c80c62fb886ae66c0695faeb27887c15ccf69ed15b17bae` |
| `figs/tests/3pbt.png` | `figs/tests/3pbt.png` | 2613 | 9,415 | `7be9279dc03aab874fa56fb2801332da934d04d5e593fff9643a267fc8f2f5e6` |
| `figs/tests/4pbt.png` | `figs/tests/4pbt.png` | 2630 | 11,697 | `d3e4f64f72b12d22677148bc710841cd48cef2ca8e2a2af54f2ac9699234c9a8` |
| `figs/tests/axial_test.png` | `figs/tests/axial_test.png` | 2646 | 10,348 | `bb2f7a04efbbd975f8204eba87c255304b6fdc69434d7061140ebe371d3b4edb` |

`archive_record.json` (`archived_figures`) records the same values with the
Git blob of each file and the dependency-verification result, and
`tests/test_legacy_archive.py` checks them. Check a figure against its
original from a checkout with history:

```sh
git show 3f408202dfdb0c840602a8ad6ed77efb07d10164:figs/tests/3pbt.png \
  | cmp - archive/legacy-main-tex-inactive-material/figs/tests/3pbt.png
```

## Preservation policy (A-10, decision D-6)

Under decision D-6 (Option A, approved by the project leader on 2026-12-24):

- The archived material, text and figures, is historical and
  non-authoritative.
- Relevant portions may be reviewed selectively during future development of
  the corresponding CIVITA components. No comprehensive review is planned.
- Any reuse requires verification against the current authoritative
  scientific resources on GitHub and the approved decisions (ADRs).
- Archived material never supersedes current approved specifications.

Preserve this directory unchanged; do not correct its historical references.
