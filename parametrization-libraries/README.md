# CIVITA parametrization libraries

This folder is a navigation page. It holds no library files and no
scientific definitions.

The shared scientific parametrization libraries of CIVITA are maintained in
the CIVITA common specifications repository,
[`civita-network/civita-schema`](https://github.com/civita-network/civita-schema),
which is authoritative for them:

| Library | Authoritative definition | Documentation |
| --- | --- | --- |
| Geometry Library | [`libraries/geometry/geometry_library.json`](https://github.com/civita-network/civita-schema/blob/main/libraries/geometry/geometry_library.json) ([folder](https://github.com/civita-network/civita-schema/tree/main/libraries/geometry)) | Appendix A of the [CIVITA manual](../main.pdf), *CIVITA Geometry Library Catalog* ([`Appendix-A.tex`](../Appendix-A.tex)) |
| Reinforcement Library | [`libraries/reinforcements/reinforcement_library.json`](https://github.com/civita-network/civita-schema/blob/main/libraries/reinforcements/reinforcement_library.json) ([folder](https://github.com/civita-network/civita-schema/tree/main/libraries/reinforcements)) | Appendix B of the [CIVITA manual](../main.pdf), *Reinforcement Library Catalog* ([`Appendix-B.tex`](../Appendix-B.tex), shared source [`Reinforcement-Library-Catalog.tex`](../Reinforcement-Library-Catalog.tex)); also published as the standalone edition [`reinforcement_catalog.pdf`](../reinforcement_catalog.pdf) |

## How the documentation reproduces the libraries

The scientific definitions are maintained only in the authoritative
libraries. This repository reproduces them through controlled generation and
synchronization procedures; it does not restate or edit them by hand:

- The catalog generators ([`scripts/generate_geometry_catalog.py`](../scripts/generate_geometry_catalog.py)
  and [`scripts/generate_reinforcement_catalog.py`](../scripts/generate_reinforcement_catalog.py))
  write the catalog entries from the library JSON at a pinned source revision.
- The reference figures in [`figs/geometries/`](../figs/geometries/) and the
  reviewed reinforcement figure PDFs in [`figs/reinforcements/`](../figs/reinforcements/)
  are synchronized copies of the figures declared by each library.
- The catalog manifests [`geometries/catalog_manifest.json`](../geometries/catalog_manifest.json)
  and [`reinforcements/catalog_manifest.json`](../reinforcements/catalog_manifest.json)
  identify the immutable `civita-schema` source revision and the checksums of
  the library, figures, and generated files used for each catalog. The
  consolidated record [`documentation_provenance.json`](../documentation_provenance.json)
  registers both manifests.
- The catalog workflows check the generated catalogs against the pinned
  revisions and propose regenerated catalogs from the latest `civita-schema`
  `main` for review.

The regeneration commands and workflows are described in the repository
[README](../README.md). In case of a discrepancy, the authoritative library
at the revision recorded in the corresponding manifest governs.

The earlier contents of this README, which described library files,
directories, validation tools, and templates that predate the current
architecture, are superseded and remain available in the Git history.
