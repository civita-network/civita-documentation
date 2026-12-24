# Bibliometric records

This directory holds author-supplied bibliometric search records used by the
manual. They are reproducibility support for the narrative, not CIVITA
scientific specifications.

## OpenAlex search on computational and numerical modeling of concrete

Used by Figure 1.1 (`fig:openalex-concrete-modeling`) and the opening
paragraph of Part I, Chapter 1, Section 1.1. Approved under A-06 decisions
R-4 (Option A, absolute counts) and R-5 (superseding decision of 2026-12-24),
recorded in [`citation-review/A-06_scientific_citation_review.md`](../citation-review/A-06_scientific_citation_review.md).

| Item | Value |
| --- | --- |
| Original archive | [`concrete_modeling_search_record.zip`](concrete_modeling_search_record.zip), SHA-256 `3d98868c1b768373b1a311269858c12e98ecadf879deb48ad9707d7510d1f3ec` |
| Supplied by | The project leader, uploaded to branch `incoming/openalex-search-record` in commit `7d2b6a39c74419441225bc9787bec64fedd64cff` |
| Extracted package | [`concrete_modeling_search_record/`](concrete_modeling_search_record/), unchanged; its own [README](concrete_modeling_search_record/README.md) is the authoritative search record |
| Database | OpenAlex REST API, `/works`, `group_by=publication_year` |
| Search | Title and abstract (`title_and_abstract.search`): concrete or cementitious material terms AND computational or numerical modeling-method terms |
| Document types | `article\|review` (OpenAlex types conference papers as `article`) |
| Years | 1990 to 2025 |
| Retrieval date | 10 December 2026 (America/Chicago) |
| Figure in the manual | `concrete_modeling_search_record/plots/concrete_modeling_publications_per_year.png`, included directly from the package |

Only the absolute counts (`modeling_papers`) and the absolute-count figure are
used in the manual. The package also contains the baseline counts, the share of
all concrete papers, a yearly-increment figure, and a two-panel figure; they
are preserved as part of the original record and are not used.

### Integrity and consistency

The files of the package and the archive are stored byte for byte (see
`.gitattributes`). Check them with:

```sh
cd bibliometrics/concrete_modeling_search_record && sha256sum -c SHA256SUMS.txt
python3 -m unittest tests.test_bibliometric_record -v
```

The test verifies `SHA256SUMS.txt`, that the extracted files are identical to
the archive members, the internal consistency of the CSV (36 consecutive years,
`share_pct` recomputed from the raw counts, totals and yearly increments
reported in the package README), the counts quoted in Section 1.1, and that the
manual includes the archived figure.

On 2026-12-24 the archived plotting script
`plots/plot_publications_per_year.py`, run on the archived CSV with
matplotlib 3.11.2, reproduced the supplied figure with identical pixels. No new
OpenAlex request was made: OpenAlex changes continuously, and the archived
retrieval is the relevant record.

### Limitations

As stated in the package README, the counts are search matches, not a census
of the relevant literature. Search precision and recall were not assessed;
this assessment was withdrawn by the project leader (R-5, superseding
decision), and the limitation is disclosed rather than resolved. The
2014 to 2016 decrease may be an indexing artifact, and abstract coverage is
weaker for older records.

### Rights

The OpenAlex data are released by OpenAlex under CC0. The figures, scripts,
and README of the package were authored by the project leader and retain their
original terms pending confirmation of rights; see [`LICENSING.md`](../LICENSING.md).
