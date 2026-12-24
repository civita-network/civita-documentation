# A-10 · Archival of inactive legacy LaTeX material

| Field | Value |
| --- | --- |
| Finding | A-10, inactive legacy material after the first `\end{document}` of `main.tex` |
| Repository | [`civita-network/civita-documentation`](https://github.com/civita-network/civita-documentation) |
| Source commit | `main` at [`3ab3ba4a8e796b7f364a08c8595c69c5a97625d0`](https://github.com/civita-network/civita-documentation/commit/3ab3ba4a8e796b7f364a08c8595c69c5a97625d0); `main.tex` last changed in [`1d96d2e`](https://github.com/civita-network/civita-documentation/commit/1d96d2e9c137782f22928ef5d73f261fce237ca8) |
| Archival date | 2026-12-24 |
| Classification | Level 1, documentation maintenance (CIVITA Agent Development Policy v1.3, Section 5) |
| Status | **Implementation complete; submitted for independent review and project-leader acceptance. Not closed.** |
| Related | A-09 ([repository reference audit](../A-09/A-09_repository_reference_audit.md)), carried out in the same change |

## 1. Scope

`main.tex` contained an active document of 202 lines followed by 6,456 lines of earlier draft material. TeX stops reading the file at the first `\end{document}`, so this material was never typeset; earlier audits (A-06, A-07) excluded it and kept it byte-identical. A-10 moves it, unchanged, to a historical archive and leaves `main.tex` ending at its active `\end{document}`.

Out of scope, as instructed: incorporating any archived content into the manuscript, and reconciling the archived scientific descriptions with current CIVITA specifications.

## 2. Boundary

| Item | Value |
| --- | --- |
| First (active) `\end{document}` | Line 202 of `main.tex`, directly after `\bibliography{references}` and a blank line |
| Boundary | After the newline ending line 202; byte offset 7,952 |
| Archived range | Lines 203 to 6,658 inclusive: 6,456 lines, 263,032 bytes |
| Contents of the range | Starts with an empty line and `UP TO HERE \\`; contains a second `\end{document}` (former line 6,655) followed by three empty lines |
| Earliest history | The opening marker `UP TO HERE` first appears in [`5cc761e`](https://github.com/civita-network/civita-documentation/commit/5cc761e) (2026-11-22, "Updates from Overleaf") |

## 3. Archive

[`archive/legacy-main-tex-inactive-material/`](../../archive/legacy-main-tex-inactive-material/README.md):

| File | Purpose |
| --- | --- |
| `main_tex_inactive_material.tex` | The extracted range, byte for byte (UTF-8, LF) |
| `README.md` | Marks the material as obsolete, inactive and not authoritative; extraction record; reproduction commands; description of the contents |
| `archive_record.json` | Machine-readable extraction record used by the regression test |

### Checksums

| Object | Lines | Bytes | SHA-256 |
| --- | --- | --- | --- |
| Original `main.tex` at `3ab3ba4` (Git blob `1c7201b1fccdbb057ccca25dbda2929bc08061e5`) | 6,658 | 270,984 | `1c8e330dd998675547a1e48e0b5b15a0cfdd84d9e6da771fe798cb125cd2e254` |
| Retained `main.tex` (lines 1–202) | 202 | 7,952 | `a67b5b74f9b125bedcb4405e0f8e500f3614365d98803b5d60cd7293bd182b4e` |
| Archived `main_tex_inactive_material.tex` (lines 203–6,658) | 6,456 | 263,032 | `d85377530a5d256ddddccde556d6385f77aa7f1771226c42426ed9fc6824982a` |

The retained file followed by the archived file is byte-identical to the original (`cmp`), and 7,952 + 263,032 = 270,984 bytes.

## 4. Changes

| File | Change |
| --- | --- |
| `main.tex` | Lines 203–6,658 removed. Lines 1–202 unchanged; the file ends with `\end{document}` and a newline. |
| `archive/legacy-main-tex-inactive-material/` | New: archived material, README, record. |
| `tests/test_legacy_archive.py` | New regression test (5 tests): `main.tex` has exactly one `\end{document}` and ends with it; the archived file matches the size, line count and checksum of its record; the record is consistent; when the source commit is in the local history, the original is reproduced exactly from the retained part and the archive; the archive is marked non-authoritative and is not included by any active document. |
| `README.md` | Bibliography wording updated, and a short "Archived legacy material" section added (A-09, P-2). |

Unchanged: Parts I–III, Appendices A–C, generated files, figures, `references.bib`, manifests, `documentation_provenance.json`, `provenance/declarations.json`, workflows, generators and the existing tests. The existing tests that place synthetic text after `\end{document}` (`test_bibliography`, `test_documentation_provenance`) still test the tools' robustness and were kept.

### Effect on the tooling

- **Labels.** The two generators that collect manuscript labels for cross-reference checks (`generate_schema_reference.py`, `generate_vocabulary_catalog.py`) read all of `main.tex` and skip `archive/`. The archived text defined 72 labels; 13 are also defined in active files and 59 are defined only there. None of the 59 is referenced by any active file, generator, manifest or test, and all generator `--check` runs pass after the change.
- **Provenance.** The consolidated provenance follows `\input` only up to `\end{document}`; `check` passes and `documentation_provenance.json` is unchanged. The source tree digest of the next build changes, as it does for every source change.
- **Bibliography.** `validate_bibliography.py` reads citations up to the first `\end{document}` and reports the same 11 entries and 11 cited keys.

## 5. Observations on the archived material (no action taken)

- The archived text is a set of earlier drafts: shared definitions, the geometry library, a deprecated spreadsheet submission workflow, earlier parametrization libraries, field references for the Excel template tabs, and placeholder parts for the other modules. It was not reviewed for scientific correctness.
- `figs/geometries/double_notched_prism.pdf`, included by the archived text, does not exist.
- Five tracked figures are referenced only by the archived text: `figs/reinforcements/external_reinforcement.png`, `figs/supports/pad_support.png`, `figs/tests/3pbt.png`, `figs/tests/4pbt.png`, `figs/tests/axial_test.png`. They were kept in place.

## 6. Verification

Local verification used TeX Live 2023 (pdfTeX 1.40.25), full-history clones of `civita-schema` (`main` at `92e94f0`) and `civita-experimental-database-schema` (`main` at `ba9d3f7`), and copies of the repository at the baseline `3ab3ba4` and after the change. The publishing workflow uses TeX Live 2025.

| Check | Baseline | After |
| --- | --- | --- |
| `python3 -m unittest discover -s tests` (with both source directories) | 228 tests, OK | 233 tests, OK |
| `documentation_provenance.py check` | consistent | consistent, record unchanged |
| `documentation_provenance.py verify --run-component-checks` | passes; Appendices A, B, C and the Reinforcement Catalog up to date | passes, same result |
| `validate_bibliography.py` before and after compilation | 11 entries, 11 cited keys, consistent | same |
| `main.pdf` | 147 pages; 0 overfull boxes; no undefined citation or reference | 147 pages; 0 overfull boxes; no undefined citation or reference |
| `reinforcement_catalog.pdf` | 22 pages; 0 overfull boxes; no undefined reference | same |
| `check_pdf_text.py` on both PDFs | passed (14 identifiers intact, no OT1 typewriter fonts) | passed, same |
| `main.aux`, `main.toc`, `main.out` | — | byte-identical to the baseline |
| Extracted text (`pdftotext -layout`) | — | identical for both PDFs |
| Rendered pages (`pdftoppm`, 50 dpi) | — | all 147 + 22 pages pixel-identical |
| PDF bytes | — | identical in size; the only differences are `/CreationDate`, `/ModDate` and `/ID`, which change with every build |

The typeset document is therefore unchanged by A-10, as expected. Publication and the CI results on GitHub are recorded in Section 7.

## 7. Publication

| Item | Value |
| --- | --- |
| Source commit (A-09 and A-10) | [`50d78a74d985b271f1ee8e39eb478bcfb8febb85`](https://github.com/civita-network/civita-documentation/commit/50d78a74d985b271f1ee8e39eb478bcfb8febb85), pushed to `main` on 2026-12-24 |
| Publication commit | [`8657eda`](https://github.com/civita-network/civita-documentation/commit/8657eda), parent `50d78a7`, changes only the two PDFs and their build records |
| Compile run | [51588618302](https://github.com/civita-network/civita-documentation/actions/runs/51588618302), success (TeX Live 2025, pdfTeX 1.40.28) |
| `main.pdf` | 147 pages, 2,210,448 bytes, SHA-256 `1b357dfe3abc05bb180c4c4075ac9b589b959bef1ade5b337e4843e7cb5f136d` |
| `reinforcement_catalog.pdf` | 22 pages, 550,911 bytes, SHA-256 `a32ba3f93a6b4050ae6569140ef7b89f6ff1f91952b7e372583a0d282de1ffd0` |

Workflows run for the source commit, all successful: Documentation provenance ([51588618199](https://github.com/civita-network/civita-documentation/actions/runs/51588618199), including `verify --run-component-checks`), Bibliography ([51588618200](https://github.com/civita-network/civita-documentation/actions/runs/51588618200)), Geometry catalog ([51588618249](https://github.com/civita-network/civita-documentation/actions/runs/51588618249), full test suite), Reinforcement catalog ([51588618144](https://github.com/civita-network/civita-documentation/actions/runs/51588618144), full test suite), and Compile CIVITA documentation (above; PDF text check, citation check and build records). The Schema reference and Vocabulary catalog workflows are path-filtered and were not triggered: none of their inputs changed, and their last runs (at `1d96d2e`) succeeded. The compile log has no overfull box; the undefined-reference warnings it contains occur only in the intermediate latexmk passes.

**Published PDFs before and after.** The published PDFs of `3018b38` (source `1d96d2e`) and `8657eda` (source `50d78a7`) have the same page counts and byte sizes, identical extracted text and pixel-identical rendered pages. Their bytes differ only in the PDF Keywords, which name the source commit and source tree digest by design, and in `/ID`. The build records differ only in the source commit, source tree digest, workflow run and PDF checksums. The scientific source revisions are unchanged: `civita-schema@92e94f0` and `civita-experimental-database-schema@ba9d3f7` and `@4be59a0`.

## 8. Outstanding decisions

| ID | Decision | Owner |
| --- | --- | --- |
| D-5 | Retain or remove the five figures referenced only by the archived text (Section 5). Removing them is not required for A-10 and was not done. | Project leader |
| D-6 | Whether any of the archived explanatory text should later be reviewed as input for current documentation. Any such use requires a separate scientific review against the current specifications; the archive itself remains non-authoritative. | Project leader |

## 9. Closure

A-10 is **not closed**. The implementation is submitted for independent review and for acceptance by the project leader.

## Project-leader decisions (2026-12-24)

**D-5: Option B approved.** Move the five legacy-only figures identified in Section 5 into the historical archive, preserving their original relative directory hierarchy and exact bytes. First verify that no active documentation, tooling, or other CIVITA repository depends on their current paths; if dependencies exist, report them before moving affected files. Record original and archival paths and checksums in the archive manifest. Preserve the archived LaTeX unchanged. Implementation pending. A-09 and A-10 remain open until formal closure approval.

**D-6: Option A approved (2026-12-24).** Preserve the archived scientific material as a non-authoritative historical resource. Review relevant portions selectively during future component and documentation development; no comprehensive review or incorporation is authorized now. Any reuse requires verification against current authoritative GitHub resources and approved ADRs and must not supersede current specifications. A-09 and A-10 remain open until formal closure approval.
