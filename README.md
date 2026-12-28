# CIVITA Scientific Documentation

This repository contains the [CIVITA manual](main.pdf), its [LaTeX source](main.tex), and [navigation to the authoritative parametrization libraries](parametrization-libraries/README.md).

## Experimental Database hierarchy figure

The authoritative entity definitions and relationships are maintained in
[`database_hierarchy.json`](https://github.com/civita-network/civita-experimental-database-schema/blob/main/database_hierarchy.json).
The figure uses a standalone LaTeX/TikZ source generated from the JSON, in the
same general workflow as the CIVITA scientific library figures. The diagram
retains the original illustrated style with scalable TikZ icons defined in
`figs/database_hierarchy_icons.tex`. Its pinned
schema revision is declared in [`provenance/declarations.json`](provenance/declarations.json)
and verified by the [provenance workflow](.github/workflows/documentation-provenance.yml);
see [Scientific provenance](#scientific-provenance) below.

Regenerate from a local checkout of the current experimental schema repository:

```sh
python3 figs/build_database_hierarchy.py ../civita-experimental-database-schema/database_hierarchy.json
python3 figs/build_database_hierarchy.py ../civita-experimental-database-schema/database_hierarchy.json --check
cd figs
SOURCE_DATE_EPOCH=0 pdflatex -halt-on-error -no-shell-escape database_hierarchy.tex
pdftocairo -svg database_hierarchy.pdf database_hierarchy.svg
pdftocairo -png -singlefile -r 220 database_hierarchy.pdf database_hierarchy
```

The Python generator checks all entity keys, scientific parent-child relationships,
and the universal source association before producing the TikZ source. Changes
to the hierarchy that require a new layout fail explicitly for review. The
manual includes the vector PDF, while the Browser continues to load the PNG at
its existing path. The earlier PowerPoint source of the figure, formerly at
the repository root, is retained as a historical artifact in
[`archive/legacy-main-tex-inactive-material/database_hierarchy.pptx`](archive/legacy-main-tex-inactive-material/database_hierarchy.pptx)
(A-10, decision D-8); it is not authoritative and is no longer the figure
source. After regenerating,
update the declared source commit of the figure in `provenance/declarations.json`
and run `python3 scripts/documentation_provenance.py generate`.

## Test type illustrations

The illustrations of canonical test types follow the CIVITA Test Figure Design
Standard. Their authoritative TikZ sources, PDF and SVG outputs, and SHA-256
checksums are maintained in `test-figures/` of civita-experimental-database-schema.
The manual includes a derived copy of each PDF at `figs/test_types/<test type>.pdf`,
declared as a synchronized figure in `provenance/declarations.json` with its source
revision; the provenance check verifies its checksum against
`test-figures/integrity.json` at that revision. The CIVITA Browser shows the SVG
directly from civita-experimental-database-schema. Each approved test type
is documented by its authored catalog entry in Appendix D (Experimental Test
Types Catalog, `test-types/<test type>.tex`); its machine-readable definition
stays in civita-experimental-database-schema, from which the parameter and
standards tables of the entry are generated.

## Manual organization (CIVITA-ADR-DOC-0001)

Part III, Chapter 8 (Experimental Database: Data Model and Hierarchy,
`Part-III.tex`) has one section per hierarchy entity, labeled
`sec:entity-<entity key>`, in the authoritative order of
`database_hierarchy.json`: the literature source entity followed by its
`children` array. Each section combines authored scientific text with the
generated property reference `schemas/<entity key>.tex`. The appendices are:

| Appendix | Content | Sources |
| --- | --- | --- |
| A | Geometry Library Catalog | `Appendix-A.tex`, `geometries/` (generated) |
| B | Reinforcement Library Catalog | `Appendix-B.tex`, shared source `Reinforcement-Library-Catalog.tex`, `reinforcements/` (generated) |
| C | General Controlled Vocabulary Catalog | `Appendix-C.tex`, `vocabularies/` (generated) |
| D | Experimental Test Types Catalog | `Appendix-D.tex`, `test-types/` (authored entries), `test-type-specifications/` and `vocabularies/test_types.tex` (generated) |
| E | Benchmark Catalog | `Appendix-E.tex`, `benchmarks/` (authored), `benchmark-specifications/` (generated) |
| F | Temporal Parametrization Catalog (CIVITA-ADR-EDB-0021) | `Appendix-F.tex`, `temporal-parametrizations/` (authored illustrations and synthetic examples), `vocabularies/temporal_parametrizations.tex` (generated) |

The former Experimental Database Schema Reference appendix was removed; its
content is in the Chapter 8 entity sections and in Appendix D.

## Geometry Library catalog (Appendix A)

Appendix A is generated from the authoritative
[`geometry_library.json`](https://github.com/civita-network/civita-schema/blob/main/libraries/geometry/geometry_library.json)
in `civita-schema`. Do not edit `geometries/*.tex` by hand: the
[generator](scripts/generate_geometry_catalog.py) writes one entry per geometry
type, ordered by `geometry_type_id`, the ordered catalog
`geometries/catalog.tex` with its geometry count, and the provenance manifest
`geometries/catalog_manifest.json`, which records the exact source commit and
file hashes. `Appendix-A.tex` keeps the manually written introduction. Each
entry uses the companion PDF of the figure declared in
`reference_system.figure.path`, which must be identical to
`figs/geometries/<name>.pdf`.

Regenerate and test from a clean checkout of the schema repository:

```sh
python3 scripts/generate_geometry_catalog.py --schema-dir ../civita-schema
python3 scripts/generate_geometry_catalog.py --schema-dir ../civita-schema --check
CIVITA_SCHEMA_DIR=../civita-schema python3 -m unittest discover -s tests -v
```

The [Geometry catalog workflow](.github/workflows/geometry-catalog.yml) checks
every relevant push and pull request against the pinned source commit. Every six
hours, and on demand, it regenerates the catalog from the latest `civita-schema`
`main`, validates the library with `npm run validate:geometry`, runs the tests,
compiles the manual, and opens a pull request when the inputs have changed.
Generated catalog changes are therefore reviewed before they reach `main`. The
former manual entries and their comparison with the JSON are kept in
[`archive/manual-geometry-entries`](archive/manual-geometry-entries/README.md).

## Experimental Database entity references (Chapter 8) and test type data (Appendix D)

The entity property references of Chapter 8 and the test type data of Appendix D
are generated from the authoritative
[Experimental Database specifications](https://github.com/civita-network/civita-experimental-database-schema):
`database_hierarchy.json`, the implemented `<entity>.schema.json` record
schemas, and `concrete-experimental-database-vocab/test_types.json`. Do not edit
`schemas/*.tex` or `test-type-specifications/*.tex` by hand: the
[generator](scripts/generate_schema_reference.py) writes

- one property reference per hierarchy entity, `schemas/<entity key>.tex`,
  input by the authored entity section `sec:entity-<entity key>` of
  `Part-III.tex`; the hierarchy summary `schemas/catalog.tex`; and the manifest
  `schemas/catalog_manifest.json`, which records the exact source commit, the
  hierarchy, schema, and vocabulary checksums, and the generated file checksums;
- for each approved test type definition of `tests.schema.json`,
  `test-type-specifications/<term>_parameters.tex` and `<term>_standards.tex`,
  input by the authored catalog entry `test-types/<term>.tex`; the overview and
  standards catalogue `test-type-specifications/catalog.tex`; and the manifest
  `test-type-specifications/catalog_manifest.json`.

The entities and their order come from the hierarchy (the literature source
entity followed by its `children` array, which must list every other entity
exactly once). An entity with an implemented schema receives a complete property
reference, including nested properties, conditional requirements, libraries and
controlled vocabularies, type-dependent definitions, and implemented
validation. An entity without a schema receives a hierarchy-only reference and
is upgraded automatically when its schema appears. Type-specific definitions are
summarized in the entity reference and documented in Appendix D. Generation
stops with an error on unsupported JSON Schema constructs, unknown annotations,
legacy or inconsistent schema files, missing cross-reference labels, a missing or
misplaced authored entity section, and Appendix D entries that do not match the
approved definitions (missing or orphan entry, entry not input by
`Appendix-D.tex`, missing label or generated fragment, or an admissible standard
not discussed in the entry).

Regenerate and test from a clean checkout of the schema repository:

```sh
python3 scripts/generate_schema_reference.py --schema-dir ../civita-experimental-database-schema
python3 scripts/generate_schema_reference.py --schema-dir ../civita-experimental-database-schema --check
CIVITA_EDB_SCHEMA_DIR=../civita-experimental-database-schema python3 -m unittest tests.test_schema_reference -v
```

The [Schema reference workflow](.github/workflows/schema-reference.yml) checks
every relevant push and pull request against the pinned source revision, after
running the source repository's own tests. Every six hours, and on demand, it
regenerates the files from the latest source `main` and opens a pull request
when the inputs have changed. A passing proposal does not imply scientific
approval of a schema change. A newly approved test type also requires an
authored catalog entry, without which generation fails. The former manual
entries and their comparison with the JSON are kept in
[`archive/manual-schema-entries`](archive/manual-schema-entries/README.md).

## General controlled vocabulary catalog (Appendix C)

Appendix C is generated from the authoritative controlled vocabularies:
the component-specific vocabularies in
[`concrete-experimental-database-vocab/`](https://github.com/civita-network/civita-experimental-database-schema/tree/main/concrete-experimental-database-vocab)
of `civita-experimental-database-schema` and the global vocabularies under
`libraries/` of `civita-schema`. Do not edit `vocabularies/*.tex` by hand: the
[generator](scripts/generate_vocabulary_catalog.py) writes one entry per
authoritative vocabulary, the catalog `vocabularies/catalog.tex` with the
resource inventory, and the provenance manifest
`vocabularies/catalog_manifest.json`, which records both source commits, the
input checksums, every documented term, and the generated file checksums.
`Appendix-C.tex` keeps the manually written introduction and conventions. A
scientifically complex vocabulary listed in `DEDICATED_CATALOGS` (at present
Test Types and Temporal Parametrizations) is still generated in `vocabularies/`,
but is documented in its own appendix (Appendix D, F or G); Appendix C
records only a reference to it.
The Loading Histories vocabularies (CIVITA-ADR-EDB-0021) have their own
renderers. The Temporal Parametrization renderer documents, for each canonical
parametrization, its definition, formulation, parameters with dimensions and
admissible values, relations, equivalent parameter combinations, incomplete-
information conventions and schema definition, and then inputs the authored
entry `temporal-parametrizations/<term>.tex`. Each authored entry holds a
grayscale pgfplots illustration (filled markers for values that belong to the
curve, open markers for excluded endpoints, no curve across a discontinuity or
an undocumented interval, discrete markers for tabulated values) and a
synthetic JSON example that the Loading Histories validator accepts. The
CIVITA-wide Units Library referenced by `x-civita-units-library` is not yet
documented in Appendix C; that dependency is tracked under Workstream 08.09.
The enriched Conditioning Types vocabulary (CIVITA-ADR-EDB-0016) has its own
renderer, selected by its metadata identifier: it documents the conventions,
each type's criteria, aliases with ambiguity flags, type-specific parameters and
admissible values, typical purposes, applicable conditioning standards and the
conditioning standards catalogue within Appendix C, and stops on any field it
does not recognize.

A vocabulary is documented with its terms only when an implemented entity
schema references it (`x-civita-vocabulary`, or for a global vocabulary a
schema-level annotation or a global library identified by one). The existence
of a JSON file is not sufficient. Every other resource of the vocabulary
directory must be classified in `RESOURCE_CLASSIFICATION` with the decision on
which its status rests (superseded, legacy, retained for review, preliminary);
an unclassified file stops generation for scientific review. Planned
vocabularies of the approved architecture whose files do not exist yet are
listed in `PLANNED_VOCABULARIES` and are never presented as implemented. Empty
authoritative vocabularies are documented without terms. Each vocabulary has
the stable label `vocab:<file stem>`, which the Chapter 8 entity references cite.

Regenerate and test from clean checkouts of both source repositories. The
entity references cite the vocabulary labels, so regenerate them afterwards at
their pinned revision:

```sh
python3 scripts/generate_vocabulary_catalog.py --edb-dir ../civita-experimental-database-schema --schema-dir ../civita-schema
python3 scripts/generate_vocabulary_catalog.py --edb-dir ../civita-experimental-database-schema --schema-dir ../civita-schema --check
python3 scripts/generate_schema_reference.py --schema-dir ../civita-experimental-database-schema
CIVITA_EDB_SCHEMA_DIR=../civita-experimental-database-schema CIVITA_SCHEMA_DIR=../civita-schema python3 -m unittest tests.test_vocabulary_catalog -v
```

The [Vocabulary catalog workflow](.github/workflows/vocabulary-catalog.yml)
checks every relevant push and pull request against the pinned source
revisions, after running the source repositories' own validators and tests,
and verifies that the entity references agree with the vocabulary labels. Every
six hours, and on demand, it regenerates Appendix C from the latest source `main`
branches and opens a pull request when the inputs have changed. A passing
proposal does not imply scientific approval of any term or classification. The
former manual entries and their comparison with the JSON are kept in
[`archive/manual-vocabulary-entries`](archive/manual-vocabulary-entries/README.md).

## Boundary Interface Types Catalog (Appendix G)

BI-T06 (CIVITA-ADR-EDB-0018, decision BI-F12, Option A: infrastructure first)
built the documentation infrastructure of the dedicated Boundary Interface Types
Catalog, and BI-T07 activated it as **Appendix G** (`Appendix-G.tex`, label
`app:boundary-interface-types`) with the first approved type, the `platen`
(PL-D01 to PL-D15) and its adopted illustration. Appendices A to F are not
relettered; Appendix C points to Appendix G without duplicating the vocabulary.
The conventions, directories and entry template are in
[`boundary-interface-types/README.md`](boundary-interface-types/README.md).
Publication is not a formal release (CIVITA-ADR-0004).

- Companion documentation and illustration references in the vocabulary are
  repository-root-relative paths restricted to authorized directories (BI-F13):
  `concrete-experimental-database-vocab/boundary_interface_types/<term>/*.md`
  and exactly `boundary-interface-figures/generated/<term>.svg`. Both
  generators apply the rule of the source validator, read the files without
  following symbolic links or leaving the authorized directory, and require an
  adopted illustration with matching checksums in the figure integrity register.
- Accepted captions use a restricted inline markup (code spans, `**bold**`,
  `<sub>` subscripts), rendered as `\texttt`, `\textbf` and `\textsubscript`;
  any other markup stops generation.

- `scripts/generate_vocabulary_catalog.py` has a closed-format renderer for
  `boundary_interface_types.json` (canonical identifier, definition, scope,
  limitations, aliases with ambiguity, schema pointer, optional companion
  documentation and illustration references). Unknown or inconsistent content
  stops generation. Companion files are hashed into the manifest. An empty
  vocabulary is rendered in Appendix C. A populated vocabulary is routed to the
  dedicated appendix only when it is active, and otherwise stops generation, so
  it is neither omitted nor duplicated.
- `scripts/generate_schema_reference.py` documents each definition of
  `boundary_interfaces.schema.json#/$defs/boundary_interface_types/$defs`.
  It writes `boundary-interface-specifications/` with a manifest that records
  the source commit, the schema, vocabulary and figure-integrity checksums,
  and each definition, fragment and synchronized PDF checksum. It checks the
  correspondence between definitions, vocabulary terms, authored entries and
  adopted illustrations. Conditional consequences that fix a value (`const`,
  `enum`) and the description and property cardinality of nested parameter
  objects are rendered (BI-T07).
- Only illustrations with status `adopted` in
  `boundary-interface-figures/integrity.json` may be copied to
  `figs/boundary_interface_types/`. Candidates are refused by the generator and
  by `scripts/documentation_provenance.py`, which also refuses declarations of
  that directory outside the catalog manifest. The
  [drift report](.github/workflows/sync-boundary-interface-figure-pdfs.yml)
  covers adopted illustrations only.
- Synthetic test content is refused by the generators and is confined to
  `tests/fixtures/synthetic_boundary_interface_catalog.json`. The synthetic
  scenarios run in temporary copies reconstructed to the pre-activation state;
  `ProductionCatalogTests` verify the published catalog:

```sh
CIVITA_EDB_SCHEMA_DIR=../civita-experimental-database-schema CIVITA_SCHEMA_DIR=../civita-schema python3 -m unittest tests.test_boundary_interface_catalog -v
```

## Benchmark Catalog (Appendix E)

Appendix E documents the benchmark definitions of the CIVITA Benchmark Library.
The authoritative, machine-readable definitions are maintained in
[`civita-network/civita-benchmarking`](https://github.com/civita-network/civita-benchmarking),
one JSON file per benchmark variant at `benchmarks/<family id>/<benchmark id>.json`.
The appendix combines authored and generated content:

| Content | Files | Maintained |
| --- | --- | --- |
| Appendix introduction and conventions | [`Appendix-E.tex`](Appendix-E.tex) | manually |
| Scientific description of each family: objectives, geometry, loading, interactions, measurement definitions, required outputs, variant subsections, TikZ/pgfplots figures | `benchmarks/<family id>.tex`, for example [`benchmarks/BCK0001.tex`](benchmarks/BCK0001.tex) | manually, checked against the definitions |
| Catalog overview table and the specification reference tables of each variant | `benchmark-specifications/catalog.tex`, `benchmark-specifications/<benchmark id>.tex` | generated |
| Source commit and checksums of every definition and generated file, and the number of verified statements | [`benchmark-specifications/catalog_manifest.json`](benchmark-specifications/catalog_manifest.json) | generated |

[`scripts/generate_benchmark_catalog.py`](scripts/generate_benchmark_catalog.py)
(Python standard library only) writes the generated files and checks the
authored ones. It refuses fields, symbols, or structures that it cannot render
faithfully, natural boundary conditions, and dangling local references. Its
checks of the authored documentation are deliberately limited to consistency:

- every family of the source has an authored file that `Appendix-E.tex`
  inputs, and every authored family file has a source family; a benchmark
  identifier that the source does not define must not be named outside
  comments (no hypothetical benchmarks);
- each family file defines the label `subsec:<benchmark id>` of every variant
  and inputs its generated specification reference;
- every interaction, boundary condition, loading protocol, and output
  identifier of the variants is named in the family file, and no other local
  identifier is named there;
- every numerical value or setting stated in the authored text is declared next
  to the statement with a line comment
  `%@json <benchmark id> <path> = <JSON value>`, which must equal the
  definition. Paths use object keys, array indices, `key=value` selectors, and
  `*` to map over an array (a missing field maps to `null`).

These checks do not establish scientific correctness, which remains subject to
scientific review. Prose, equations, and figures are authored; when a
definition changes, the generator fails until the family section has been
revised. To regenerate and check:

```sh
python3 scripts/generate_benchmark_catalog.py --benchmarking-dir ../civita-benchmarking
python3 scripts/generate_benchmark_catalog.py --benchmarking-dir ../civita-benchmarking --check
CIVITA_BENCHMARKING_DIR=../civita-benchmarking python3 -m unittest tests.test_benchmark_catalog -v
```

The generator records the commit of the benchmarking checkout and refuses
uncommitted definitions. Benchmark definitions follow the pre-release
versioning policy (CIVITA-ADR-0004): a definition may be corrected before its
formal release without a version change, so the catalog records the Git
revision. The [Benchmark catalog workflow](.github/workflows/benchmark-catalog.yml)
checks every relevant push and pull request against the pinned revision. Daily,
and on demand, it regenerates the catalog from the latest `civita-benchmarking`
`main` and opens a pull request when a definition has changed; it fails instead
when the change contradicts the authored family documentation. A new family is
added by authoring `benchmarks/<family id>.tex` and inputting it in
`Appendix-E.tex` in the order of the family identifiers; a new variant by a
variant subsection in its family file.

## Reinforcement Library Catalog (Appendix B)

The complete definitions of the reinforcement types (`longitudinal_bar_layer`,
`stirrup_set`, `crosstie_set`) are documented in Appendix B, the Reinforcement
Library Catalog, generated from the authoritative
[`reinforcement_library.json`](https://github.com/civita-network/civita-schema/blob/main/libraries/reinforcements/reinforcement_library.json)
in `civita-schema`. Section 6.3 of the manual (Reinforcement Parametrization
Library, `sec:reinforcement-library`) introduces the library and refers to
Appendix B. The same content is also published as a standalone edition,
[`reinforcement_catalog.pdf`](reinforcement_catalog.pdf), a derived publication
without separately maintained content.

- `Appendix-B.tex` is the appendix heading (`app:reinforcement-library`) and
  inputs the shared source;
- `Reinforcement-Library-Catalog.tex` is the single manually written body: the
  introduction and the `\input` of the generated catalog. It uses sections
  only, so that `main.tex` and the standalone driver include it unchanged;
- `reinforcement_catalog.tex` is the standalone driver (title page, contents)
  of `reinforcement_catalog.pdf`;
- `reinforcements/*.tex` and `reinforcements/catalog_manifest.json` are written
  by the [generator](scripts/generate_reinforcement_catalog.py). Do not edit
  them by hand. The manifest records the source commit and the checksums of the
  library, of the figure design standard, of the figure integrity record, of
  every figure and of every generated file;
- `figs/reinforcements/*.pdf` are the reviewed figure PDFs of `civita-schema`,
  each declared in `reference_system.figures` of its entry and checked against
  `libraries/reinforcements/figures/integrity.json`;
- [`catalog-notes/reinforcement_catalog_notes.json`](catalog-notes/reinforcement_catalog_notes.json)
  holds manually written explanations that are not stored in the library (for
  example, how to read the annotations of a figure). The generator prints each
  one in a shaded box headed "Documentation note (not part of the authoritative
  definition)", and refuses notes for unknown entries or figures. Every other
  statement of an entry is reproduced from the library.

Regenerate and test from a clean checkout of the schema repository:

```sh
python3 scripts/generate_reinforcement_catalog.py --schema-dir ../civita-schema
python3 scripts/generate_reinforcement_catalog.py --schema-dir ../civita-schema --check
CIVITA_SCHEMA_DIR=../civita-schema python3 -m unittest tests.test_reinforcement_catalog -v
latexmk -pdf reinforcement_catalog.tex
```

The [Reinforcement catalog workflow](.github/workflows/reinforcement-catalog.yml)
checks every relevant push and pull request against the pinned source commit
(`npm run validate:reinforcement`, `npm run test:reinforcement`, the tests, and
`--check`). Every six hours, and on demand, it regenerates the catalog from the
latest `civita-schema` `main` and opens a pull request when the inputs have
changed. The compile workflow publishes `reinforcement_catalog.pdf` with its
build record together with `main.pdf`.

## Bibliography

The narrative chapters of Parts I to III and VII, and the authored benchmark family
sections of Appendix E (`benchmarks/`) and the authored test type entries of
Appendix D (`test-types/`), cite external peer-reviewed literature
from the authored BibTeX database [`references.bib`](references.bib). The
manual uses `natbib` with numbered, citation-ordered references
(`\bibliographystyle{unsrtnat}`); a single Bibliography follows the
appendices, immediately before the `\end{document}` of `main.tex`. DOIs are printed
as links. Generated content, including the Chapter 8 entity references
(`schemas/`), the generated test type data of Appendix D
(`test-type-specifications/`), and the generated reference tables of Appendix E
(`benchmark-specifications/`), never cites the bibliography.

The bibliography is not a CIVITA scientific specification. CIVITA schemas,
libraries, vocabularies, and decisions are referenced through the consolidated
provenance record, the generated appendices and the generated catalogs; a peer-reviewed publication is
never cited as evidence for an internal CIVITA architectural decision.

Entries follow these conventions:

- stable, lowercase keys ending with the year: up to three author surnames
  (`schwer_2007`, `oberkampf_trucano_hirsch_2004`), otherwise the first
  author and `etal` (`stodden_etal_2016`); a cited key is never renamed;
- metadata copied from the Crossref record of the DOI, with the field
  `verification = {crossref:YYYY-MM-DD}`; corrections to the Crossref record
  are explained in a comment above the entry;
- bare DOIs (`10.xxxx/...`), page ranges with `--`, ASCII only with diacritics
  as LaTeX escapes, and proper names and acronyms in titles protected by braces.

Check the bibliography before and after compilation:

```sh
python3 scripts/validate_bibliography.py
latexmk -pdf main.tex
python3 scripts/validate_bibliography.py --log main.log --blg main.blg --bbl main.bbl
python3 -m unittest tests.test_bibliography -v
```

The validator reports missing or unused keys, duplicate keys, DOIs and
publications, missing required fields, malformed DOIs, non-ASCII text,
unprotected acronyms, citations in generated appendices, stale generated
content, unresolved citations, BibTeX warnings, and a compiled bibliography
that does not match the citations. The
[Bibliography workflow](.github/workflows/bibliography.yml) runs it with a test
compilation on every relevant push and pull request, and the compile workflow
runs both checks before publishing `main.pdf`. Bibliographic consistency does
not establish that a publication supports the statement where it is cited;
citation relevance remains subject to scientific review. The A-06 citation
audit and the open scientific questions are recorded in
[`citation-review/`](citation-review/).

In the consolidated provenance, `references.bib` is registered as authored
(category C) content under `manual_content.bibliography`. It is part of the
source tree digest, and the build record lists it under `bibtex_databases`
from the BibTeX log, because BibTeX, not the LaTeX run, reads it.

## Bibliometric record (Figure 1.1)

Figure 1.1 and the publication counts in Part I, Section 1.1 come from the
archived OpenAlex search record in [`bibliometrics/`](bibliometrics/README.md):
the original archive and its extracted package (README with the exact query and
API requests, annual counts as CSV, query and plotting scripts, figures, and
checksums), preserved byte for byte. The manual includes the package's
absolute-count figure unchanged. Check the record with:

```sh
python3 -m unittest tests.test_bibliometric_record -v
```

The counts are search matches retrieved on 10 December 2026; search precision
and recall were not assessed (A-06, R-5).

## Scientific provenance

The document has one consolidated, machine-readable provenance record,
[`documentation_provenance.json`](documentation_provenance.json), generated by
[`scripts/documentation_provenance.py`](scripts/documentation_provenance.py).
It does not replace the component manifests, which remain authoritative for
their generated components. It registers each of them (path, canonical
checksum, generator and version, pinned source revisions, generated outputs,
and the reproduction command), lists every scientific source repository with
each pinned revision, its consumers, and the checksums of the resources used,
and accounts for every figure included in the compiled documents (`main.pdf`
and the standalone `reinforcement_catalog.pdf`):

| Category | Content | Provenance record |
| --- | --- | --- |
| A, generated | The Chapter 8 entity references; Appendices A, B and C; the generated test type data of Appendix D; the reference tables of Appendix E; the generated data of Appendix G | their `*/catalog_manifest.json` |
| B, synchronized | Geometry reference figures | `geometries/catalog_manifest.json` |
| B, synchronized | Reinforcement reference figures | `reinforcements/catalog_manifest.json` |
| B, generated here | Experimental Database hierarchy figure | `provenance/declarations.json` |
| C, manual | Narrative chapters, appendix and catalog introductions, catalog documentation notes, authored test type entries of Appendix D, benchmark family documentation of Appendix E, manual figures, bibliography | documentation Git revision; the benchmark family documentation is also checked by `scripts/generate_benchmark_catalog.py` (identifiers and declared values) |

[`provenance/declarations.json`](provenance/declarations.json) is the reviewed
input: it registers the components and declares the source repository, commit,
and path of every figure that has no component manifest. Each repository
revision is recorded separately with its consumers; the same repository may be
pinned at different commits by different consumers. A resource used at several
revisions (for example `database_hierarchy.json`, used by the hierarchy figure
and by the Chapter 8 entity references) is compared by checksum, and a difference fails validation as
a scientific/documentation consistency issue unless it is recorded under
`acknowledged_divergences`.

The Scientific Provenance text
([`provenance/scientific_provenance.tex`](provenance/scientific_provenance.tex))
is generated from the manifest and checked on every push. Following the
project-leader editorial decision of 2026-12-24, it is no longer printed in the
manual: its `\input` in `main.tex` is commented out, and the manifest records
the documents that print it (`provenance_text_printed_in`, currently none). The
provenance infrastructure is unchanged. Never edit the text, or Git SHAs in
LaTeX, by hand:

```sh
python3 scripts/documentation_provenance.py generate
python3 scripts/documentation_provenance.py check
python3 scripts/documentation_provenance.py verify --schema-dir ../civita-schema \
  --edb-dir ../civita-experimental-database-schema \
  --repo-dir https://github.com/civita-network/civita-benchmarking=../civita-benchmarking \
  --run-component-checks
python3 -m unittest tests.test_documentation_provenance -v
```

`check` needs no source checkout. `verify` also needs full-history checkouts:
it checks that every pinned commit exists and belongs to `main`, that every
recorded source checksum matches, that the hierarchy TikZ source is the
generator output for its pinned JSON, and that synchronized figures are declared
by their library and match its integrity record; it runs each appendix
generator's `--check` at its pinned revisions and verifies the build record of
each published PDF. The [provenance workflow](.github/workflows/documentation-provenance.yml)
runs it on every relevant push and pull request, the appendix sync jobs
regenerate the consolidated record in their proposals, and the compile workflow
refuses to publish a PDF whose provenance is stale. The former direct push of
geometry PDFs (`sync-geometry-pdfs.yml`) is now report-only, because the
Geometry catalog sync proposes the same figures with their manifest for review.

### Source commit, publication commit, and PDF

The manifest cannot contain the documentation commit that contains it. The
[compile workflow](.github/workflows/compile-documentation.yml) therefore:

1. checks the consolidated provenance;
2. runs `build-identity`, which verifies that the checkout is clean and writes
   the untracked `provenance/build_identity.tex` with the source commit
   (`$GITHUB_SHA`) and the source tree digest;
3. compiles `main.tex` and `reinforcement_catalog.tex`, which record both
   values in their PDF metadata (Keywords);
4. runs `build-record --output <pdf>` for each PDF, which writes
   `main.pdf.build.json` and `reinforcement_catalog.pdf.build.json`: source commit,
   source tree digest, canonical checksum of the provenance manifest,
   scientific revisions, requested TeX Live version, engine banner, PDF
   producer, the LaTeX inputs actually read (from the latexmk recorder file,
   compared with the static inventory), and the PDF checksum;
5. publishes the PDFs and their build records in one `[skip ci]`
   publication commit whose parent is the source commit.

The source commit is named in the PDF metadata, the PDF checksum is only in the
build record, and the publication commit is the commit that adds the build
record. No file contains its own checksum, and the publication commit triggers
no workflow. The source tree digest is the SHA-256 of the `sha256sum`-style
list of every tracked file except the declared PDFs and build records,
`provenance/build_identity.tex`, and LaTeX by-products, so it is the same for
the source commit and its publication commit. It can be recomputed without
Python from a checkout of the source commit:

```sh
git ls-files -z | grep -zvE '(^(main|reinforcement_catalog)\.pdf$|^(main|reinforcement_catalog)\.pdf\.build\.json$|^provenance/build_identity\.tex$|\.(aux|log|out|toc|lof|lot|fls|fdb_latexmk|synctex\.gz|bbl|blg|bcf|run\.xml|nav|snm|vrb)$|\.synctex\(busy\)$)' \
  | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum
```

A copy compiled elsewhere (for
example on Overleaf) states that its source revision is not recorded.

Scientific content is reproducible from the recorded revisions. The PDF is not
guaranteed to be byte-for-byte reproducible: it embeds the build date
(`\today`) and PDF metadata, and its bytes depend on the TeX Live version. For
example, the committed hierarchy figure was produced by pdfTeX 1.40.26, and
recompiling its TikZ source with pdfTeX 1.40.25 yields a visually identical
PDF with different bytes. Complete provenance does not establish scientific
correctness, scientific approval, or formal release.

## Archived legacy material

`main.tex` ends at its only `\end{document}`. The inactive legacy text that
formerly followed it (never typeset), the eight figures that only it
referenced, the 18 historical assets (15 PNG figures and three PowerPoint
sources) formerly kept in the legacy subfolders of `parametrization-libraries/`,
and the historical PowerPoint source of the database hierarchy figure
(formerly at the repository root) are preserved
byte for byte, with their source commits and checksums, in
[`archive/legacy-main-tex-inactive-material`](archive/legacy-main-tex-inactive-material/README.md).
They are historical and not authoritative; do not restore them into the
manuscript or the active repository (A-10, decisions D-5, D-5.1, D-5.2, D-6
and D-8).

## License and Copyright

Rights-holder-authorized CIVITA-authored scientific documentation is licensed under [CC BY 4.0](LICENSE). Original build automation uses [MIT](LICENSE-MIT). See [the local license scope](LICENSING.md) for figures, presentations, roster information, and third-party material. Copyright in original software contributions remains with the respective contributors or other applicable rights holders.

See the [CIVITA licensing policy](https://github.com/civita-network/civita/blob/main/LICENSING.md), [authors and attribution](https://github.com/civita-network/civita/blob/main/AUTHORS.md), and [contribution guidelines](https://github.com/civita-network/civita/blob/main/CONTRIBUTING.md).
