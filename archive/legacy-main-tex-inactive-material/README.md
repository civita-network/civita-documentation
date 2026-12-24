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
and the eight figures listed below, which only this text referenced, are now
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

### Additional legacy-only figures (A-10, decision D-5.1)

Under decision D-5.1 (Option A, approved by the project leader on
2026-12-24), the same procedure was applied to the three further figures
that only the archived text referenced. Before the move, they were again
verified to have no active dependency: no active LaTeX source, generated
file, generator, manifest, provenance declaration, build or publication
workflow, regression test, website or browser resource, or other CIVITA
repository listed in the repository inventory referred to their paths
(`roller_support` occurs elsewhere only as a controlled-vocabulary term).
The five D-5 figures and the archived LaTeX were not changed.

Source commit (`main` before the move):
[`948f88af7c23c4676f949bccdfca8c189c0391b4`](https://github.com/civita-network/civita-documentation/tree/948f88af7c23c4676f949bccdfca8c189c0391b4/figs).
All three were added in
[`be1a9f3`](https://github.com/civita-network/civita-documentation/commit/be1a9f308d43ef897f13663892b2c70b0f1e3815)
and never changed afterwards. Archival date: 2026-12-24.

| Original path | Archived path (in this directory) | Line of the archived `.tex` | Bytes | SHA-256 |
| --- | --- | --- | --- | --- |
| `figs/reinforcements/longitudinal.png` | `figs/reinforcements/longitudinal.png` | 2531 | 81,880 | `b3f155c5d945f0a08bbecf9af63d7247e70571337224fe81cc3e63b442a31934` |
| `figs/reinforcements/stirrups.png` | `figs/reinforcements/stirrups.png` | 2543 | 58,493 | `3b47ccf0f9070f109aa40dee10f148f550ca82e7b668563e5e97e0e6280218d8` |
| `figs/supports/roller_support.png` | `figs/supports/roller_support.png` | 2719 | 85,841 | `917468b219062751ad8fe373182b823f3bc1a0cc55a5038eb0542efaca2923e9` |

`archive_record.json` records them in `archived_figures.files` with
`"decision": "A-10 D-5.1"` and their own source commit, and summarizes the
extension in `archived_figures.extensions`. Check a figure against its
original from a checkout with history:

```sh
git show 948f88af7c23c4676f949bccdfca8c189c0391b4:figs/supports/roller_support.png \
  | cmp - archive/legacy-main-tex-inactive-material/figs/supports/roller_support.png
```

The archive now holds eight legacy figures: five under D-5 and three under
D-5.1.

### Historical parametrization assets (A-10, decision D-5.2)

Under decision D-5.2 (Option A, approved by the project leader on
2026-12-24), the 18 historical assets of the four legacy subdirectories of
`parametrization-libraries/` (15 PNG figures and three PowerPoint figure
sources) were moved into [`parametrization-libraries/`](parametrization-libraries/)
of this archive directory, keeping their original relative paths, file names
and exact bytes. Before the move, no active LaTeX source, generated file,
generator, manifest, provenance declaration, build or publication workflow,
regression test, website or browser resource, other CIVITA repository listed
in the repository inventory, or the archived legacy text referred to their
paths. They were superseded by the authoritative Geometry and Reinforcement
Libraries of `civita-schema`, to which the active
[`parametrization-libraries/README.md`](../../parametrization-libraries/README.md)
navigation page links. The eight D-5 and D-5.1 figures and the archived LaTeX
were not changed.

Source commit (`main` before the move):
[`6f112c0baf90a4f42344866dd6bbc653092bf74b`](https://github.com/civita-network/civita-documentation/tree/6f112c0baf90a4f42344866dd6bbc653092bf74b/parametrization-libraries).
All 18 were added at these paths in
[`be1a9f3`](https://github.com/civita-network/civita-documentation/commit/be1a9f308d43ef897f13663892b2c70b0f1e3815)
and never changed afterwards. Archival date: 2026-12-24.

**Two groups of figures.** The eight figures under [`figs/`](figs/) of this
archive (D-5 and D-5.1) come from the manuscript figure folder `figs/` and
are the files the archived LaTeX referred to. The D-5.2 assets under
[`parametrization-libraries/`](parametrization-libraries/) come from the
former parametrization library folders and were never referenced by the
archived LaTeX or the active manuscript. Eight D-5.2 PNG figures are
byte-identical copies (same Git blob and SHA-256) of the eight `figs/`
figures; they are kept as separate copies, not deduplicated, because their
location in the parametrization library folders is part of the historical
record. The other seven PNG figures (geometry illustrations) and the three
PowerPoint sources have no other copy in the repository.

| Original path | Archived path (in this directory) | Bytes | SHA-256 | Byte-identical copy of (in this directory) |
| --- | --- | --- | --- | --- |
| `parametrization-libraries/devices_and_supports_parametrization/devices_and_supports_parametrization_library.pptx` | `parametrization-libraries/devices_and_supports_parametrization/devices_and_supports_parametrization_library.pptx` | 41,071 | `277362193070a0236eea44983db07f11b0cafcf9bdcd767f467a716cccb44a70` | — |
| `parametrization-libraries/devices_and_supports_parametrization/pad_support.png` | `parametrization-libraries/devices_and_supports_parametrization/pad_support.png` | 30,172 | `84c6af2de3ed29512c80c62fb886ae66c0695faeb27887c15ccf69ed15b17bae` | `figs/supports/pad_support.png` |
| `parametrization-libraries/devices_and_supports_parametrization/roller_support.png` | `parametrization-libraries/devices_and_supports_parametrization/roller_support.png` | 85,841 | `917468b219062751ad8fe373182b823f3bc1a0cc55a5038eb0542efaca2923e9` | `figs/supports/roller_support.png` |
| `parametrization-libraries/geometry_parametrization/cube.png` | `parametrization-libraries/geometry_parametrization/cube.png` | 8,903 | `6b43ada10352756c8d4c54b316984bb7043d07f43dff980fd6fb090b72ca8386` | — |
| `parametrization-libraries/geometry_parametrization/cylinder.png` | `parametrization-libraries/geometry_parametrization/cylinder.png` | 29,647 | `df8617aabe1103354520f8e789adc6ef372330b939a265e9fd6444b8256ede63` | — |
| `parametrization-libraries/geometry_parametrization/dogbone.png` | `parametrization-libraries/geometry_parametrization/dogbone.png` | 95,542 | `20e38b930964edacadd58477f457c6e431502d3214bb4a2cbe916b97cee63011` | — |
| `parametrization-libraries/geometry_parametrization/ell_shape.png` | `parametrization-libraries/geometry_parametrization/ell_shape.png` | 29,957 | `d6dec6216dba36b03d12e7bb147bdcaead5c669bac78c3c4daadeaa789c93836` | — |
| `parametrization-libraries/geometry_parametrization/notched_cylinder.png` | `parametrization-libraries/geometry_parametrization/notched_cylinder.png` | 90,511 | `383481835cd965cc6efb84a1edc6b0bbbea8450feba2392a561545f754b63901` | — |
| `parametrization-libraries/geometry_parametrization/notched_prism.png` | `parametrization-libraries/geometry_parametrization/notched_prism.png` | 29,127 | `70d5c84bc10ab9051bd3c817dd44f5a7c62157c477e3dfbb9e1d411ea56feebc` | — |
| `parametrization-libraries/geometry_parametrization/prism.png` | `parametrization-libraries/geometry_parametrization/prism.png` | 17,226 | `48450e27c4db185a3063c4f538d5210a4b44b34d3943dc488f95272036f4f927` | — |
| `parametrization-libraries/reinforcement_parametrization/external_reinforcement.png` | `parametrization-libraries/reinforcement_parametrization/external_reinforcement.png` | 111,088 | `cb25b8c378710ea511f8b0313827ce16954c2fb72f54e8b2bd33ccbf81c8dec3` | `figs/reinforcements/external_reinforcement.png` |
| `parametrization-libraries/reinforcement_parametrization/longitudinal.png` | `parametrization-libraries/reinforcement_parametrization/longitudinal.png` | 81,880 | `b3f155c5d945f0a08bbecf9af63d7247e70571337224fe81cc3e63b442a31934` | `figs/reinforcements/longitudinal.png` |
| `parametrization-libraries/reinforcement_parametrization/stirrups.png` | `parametrization-libraries/reinforcement_parametrization/stirrups.png` | 58,493 | `3b47ccf0f9070f109aa40dee10f148f550ca82e7b668563e5e97e0e6280218d8` | `figs/reinforcements/stirrups.png` |
| `parametrization-libraries/reinforcement_parametrization/reinforcement_parametrization_library.pptx` | `parametrization-libraries/reinforcement_parametrization/reinforcement_parametrization_library.pptx` | 43,965 | `342d75c42b063a6c9d50875b612d4bf0e38bcebf07d2e13372888005782fab4a` | — |
| `parametrization-libraries/tests_parametrization/3pbt.png` | `parametrization-libraries/tests_parametrization/3pbt.png` | 9,415 | `7be9279dc03aab874fa56fb2801332da934d04d5e593fff9643a267fc8f2f5e6` | `figs/tests/3pbt.png` |
| `parametrization-libraries/tests_parametrization/4pbt.png` | `parametrization-libraries/tests_parametrization/4pbt.png` | 11,697 | `d3e4f64f72b12d22677148bc710841cd48cef2ca8e2a2af54f2ac9699234c9a8` | `figs/tests/4pbt.png` |
| `parametrization-libraries/tests_parametrization/axial_test.png` | `parametrization-libraries/tests_parametrization/axial_test.png` | 10,348 | `bb2f7a04efbbd975f8204eba87c255304b6fdc69434d7061140ebe371d3b4edb` | `figs/tests/axial_test.png` |
| `parametrization-libraries/tests_parametrization/tests_parametrization_library.pptx` | `parametrization-libraries/tests_parametrization/tests_parametrization_library.pptx` | 38,513 | `ddfd5d244f9f7b7616b5e96754a91d272f76b85f818d2ed270e9c3125ad28774` | — |

`archive_record.json` records them in `archived_figures.files` with
`"decision": "A-10 D-5.2"`, their asset type, source commit, Git blob,
size, checksum, dependency result and, for the eight copies, `duplicate_of`;
`archived_figures.extensions` summarizes the extension. Check an asset
against its original from a checkout with history:

```sh
git show 6f112c0baf90a4f42344866dd6bbc653092bf74b:parametrization-libraries/geometry_parametrization/cube.png \
  | cmp - archive/legacy-main-tex-inactive-material/parametrization-libraries/geometry_parametrization/cube.png
```

After D-5.2, the archive held 26 visual and figure-source assets: 23 PNG
figures (eight under D-5 and D-5.1 and 15 under D-5.2, of which eight are
duplicate copies) and three PowerPoint sources.

### Historical database hierarchy PowerPoint source (A-10, decision D-8)

Under decision D-8 (Option A, approved by the project leader on
2026-12-24), [`database_hierarchy.pptx`](database_hierarchy.pptx), the
earlier PowerPoint source of the Experimental Database hierarchy figure, was
moved from the repository root to the root of this archive directory,
keeping its file name, its original relative path and its exact bytes. It is
a historical artifact and is no longer the source of the figure: the active
hierarchy figure is a standalone LaTeX/TikZ figure generated by
[`figs/build_database_hierarchy.py`](../../figs/build_database_hierarchy.py)
from the authoritative `database_hierarchy.json` of
`civita-experimental-database-schema`, as described in the
[repository README](../../README.md#experimental-database-hierarchy-figure).
The PowerPoint file was not edited, converted, regenerated or reinterpreted,
and the active figure, its generator and its generator inputs were not
changed.

Before the move, no active LaTeX source, generated file, figure generator or
generator input, manifest, provenance declaration or record, build or
publication workflow, regression test, website or browser resource, other
CIVITA repository listed in the repository inventory, or the archived legacy
text referred to it. The repository README named it only as a retained
historical artifact; that explanation now points here. The 26 D-5, D-5.1 and
D-5.2 assets and the archived LaTeX were not changed.

| Field | Value |
| --- | --- |
| Original path | `database_hierarchy.pptx` (repository root) |
| Archived path (in this directory) | `database_hierarchy.pptx` |
| Source commit (`main` before the move) | [`9e73990d481218fc8a5b2a302b2e49ad4eabf36e`](https://github.com/civita-network/civita-documentation/blob/9e73990d481218fc8a5b2a302b2e49ad4eabf36e/database_hierarchy.pptx) |
| Added in | [`be1a9f3`](https://github.com/civita-network/civita-documentation/commit/be1a9f308d43ef897f13663892b2c70b0f1e3815) (2026-11-11), never changed afterwards |
| Git blob | `5b5bc5c39da1cb08f0d1792ae3257cd80edf08d8` |
| Size | 814,332 bytes |
| SHA-256 | `765e09df48460459d54fbf0ffb8f2760fe374b7381ff1755ccd315f58ca0e812` |
| Archival date | 2026-12-24 |

`archive_record.json` records it in `archived_figures.files` with
`"decision": "A-10 D-8"`, its asset type, historical purpose and dependency
result, and `archived_figures.extensions` summarizes the extension. Check it
against its original from a checkout with history:

```sh
git show 9e73990d481218fc8a5b2a302b2e49ad4eabf36e:database_hierarchy.pptx \
  | cmp - archive/legacy-main-tex-inactive-material/database_hierarchy.pptx
```

The archive now holds 27 visual and figure-source assets: 23 PNG figures
(eight under D-5 and D-5.1 and 15 under D-5.2, of which eight are duplicate
copies) and four PowerPoint sources (three under D-5.2 and one under D-8).
The archived LaTeX and this metadata are additional contents.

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
