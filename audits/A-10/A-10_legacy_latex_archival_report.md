# A-10 · Archival of inactive legacy LaTeX material

| Field | Value |
| --- | --- |
| Finding | A-10, inactive legacy material after the first `\end{document}` of `main.tex` |
| Repository | [`civita-network/civita-documentation`](https://github.com/civita-network/civita-documentation) |
| Source commit | `main` at [`3ab3ba4a8e796b7f364a08c8595c69c5a97625d0`](https://github.com/civita-network/civita-documentation/commit/3ab3ba4a8e796b7f364a08c8595c69c5a97625d0); `main.tex` last changed in [`1d96d2e`](https://github.com/civita-network/civita-documentation/commit/1d96d2e9c137782f22928ef5d73f261fce237ca8) |
| Archival date | 2026-12-24 |
| Classification | Level 1, documentation maintenance (CIVITA Agent Development Policy v1.3, Section 5) |
| Status | **A-09 and A-10 formally closed on 2026-12-24; D-3 transferred, D-4 deferred and outstanding.** See final closure record below. |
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

## Implementation of the approved decisions (2026-12-24)

Full evidence: [A-09/A-10 decision implementation report](../A-09-A-10/A-09-A-10_decision_implementation_report.md).

**D-5: implemented and published** at [`4d3a80d`](https://github.com/civita-network/civita-documentation/commit/4d3a80de8cb5daeef285c79b919bfad56ebb6c6d). A dependency audit of active LaTeX, generated files, generators, manifests, provenance declarations, workflows, tests and all other CIVITA repositories found no active use of the five figures of Section 5. They were moved byte for byte into `archive/legacy-main-tex-inactive-material/figs/`, preserving their relative paths:

| Original path | Archived path | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `figs/reinforcements/external_reinforcement.png` | `archive/legacy-main-tex-inactive-material/figs/reinforcements/external_reinforcement.png` | 111,088 | `cb25b8c378710ea511f8b0313827ce16954c2fb72f54e8b2bd33ccbf81c8dec3` |
| `figs/supports/pad_support.png` | `archive/legacy-main-tex-inactive-material/figs/supports/pad_support.png` | 30,172 | `84c6af2de3ed29512c80c62fb886ae66c0695faeb27887c15ccf69ed15b17bae` |
| `figs/tests/3pbt.png` | `archive/legacy-main-tex-inactive-material/figs/tests/3pbt.png` | 9,415 | `7be9279dc03aab874fa56fb2801332da934d04d5e593fff9643a267fc8f2f5e6` |
| `figs/tests/4pbt.png` | `archive/legacy-main-tex-inactive-material/figs/tests/4pbt.png` | 11,697 | `d3e4f64f72b12d22677148bc710841cd48cef2ca8e2a2af54f2ac9699234c9a8` |
| `figs/tests/axial_test.png` | `archive/legacy-main-tex-inactive-material/figs/tests/axial_test.png` | 10,348 | `bb2f7a04efbbd975f8204eba87c255304b6fdc69434d7061140ebe371d3b4edb` |

Source commit `3f408202dfdb0c840602a8ad6ed77efb07d10164` (all five added in `be1a9f3`, unchanged since); archival date 2026-12-24. `archive_record.json` (`archived_figures`) and the archive README record the paths, Git blobs, sizes, checksums and dependency results; `tests/test_legacy_archive.py` has five new tests. The archived LaTeX is byte-identical (SHA-256 `d8537753…6824982a`); `main.tex` still ends at its only `\end{document}`.

Additional finding: `figs/reinforcements/longitudinal.png`, `figs/reinforcements/stirrups.png` and `figs/supports/roller_support.png` are also used only by the archived text (lines 2531, 2543, 2719) but were not among the five figures approved under D-5. They were left in place pending a project-leader decision.

**D-6: implemented and published** at the same commit. The archive README records the approved preservation policy: historical and non-authoritative; selective future review allowed; reuse only after verification against current authoritative resources and ADRs; never superseding current specifications. No scientific review was conducted and nothing was incorporated into the manuscript.

Publication: PDFs regenerated at [`a431483`](https://github.com/civita-network/civita-documentation/commit/a43148335a4717a1b98c2755a23dd3124f3ab4b8) by run [51592095078](https://github.com/civita-network/civita-documentation/actions/runs/51592095078); extracted text and all 147 + 22 rendered pages identical to the baseline `8657eda`. A-10 is **not closed**: closure awaits independent review and the project leader's decision.

## Additional project-leader decision: D-5.1

**D-5.1: Option A approved (2026-12-24).** Extend the approved D-5 archival procedure to `figs/reinforcements/longitudinal.png`, `figs/reinforcements/stirrups.png`, and `figs/supports/roller_support.png`. Verify absence of active dependencies across CIVITA before moving each figure; preserve exact bytes and relative paths in the existing legacy archive, extend the archive manifest and regression tests, and preserve archived LaTeX unchanged. Implementation pending. D-4 remains deferred; A-09 and A-10 remain open pending explicit closure approval.

## Implementation of D-5.1 (2026-12-24)

Full evidence: [A-09/A-10 decision implementation report, Section 18](../A-09-A-10/A-09-A-10_decision_implementation_report.md#18-d-51--three-further-legacy-only-figures).

**D-5.1: implemented and published** at [`576a514`](https://github.com/civita-network/civita-documentation/commit/576a5147b64f1e235959b3d3aac1ad6ad2e84631), with the PDFs regenerated at [`5d32451`](https://github.com/civita-network/civita-documentation/commit/5d324517f1ebfc0f8d0de703b03b75ff979ecd01) by run [51595529483](https://github.com/civita-network/civita-documentation/actions/runs/51595529483). The D-5 dependency audit was repeated for the three figures at source commit `948f88af7c23c4676f949bccdfca8c189c0391b4` across active LaTeX, generated files, generators, manifests, provenance declarations, workflows, tests and all 16 other repositories of `REPOSITORIES.md`, including `civita-website` and `civita-browser`. No active dependency was found; the archived text is the sole reference to each path. They were moved as pure renames:

| Original path | Archived path | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `figs/reinforcements/longitudinal.png` | `archive/legacy-main-tex-inactive-material/figs/reinforcements/longitudinal.png` | 81,880 | `b3f155c5d945f0a08bbecf9af63d7247e70571337224fe81cc3e63b442a31934` |
| `figs/reinforcements/stirrups.png` | `archive/legacy-main-tex-inactive-material/figs/reinforcements/stirrups.png` | 58,493 | `3b47ccf0f9070f109aa40dee10f148f550ca82e7b668563e5e97e0e6280218d8` |
| `figs/supports/roller_support.png` | `archive/legacy-main-tex-inactive-material/figs/supports/roller_support.png` | 85,841 | `917468b219062751ad8fe373182b823f3bc1a0cc55a5038eb0542efaca2923e9` |

All three were added in `be1a9f3` and never changed afterwards; archival date 2026-12-24. `archive_record.json` has three new entries (`"decision": "A-10 D-5.1"`) and an `archived_figures.extensions` summary. The five D-5 entries are unchanged. The archive README and `tests/test_legacy_archive.py` cover all eight figures (240 tests pass). The archive now holds eight legacy figures. The archived LaTeX is byte-identical (SHA-256 `d8537753…6824982a`), and `main.tex` is unchanged (SHA-256 `a67b5b74…bd182b4e`). The typeset content of both PDFs is unchanged: extracted text is identical, and all 147 + 22 rendered pages are pixel-identical to `a431483`.

Final inventory: under `figs/`, no figure is referenced only by the archived text. Eighteen unreferenced files remain under `parametrization-libraries/*/`: byte-identical copies of the eight archived figures, seven geometry PNGs, and three PowerPoint files. They are outside the D-5.1 scope and were not moved; see the implementation report, Section 18.

A-10 is **not closed**: closure awaits independent review and explicit project-leader approval.

## Additional project-leader decision: D-5.2

**D-5.2: Option A approved (2026-12-24).** Archive all 18 historical assets (15 PNGs and three PowerPoint sources) in the four legacy parametrization subdirectories under `parametrization-libraries/`, preserving exact bytes, original relative hierarchy and duplicate copies in the existing historical archive. Verify absence of active dependencies across CIVITA before moving each asset; record original and archival paths, source revisions and checksums, extend archive regression tests, and leave the active navigation README in place. Preserve archived LaTeX and previously archived assets unchanged. Implementation pending. D-4 remains deferred; A-09 and A-10 remain open pending explicit closure approval.

## Implementation of D-5.2 (2026-12-24)

Full evidence: [A-09/A-10 decision implementation report, Sections 19 and 20](../A-09-A-10/A-09-A-10_decision_implementation_report.md#19-d-52--historical-parametrization-assets).

**D-5.2: implemented and published** at [`366c9e8`](https://github.com/civita-network/civita-documentation/commit/366c9e84526a48261ecc94753e1a4c08a3743b18), with the PDFs regenerated at [`b00e2de`](https://github.com/civita-network/civita-documentation/commit/b00e2dea83a70cb20f483e54b4f2d96009fc27eb) by run [51597908795](https://github.com/civita-network/civita-documentation/actions/runs/51597908795). The inventory at source commit `6f112c0baf90a4f42344866dd6bbc653092bf74b` matched the approved 18 files exactly (15 PNGs, three PowerPoint sources; all added at their paths in `be1a9f3` and never changed). The dependency audit covered active LaTeX, generated catalogs, generators, manifests, provenance records, workflows, tests, the archived legacy text and all 16 other repositories of `REPOSITORIES.md`, including `civita-website` and `civita-browser`. No active dependency was found; the only mentions are audit and project-management records. All 18 files were moved as pure renames into `archive/legacy-main-tex-inactive-material/parametrization-libraries/`, preserving their relative hierarchy, file names and bytes; archival date 2026-12-24.

Eight PNGs are byte-identical (same Git blob and SHA-256) to the eight figures archived from `figs/` under D-5 and D-5.1: `pad_support`, `roller_support`, `external_reinforcement`, `longitudinal`, `stirrups`, `3pbt`, `4pbt` and `axial_test`. They were retained as separate copies and recorded with `duplicate_of`. The seven geometry PNGs and three PowerPoint sources have no other copy. `archive_record.json` gained a D-5.2 extension and 18 entries (pure addition); the archive README explains the two groups of figures; `tests/test_legacy_archive.py` has four new tests, and 244 tests pass. The archive now holds 26 visual and figure-source assets (23 PNGs, eight of them duplicate copies, and three PowerPoint sources), all matching their recorded checksums. `parametrization-libraries/` contains only its unchanged D-2 navigation README.

The archived LaTeX (SHA-256 `d8537753…6824982a`), `main.tex` (SHA-256 `a67b5b74…bd182b4e`) and the eight earlier figures are unchanged. Both PDFs keep their extracted text, and all 147 + 22 rendered pages are identical to `5d32451`; only the Keywords and `/ID` differ.

Final repository inventory (implementation report, Section 20): no further legacy figures remain outside the archive. Two groups are reported for decision and were not moved: LaTeX build intermediates tracked since the Overleaf period (`main.aux`, `main.log`, `main.out`, `main.toc`, `main.synctex.gz`, `main.synctex(busy)`), and the historical `database_hierarchy.pptx`, which the README already documents as retained.

A-10 is **not closed**: closure awaits independent review and explicit project-leader approval. D-4 (A-09) remains deferred.

## Subsequent project-leader decisions: D-7 and D-8 (2026-12-24)

**D-7: Option A approved.** Remove the six tracked LaTeX build intermediates (`main.aux`, `main.log`, `main.out`, `main.toc`, `main.synctex.gz`, `main.synctex(busy)`) from Git tracking, preserving working copies and existing ignore rules, and add `*.synctex(busy)` to `.gitignore`. First verify compatibility with the Overleaf synchronization workflow; if compatibility cannot be established, defer D-7 and report the blocker. Do not change Overleaf configuration without approval.

**D-8: Option A approved.** Archive `database_hierarchy.pptx` with the historical figure-source assets, preserving exact bytes, original filename, source revision and checksum. Verify absence of active dependencies, update archival metadata, README references and regression tests, and leave the active programmatically generated hierarchy figure and its inputs unchanged.

Both decisions are approved, implementation pending. D-3 remains assigned to Workstream 01; D-4 remains deferred. A-09 and A-10 remain formally open until explicit project-leader closure approval.

## Implementation of D-7 and D-8 (2026-12-24)

Full evidence: [A-09/A-10 decision implementation report, Sections 21 to 23](../A-09-A-10/A-09-A-10_decision_implementation_report.md#21-d-7--latex-build-intermediates).

**D-8: implemented and published** at [`e39f569`](https://github.com/civita-network/civita-documentation/commit/e39f5694a1a9737df3a43ff2cde24d8d398d7f54). No active dependency was found in active LaTeX, generated catalogs, the hierarchy figure generator and its inputs, provenance records, workflows, tests, website and browser resources, the archived legacy text or the 16 other repositories; the repository README named the file only as a historical artifact. `database_hierarchy.pptx` was moved as a pure rename to `archive/legacy-main-tex-inactive-material/database_hierarchy.pptx`, preserving its name, original relative path and bytes: source commit `9e73990d481218fc8a5b2a302b2e49ad4eabf36e`, added in `be1a9f3`, Git blob `5b5bc5c39da1cb08f0d1792ae3257cd80edf08d8`, 814,332 bytes, SHA-256 `765e09df48460459d54fbf0ffb8f2760fe374b7381ff1755ccd315f58ca0e812`, archival date 2026-12-24. `archive_record.json` gained a D-8 extension and one entry (pure addition, with historical purpose); both READMEs point to the new location and keep the statement that the file is historical and non-authoritative. The archive now holds 27 visual and figure-source assets (23 PNGs, eight of them duplicate copies, and four PowerPoint sources). The active hierarchy figure, `figs/build_database_hierarchy.py` and its inputs, the 26 earlier assets and the archived LaTeX (SHA-256 `d8537753…6824982a`) are unchanged.

**D-7: implemented and published** at [`8833ace`](https://github.com/civita-network/civita-documentation/commit/8833ace7d70a78d7c39427ddf7e7d023553bef42), after the Overleaf compatibility check. The Git history shows an active Overleaf GitHub synchronization (22 Overleaf pushes and 19 merges, last on 2026-12-13); the Overleaf project was created without the six files, which came from direct pushes on 2026-11-11; Overleaf pushes have changed only `.tex` sources and are merged three-way from the last-synchronized commit; and earlier GitHub-side deletions were pulled into Overleaf and never restored by its later pushes. Removing the files therefore affects neither direction of the synchronization, compilation, manual editing nor publication; the residual assumptions about the Overleaf service are stated in the report. The six files were removed with `git rm --cached` (working copies kept), `*.synctex(busy)` was added to `.gitignore`, and all six are ignored and untracked. A fresh checkout compiles both documents and regenerates the intermediates, which stay ignored; no Overleaf setting was changed.

Verification: 250 tests pass (six new in `tests/test_legacy_archive.py`); provenance `check` and `verify` (including the four generator `--check`s and both build records), bibliography validation and all GitHub Actions succeed. The compile workflow, started through its `workflow_dispatch` trigger, published [`5bde4ee`](https://github.com/civita-network/civita-documentation/commit/5bde4ee65c429927bf57c480fa50544347553be2) (run [51601636746](https://github.com/civita-network/civita-documentation/actions/runs/51601636746)): no overfull box and no unresolved reference or citation in the final passes. Extracted text and all 147 + 22 rendered pages are identical to `b00e2de`; only the Keywords, creation and modification dates, and `/ID` differ.

D-7 and D-8 are submitted for independent review. They are not prerequisites for closing A-10. A-10 is **not closed**: closure requires explicit project-leader approval. D-4 (A-09) remains deferred.

## Formal closure of A-09 and A-10 (2026-12-24)

**Formal closure approved by the project leader on 2026-12-24 following independent review. A-09 and A-10 are closed.** D-1, D-2, D-5, D-5.1, D-5.2 and D-6 are implemented and accepted; D-7 and D-8 maintenance is accepted. D-3 remains assigned to Workstream 01 and is not closed by this decision. D-4 remains an approved, outstanding deferred follow-up owned by Workstream 06: retain `incoming/openalex-search-record` unchanged until normal tag-write access is available, publish and verify `archive/openalex-search-record-original` at `7d2b6a39c74419441225bc9787bec64fedd64cff`, verify preservation on main, then remove the branch under the existing approved procedure. No tag or branch operation is performed by this closure. Overleaf synchronization behavior remains to be observed at the next normal pull; compilation and Git tracking were verified. Independent review verified Git object identity, scoped repository changes and successful CI; local test counts and PDF rendering comparisons were reported by the implementing agent, not independently rerun. This closes the two audit findings only, not the Documentation workstream or a formal scientific release.
