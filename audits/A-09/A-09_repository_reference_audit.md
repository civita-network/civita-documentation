# A-09 · Repository path and reference audit

| Field | Value |
| --- | --- |
| Finding | A-09, repository path consistency |
| Repository | [`civita-network/civita-documentation`](https://github.com/civita-network/civita-documentation) |
| Audited baseline | `main` at [`3ab3ba4`](https://github.com/civita-network/civita-documentation/commit/3ab3ba4a8e796b7f364a08c8595c69c5a97625d0) (2026-12-24) |
| Date | 2026-12-24 |
| Classification | Level 1, documentation correction (CIVITA Agent Development Policy v1.3, Section 5) |
| Status | **A-09 and A-10 formally closed on 2026-12-24; D-3 transferred, D-4 deferred and outstanding.** See final closure record below. |
| Related | A-10 ([legacy LaTeX archival](../A-10/A-10_legacy_latex_archival_report.md)), carried out in the same change |

## 1. Governing sources

- `civita-network/civita-project-management` at `fd46fbf`: `AGENT_DEVELOPMENT_POLICY.md` (v1.3, CIVITA-ADR-0014), `REPOSITORIES.md`, `PROJECT_STATE.md`, `workstreams/06-documentation.md`.
- Approved decisions that bear on references: CIVITA-ADR-0001 (scientific architecture, authoritative architecture figure), CIVITA-ADR-0004 (pre-release versioning: publication to `main` is not a release), CIVITA-ADR-0006 (resource ownership: component-specific resources in the component repository, global resources in `civita-schema`), CIVITA-ADR-0009 and -0014 (GitHub-first `main` development).
- Repository instructions: `CLAUDE.md`, `AGENTS.md`, `README.md`, `LICENSING.md`, the A-06 citation review and the A-07 records.
- Approved editorial decisions of 2026-12-24 (A-07 closure record): the Scientific Provenance section stays unprinted with its infrastructure operational, and the Reinforcement Library Catalog is a separately published companion document.

No scientific decision was needed or taken. Historical proposals (for example the seven-part manual organization of Workstream 06, which is still a proposal) were not treated as approved structure.

## 2. Method

Every Git-tracked text file of the repository (164 files; PDFs, images, the PowerPoint file and LaTeX by-products excluded) was scanned for:

1. GitHub URLs of `civita-network` repositories (`github.com` and `raw.githubusercontent.com`), parsed into repository, kind (`blob`, `tree`, `commit`, `raw`, bare repository), ref and path;
2. commit hashes, full or abbreviated, quoted in records, generated files and manifests;
3. relative Markdown links;
4. LaTeX `\input`, `\include`, `\InputIfFileExists` and `\includegraphics` paths in the active sources (all `.tex` files outside `archive/`, and `main.tex` up to its active `\end{document}`);
5. `actions/checkout` repositories and refs in the GitHub Actions workflows, and the source-repository constants and defaults of the generators;
6. repository names in prose.

Each reference was checked against the actual resource: full-history clones of `civita-schema` (`main` at `92e94f0`), `civita-experimental-database-schema` (`main` at `ba9d3f7`), `civita-documentation`, `civita` and `civita-project-management`, using `git cat-file` for paths at their refs and `git merge-base --is-ancestor` for membership of pinned commits in `main`. Workflow run links were checked with the GitHub API. Incoming references from the two known downstream consumers (`civita-browser`, `civita-website`) were checked against the documentation paths they load. `scripts/documentation_provenance.py verify --run-component-checks` was run against the source clones. The scan scripts are not part of the repository; the results are recorded below.

## 3. Classification

| Class | Meaning | Treatment |
| --- | --- | --- |
| 1 | Current authoritative reference | Retained. |
| 2 | Valid immutable historical reference | Retained unchanged. Never replaced by a mutable `main` reference. |
| 3 | Outdated but non-authoritative navigation reference | Retained or flagged; corrected only where unambiguous and in scope. |
| 4 | Incorrect or broken reference | Corrected where the intended resource is unambiguous. |
| 5 | Ambiguous; scientific or architectural clarification required | Not changed; recorded as an outstanding decision. |

## 4. Reference inventory

### 4.1 GitHub URLs of CIVITA repositories (154, all resolve)

| Location | Kind and ref | Count | Result | Class |
| --- | --- | --- | --- | --- |
| Generated Appendix B entries `vocabularies/*.tex` and catalog | `blob` and `tree` at the pins `ba9d3f7…` (EDB) and `92e94f0…` (schema) | 19 | Every path exists at its pin; both pins are on `main` | 2 (scientific source pins) |
| Generated Appendix C entries `schemas/*.tex` and catalog | `blob` and `tree` at `ba9d3f7…` | 12 | Every path exists at its pin | 2 |
| Generated Appendix A and Reinforcement Catalog headers (`geometries/catalog.tex`, `reinforcements/catalog.tex`) | `tree` at `92e94f0…` | 2 | Exists | 2 |
| Generated Appendix C, `schemas/geometries.tex`, `schemas/reinforcement_components.tex` and `schemas/catalog_manifest.json` | `raw.githubusercontent.com/…/civita-schema/main/libraries/…` | 6 | Paths exist on `main` | 1, reproduced verbatim from the `x-civita-geometry-library`, `x-civita-geometry-standards` and `x-civita-reinforcement-library` annotations of the pinned source schemas (see 5.3) |
| Manifests, `documentation_provenance.json`, `provenance/declarations.json`, both build records | Bare repository URLs (`civita-schema`, `civita-experimental-database-schema`, `civita-documentation`) | 61 | All three repositories exist; pinned commits verified separately (4.3) | 1 |
| Scripts and tests (generator defaults, provenance URL patterns, synthetic fixtures) | Bare repository URLs; one `blob/main` (expected link to the published catalog) | 16 | Exist | 1 |
| `README.md` | `blob/main` and `tree/main` links to the authoritative source files (`database_hierarchy.json`, `geometry_library.json`, `reinforcement_library.json`, `concrete-experimental-database-vocab/`), the umbrella `civita` policies; bare repository link | 8 | All paths exist on `main` | 1 (navigation to the current authoritative source; the pins are in the manifests) |
| `LICENSING.md`, `.github/pull_request_template.md` | `civita/blob/main/{LICENSING,AUTHORS,CONTRIBUTING}.md` | 6 | Exist on `civita` `main` (`add0207`) | 1 |
| `Part-II.tex` (Section 6.3) | `civita-documentation/blob/main/reinforcement_catalog.pdf` | 1 | Exists; the separately published companion document | 1 |
| `parametrization-libraries/README.md` | `tree/main/libraries/geometry`, `tree/main/libraries/reinforcements`; `tree/33f0303…/libraries/reinforcements/figures` | 3 | All exist; the `33f0303` statement was incorrect (see 5.1, P-1) | 1, 1, **4** |
| `archive/manual-*-entries/` (archived former manual entries and their READMEs) | `blob/main` links in the archived LaTeX; bare repository links in the READMEs | 9 | All resolve | 3 (archived text; preserved) and 1 |
| `audits/A-07/` | `commit/<full SHA>` links to `592a549`, `10bdcda`, `be2dd54`, `f9d79fb`, `e2bcdf8`; bare repository link | 11 | Every commit exists and is on `main` | 2 |

### 4.2 GitHub Actions run links (3, all resolve)

| Location | Run | Result | Class |
| --- | --- | --- | --- |
| `audits/A-07/A-07_typography_and_page_layout_audit.md` | 51562051785 | Compile workflow, success, head `592a549` | 2 |
| `audits/A-07/A-07_implementation_report.md` | 51572935233 | Compile workflow, success, head `be2dd54` | 2 |
| `main.pdf.build.json`, `reinforcement_catalog.pdf.build.json` | 51581335682 | Compile workflow, success, head `1d96d2e` (the recorded source commit) | 2 |

GitHub retains workflow runs and their logs for a limited period; these links are evidence pointers, not permanent archives.

### 4.3 Commit hashes (25 distinct, all resolve)

| Hash | Repository | Where cited | Result | Class |
| --- | --- | --- | --- | --- |
| `92e94f07db16…` | civita-schema | Appendix A, B, Reinforcement Catalog pins; manifests; archive READMEs; A-07 report | On `main`; `verify` passes | 2 (authoritative source pin, unchanged) |
| `ba9d3f7ba34d…` | civita-experimental-database-schema | Appendix B and C pins; manifests; archive READMEs | On `main`; `verify` passes | 2 (unchanged) |
| `4be59a0d7f2a…` | civita-experimental-database-schema | Hierarchy figure pin (`provenance/declarations.json`) | On `main`; `verify` passes; the acknowledged divergence with Appendix C is recorded | 2 (unchanged) |
| `33f0303` | civita-schema | `parametrization-libraries/README.md` | On `main` | 2, but the claim made about it was incorrect (P-1) |
| `c21bdd0`, `c44f7c7`, `5f32fd9` | civita-documentation | Origins of the archived manual entries | On `main` | 2 |
| `592a549`, `10bdcda`, `be2dd54`, `f9d79fb`, `e2bcdf8`, `d6d0db5`, `ab7a85c…`, `ca925b5…` | civita-documentation | A-06 and A-07 records | On `main` | 2 |
| `7d2b6a3…` | civita-documentation | A-06 review, upload of the OpenAlex archive | Exists only on branch `incoming/openalex-search-record`, not on `main` | 2, with a retention risk (O-4) |
| `2eee6fa` | civita-project-management | A-07 audit, governing sources | Exists | 2 |
| `1d96d2e…` | civita-documentation | Build records (source commit) | On `main`; matches the publication commit `3018b38` | 2 |

### 4.4 Relative links and LaTeX paths

| Reference type | Count | Result | Class |
| --- | --- | --- | --- |
| Relative Markdown links (README files, audit and review records, archive READMEs) | 54 | All targets exist | 1 |
| `\input`, `\include`, `\includegraphics` in active LaTeX | 63 | 59 resolve directly; `figs/database_hierarchy.tex` inputs `database_hierarchy_icons.tex` relative to `figs/`, where it is compiled; three `\InputIfFileExists{provenance/build_identity}` refer to the untracked file written by `build-identity` at build time, by design | 1 |
| Figures accounted for in the consolidated provenance | 18 | `check` and `verify` pass | 1 |
| Commented `\input{provenance/scientific_provenance}` in `main.tex` | 1 | Target exists and is generated and checked; not printed (approved decision of 2026-12-24) | 1, preserved |

### 4.5 Workflows and generators

| Reference | Result | Class |
| --- | --- | --- |
| `actions/checkout` of `civita-network/civita-schema` and `civita-network/civita-experimental-database-schema` in the five catalog and provenance workflows: pinned refs read from the manifests for the check jobs, `main` for the scheduled synchronization jobs | Repositories exist; the pinned refs come from the manifests and therefore stay immutable; `main` is used only where a proposal from the latest source is intended | 1 |
| `DEFAULT_REPOSITORY`, `EDB_REPOSITORY`, `SCHEMA_REPOSITORY` constants of the four generators, and the repository URLs of `documentation_provenance.py verify` | Point to the correct authoritative repository for each component (geometry and reinforcement: `civita-schema`; schema reference: EDB; vocabularies: both) | 1 |
| Local-checkout paths in the README and manifests (`../civita-schema`, `../civita-experimental-database-schema`) | Sibling-checkout convention of the CIVITA workspace; consistent everywhere | 1 |
| `sync-geometry-pdfs.yml` (report-only) | Consistent with the README description | 1 |

### 4.6 Repository names in prose

The active manuscript names its sources descriptively ("CIVITA common specifications repository" for `civita-schema`, "CIVITA Experimental Database Schema repository" for `civita-experimental-database-schema`). Both are correct under CIVITA-ADR-0006. Labels such as `sec:civita-validation` and annotation names such as `x-civita-test-standards` are identifiers, not repository references. No reference to a non-existent, renamed or retired repository was found.

### 4.7 Incoming references from downstream consumers

| Consumer | Documentation path loaded | Result |
| --- | --- | --- |
| `civita-browser` (`civita-browser.html`) and its copy in `civita-website/public/civita-browser/` | `civita-documentation@main:figs/database_hierarchy.png` | Exists; unchanged by this work |
| `civita-website` (`scripts/sync-working-group.mjs`, `src/data/working-group.json`) | `civita-documentation@main:working_group.tex` | Exists; unchanged by this work |

### 4.8 References outside the scope of A-09

- External URLs that are not CIVITA repositories (standards publishers in `vocabularies/bar_designations.tex` and `vocabularies/geometry_standards.tex`, reproduced from the pinned `civita-schema` libraries; OpenAlex in the archived bibliometric record) are source-owned or preserved byte for byte. They were not changed and their resolvability was not assessed here.
- DOIs of `references.bib` and the A-06 citation records are governed by A-06.
- Synthetic test URLs (`example.invalid`, `example.org`) are intentional fixtures.

## 5. Identified problems and corrections

### 5.1 Corrected

| ID | Location | Problem | Class | Correction |
| --- | --- | --- | --- | --- |
| P-1 | `parametrization-libraries/README.md`, line 3 | Stated that the manual figure copies in `figs/reinforcements/` "use schema revision 33f0303" and that the Reinforcement Library "maintains the four longitudinal bar layer figures". The folder now holds the seven reference figures declared by the library; the three `stirrup_set` and `crosstie_set` figures do not exist at `33f0303`. All seven are byte-identical to `civita-schema@92e94f0`, the revision recorded in `reinforcements/catalog_manifest.json`; the four longitudinal bar layer figures are also identical at `33f0303`. | 4 | The sentence now names the seven figures at the pinned revision `92e94f0`, links to the manifest that records it, and keeps `33f0303` as the historical revision from which the four longitudinal bar layer figures were first copied. No mutable `main` reference replaced a pin. |
| P-2 | `README.md`, Bibliography | "before the first `\end{document}` of `main.tex`" assumed the inactive legacy material after it (A-10). | 3 | Now "immediately before the `\end{document}` of `main.tex`"; a short "Archived legacy material" section links to the A-10 archive. |
| P-3 | `main.tex`, after line 202 | 18 `\includegraphics` paths, 59 labels defined nowhere else, and 20 `\ref`s in inactive text, including the non-existent `figs/geometries/double_notched_prism.pdf`. | 3 | Resolved by A-10: the text was moved unchanged to `archive/legacy-main-tex-inactive-material/`. Its references are historical and are not maintained (class 2 within the archive). No active label or reference depended on them; the generators already ignore `archive/`. |

No regression test asserted the corrected wording. The new `tests/test_legacy_archive.py` (A-10) guards against new text after `\end{document}`.

### 5.2 Retained unchanged

- All authoritative source pins (`civita-schema@92e94f0`, `civita-experimental-database-schema@ba9d3f7` and `@4be59a0`), the manifests, `documentation_provenance.json` and `provenance/declarations.json`. `check` and `verify --run-component-checks` pass before and after the change, and the consolidated record did not need to be regenerated.
- Historical commit and workflow-run references in the A-06 and A-07 records and the archive READMEs.
- `blob/main` links in the archived former manual entries (`archive/manual-*-entries/`): archived text, preserved as written.

### 5.3 Observations recorded without change

| ID | Observation | Class | Reason for no change |
| --- | --- | --- | --- |
| O-1 | `CLAUDE.md` and `AGENTS.md` cite the policy as "v1.2, CIVITA-ADR-0009"; the current policy is v1.3 (CIVITA-ADR-0014). The path `civita-project-management/AGENT_DEVELOPMENT_POLICY.md` is correct, and the files direct agents to the current policy. | 3 | The same wording is used in the instruction files of other CIVITA repositories (for example `civita`). Changing one repository would make them inconsistent; a coordinated update is proposed (D-1). |
| O-2 | `parametrization-libraries/README.md`, below line 3, describes a folder of JSON library files and the paths `libraries/`, `vocab/`, `validation_schemas/`, `templates/`, `webform/`, `tools/validation/` and `examples/`. The folder contains only the README; none of these paths exist in `civita-documentation`; `civita-schema` has `libraries/` and the EDB repository `tools/validation/`, but the others exist nowhere. The text mentions `devices_and_supports_library.json`, `test_setup_library.json` and others that the current architecture does not define. | 5 | The intended targets are not unambiguous: the text predates the repository split and describes planned or superseded structures. Rewriting it would restate scientific organization (libraries and vocabularies), so it needs a decision (D-2). |
| O-3 | The Appendix C schema annotations `x-civita-geometry-library`, `x-civita-geometry-standards` and `x-civita-reinforcement-library` point to `raw.githubusercontent.com/…/civita-schema/main/…`, a mutable reference, inside schemas pinned at `ba9d3f7`. The documentation itself uses the pinned `civita-schema@92e94f0` for these libraries. | 5 | These values are reproduced from the authoritative schemas and belong to `civita-experimental-database-schema`; whether cross-repository annotations should be pinned is an architectural question for that repository (D-3). |
| O-4 | The A-06 review cites `7d2b6a3…`, which is reachable only from branch `incoming/openalex-search-record`. The archive it uploaded is preserved on `main`, and the status report says the branch "can be deleted by the project leader". | 2 | After deletion of the branch the commit link may stop resolving. Keep a tag or the branch, or accept the loss (D-4). |
| O-5 | The `$id` values of the experimental schemas (`https://civita.network/schemas/experimental/<entity>.schema.json`, recorded in `schemas/catalog_manifest.json`) return HTTP 404. | 5 | JSON Schema `$id` values are identifiers, not required to resolve; they belong to the EDB schemas. Whether they should be served is an architectural decision (D-3). |
| O-6 | Five figures in `figs/` are referenced only by the archived legacy text (see A-10 report). | 3 | Not deleted: avoids unrelated cleanup; retention is decision D-5 of A-10. |
| O-7 | LaTeX by-products (`main.aux`, `main.log`, `main.out`, `main.toc`, `main.synctex.gz`, `main.synctex(busy)`) are tracked although they are excluded from the source tree digest. | — | Not a reference problem; outside scope. Recorded for a possible separate cleanup decision. |

## 6. Outstanding decisions

| ID | Decision | Owner |
| --- | --- | --- |
| D-1 | Update the policy version in the `CLAUDE.md` and `AGENTS.md` of all CIVITA repositories together (v1.3, CIVITA-ADR-0014), or state the version only in the project-management repository. | Project leader |
| D-2 | Retire, relocate or rewrite the body of `parametrization-libraries/README.md` against the current libraries of `civita-schema` and the approved architecture. | Project leader (scientific content) |
| D-3 | Whether the cross-repository library annotations of the EDB schemas should reference pinned revisions, and whether the schema `$id` URIs should be served at `civita.network`. | Project leader, `civita-experimental-database-schema` |
| D-4 | Retain `incoming/openalex-search-record` or tag `7d2b6a3` before deleting the branch. | Project leader |

## 7. Verification

See the A-10 report, Section 6, for the joint verification of the change (tests, provenance, compilation, PDF comparison and workflows).

## 8. Closure

A-09 is **not closed**. The implementation is submitted for independent review and for acceptance by the project leader, who decides on closure and on D-1 to D-4.

## Project-leader decisions (2026-12-24)

**D-1: Option A approved.** Use version-independent references to the authoritative `civita-project-management/AGENT_DEVELOPMENT_POLICY.md` in applicable CIVITA repository agent instruction files (`CLAUDE.md`, `AGENTS.md`). Coordinate the update across repositories; preserve historical policy citations in audit records. Implementation pending. A-09 and A-10 remain open until formal closure approval.

**D-2: Option A approved (2026-12-24).** Replace `parametrization-libraries/README.md` with concise navigation to the authoritative geometry and reinforcement libraries in `civita-schema` and their documentation catalogs. Do not duplicate scientific definitions or introduce unapproved planned libraries. Preserve the previous README through Git history. Implementation pending; A-09 and A-10 remain open.

**D-3.1 and D-3.2: Option C approved for both (2026-12-24).** Mutable cross-repository library annotations are permitted during pre-release development; formal releases must identify immutable resource versions. Reproducible validation activities and published datasets must record exact revisions of participating scientific resources even before release. Retain canonical JSON Schema `$id` identifiers during development and establish a schema publication mechanism at those canonical URLs before first release. Implementation transferred to Workstream 01 (Experimental Database), with `civita-experimental-database-schema` as schema owner. Implementation is not a prerequisite for A-09 closure. A-09 and A-10 remain open pending formal approval.

**D-4: Option A approved (2026-12-24).** Preserve the original OpenAlex upload commit `7d2b6a3` using a permanent archival Git tag (`archive/openalex-search-record-original`), verify that the tag resolves to the exact original commit and that the search record is preserved on `main`, then remove the obsolete incoming branch. The archival tag is not a formal release or scientific resource version. Implementation pending; A-09 and A-10 remain open.

## Implementation of the approved decisions (2026-12-24)

Full evidence: [A-09/A-10 decision implementation report](../A-09-A-10/A-09-A-10_decision_implementation_report.md).

| ID | Status | Evidence |
| --- | --- | --- |
| D-1 | **Implemented and published.** 25 instruction files in 13 repositories now refer to the current policy at `https://github.com/civita-network/civita-project-management/blob/main/AGENT_DEVELOPMENT_POLICY.md` without a version; `civita-schema`, `civita-infrastructure` and `civita-contributions` were already compliant; `civita-browser` has no policy reference. Historical citations preserved. | Report, Section 4; documentation commit [`2b95006`](https://github.com/civita-network/civita-documentation/commit/2b95006dd211f05a4e7854835abb9e8388a28f2f) |
| D-2 | **Implemented and published.** `parametrization-libraries/README.md` is a navigation page to the authoritative Geometry and Reinforcement Libraries in `civita-schema`, Appendix A, the Reinforcement Library Catalog and the catalog manifests. The previous text remains in Git history. Resolves O-2. | Report, Section 5; [`4d3a80d`](https://github.com/civita-network/civita-documentation/commit/4d3a80de8cb5daeef285c79b919bfad56ebb6c6d) |
| D-3 | **Transferred** to Workstream 01 (Experimental Database), owner `civita-experimental-database-schema`; approved, implementation pending; not a prerequisite for closing A-09. O-3 and O-5 are tracked there. | Report, Section 6 |
| D-4 | **Approved, deferred: blocked by the execution environment.** `7d2b6a3` = `7d2b6a39c74419441225bc9787bec64fedd64cff`, the only commit of `incoming/openalex-search-record` not on `main`; its ZIP is the same Git blob (`791ad51…`) as `bibliometrics/concrete_modeling_search_record.zip` on `main`; no tag existed. The intended tag `archive/openalex-search-record-original` was created and verified locally, but the cloud environment's GitHub proxy refuses tag writes (`git push` and REST API, HTTP 403). By project-leader direction (2026-12-24) D-4 is deferred until normal tag-write access is available, the branch is retained unchanged, and no circumvention is attempted. O-4 remains open. Remaining commands: report, Section 7. | Report, Section 7 |

Publication: PDFs regenerated at [`a431483`](https://github.com/civita-network/civita-documentation/commit/a43148335a4717a1b98c2755a23dd3124f3ab4b8) by run [51592095078](https://github.com/civita-network/civita-documentation/actions/runs/51592095078); typeset content unchanged. A-09 is **not closed**: the deferred D-4 operation remains, and closure requires independent review and the project leader's decision.

## Formal closure of A-09 and A-10 (2026-12-24)

**Formal closure approved by the project leader on 2026-12-24 following independent review. A-09 and A-10 are closed.** D-1, D-2, D-5, D-5.1, D-5.2 and D-6 are implemented and accepted; D-7 and D-8 maintenance is accepted. D-3 remains assigned to Workstream 01 and is not closed by this decision. D-4 remains an approved, outstanding deferred follow-up owned by Workstream 06: retain `incoming/openalex-search-record` unchanged until normal tag-write access is available, publish and verify `archive/openalex-search-record-original` at `7d2b6a39c74419441225bc9787bec64fedd64cff`, verify preservation on main, then remove the branch under the existing approved procedure. No tag or branch operation is performed by this closure. Overleaf synchronization behavior remains to be observed at the next normal pull; compilation and Git tracking were verified. Independent review verified Git object identity, scoped repository changes and successful CI; local test counts and PDF rendering comparisons were reported by the implementing agent, not independently rerun. This closes the two audit findings only, not the Documentation workstream or a formal scientific release.
