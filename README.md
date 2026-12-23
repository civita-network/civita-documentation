# CIVITA Scientific Documentation

This repository contains the [CIVITA manual](main.pdf), its [LaTeX source](main.tex), and [parametrization reference material](parametrization-libraries/).

## Experimental Database hierarchy figure

The authoritative entity definitions and relationships are maintained in
[`database_hierarchy.json`](https://github.com/civita-network/civita-experimental-database-schema/blob/main/database_hierarchy.json).
The figure uses a standalone LaTeX/TikZ source generated from the JSON, in the
same general workflow as the CIVITA scientific library figures. The diagram
retains the original illustrated style with scalable TikZ icons defined in
`figs/database_hierarchy_icons.tex`. Its current
schema baseline is [`4be59a0`](https://github.com/civita-network/civita-experimental-database-schema/blob/4be59a0d7f2aee960867d50a806676590eef8ea8/database_hierarchy.json).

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
its existing path. The earlier `database_hierarchy.pptx` is retained as a
historical artifact; it is no longer the figure source.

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

## Experimental Database schema reference (Appendix C)

Appendix C is generated from the authoritative
[Experimental Database specifications](https://github.com/civita-network/civita-experimental-database-schema):
`database_hierarchy.json` and the implemented `<entity>.schema.json` record
schemas. Do not edit `schemas/*.tex` by hand: the
[generator](scripts/generate_schema_reference.py) writes one entry per hierarchy
entity, the ordered catalog `schemas/catalog.tex` with the hierarchy overview,
and the provenance manifest `schemas/catalog_manifest.json`, which records the
exact source commit, the hierarchy, schema, and vocabulary checksums, and the
generated file checksums. `Appendix-C.tex` keeps the manually written
introduction and conventions.

The entities and their order come from the hierarchy (parents before children).
An entity with an implemented schema receives a complete field reference,
including nested structures, conditional requirements, external dependencies,
and validation responsibilities. An entity without a schema receives a
hierarchy-only entry and is upgraded automatically when its schema appears.
Unsupported JSON Schema constructs, unknown annotations, legacy or inconsistent
schema files, and missing cross-reference labels stop generation with an error.

Regenerate and test from a clean checkout of the schema repository:

```sh
python3 scripts/generate_schema_reference.py --schema-dir ../civita-experimental-database-schema
python3 scripts/generate_schema_reference.py --schema-dir ../civita-experimental-database-schema --check
CIVITA_EDB_SCHEMA_DIR=../civita-experimental-database-schema python3 -m unittest tests.test_schema_reference -v
```

The [Schema reference workflow](.github/workflows/schema-reference.yml) checks
every relevant push and pull request against the pinned source revision, after
running the source repository's own tests. Every six hours, and on demand, it
regenerates Appendix C from the latest source `main` and opens a pull request
when the inputs have changed. A passing proposal does not imply scientific
approval of a schema change. The former manual entries and their comparison
with the JSON are kept in
[`archive/manual-schema-entries`](archive/manual-schema-entries/README.md).

## License and Copyright

Rights-holder-authorized CIVITA-authored scientific documentation is licensed under [CC BY 4.0](LICENSE). Original build automation uses [MIT](LICENSE-MIT). See [the local license scope](LICENSING.md) for figures, presentations, roster information, and third-party material. Copyright in original software contributions remains with the respective contributors or other applicable rights holders.

See the [CIVITA licensing policy](https://github.com/civita-network/civita/blob/main/LICENSING.md), [authors and attribution](https://github.com/civita-network/civita/blob/main/AUTHORS.md), and [contribution guidelines](https://github.com/civita-network/civita/blob/main/CONTRIBUTING.md).
