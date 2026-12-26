# Unconfined compression: configuration illustration

Approved four-panel configuration illustration of the canonical test type `unconfined_compression`, adopted under CIVITA-ADR-EDB-0015 (decision UC-13, 2026-12-26). It is used in the CIVITA manual (Appendix D, Experimental Test Types Catalog, entry "Unconfined Compression", `test-types/unconfined_compression.tex`, Figure `fig:test-unconfined-compression-configuration`) and shown in the CIVITA Browser with the Test Types vocabulary.

The illustration is **illustrative, not normative**. It shows a representative unreinforced cylinder (Geometry Library `GLOB-GEO0003`) loaded along its local `z` axis, that is, the mandatory parameter `compression_axis = z`. Neither the cylinder geometry, the platen dimensions, the measurement arrangement nor the loading mode is prescribed by the test definition. F and R are nominal actions, not force measurements; the circumferential gauge is a measurement instrument, not a confining ring. The authoritative definition is the `unconfined_compression` entry of [`test_types.json`](https://github.com/civita-network/civita-experimental-database-schema/blob/main/concrete-experimental-database-vocab/test_types.json) and `$defs/test_types/$defs/unconfined_compression` of [`tests.schema.json`](https://github.com/civita-network/civita-experimental-database-schema/blob/main/tests.schema.json).

## Files

| File | Content | SHA-256 |
| --- | --- | --- |
| `configuration.tex` | TikZ source (standalone) | `9c8b250863f9732f31770bc6d68a9a9d4ffa92c8c6624f973f3dd5b89bcdf3b9` |
| `configuration.pdf` | Vector PDF compiled from the source; included in the manual | `0cac5393e2811838925b708ec59ff1f66c4377f8f124e573a7913b7f1abe467f` |
| `configuration.svg` | Vector SVG converted from the same PDF; shown in the Browser | `1961d01cd2b5e08389560f624b01be7c91113d466b42f91fe9f2db0590c14526` |
| `source/civita_geometry_style.tex` | Shared CIVITA geometry figure style, unchanged from civita-schema `92e94f07db167ffa8f2779a42e2611074d9aed20` (Git blob `5bd03f43ed332b6575a8906b1a6acc4666cb551f`) | `e37a9da3a82c7c8c5b90fc5a074a0d56af1624015ce58494deb72859a151b205` |
| `source/civita_test_style_pilot.tex` | Test-role style extension of the pilot; not an authoritative shared CIVITA Test figure standard | `4b6e713672c09124a67e9356bc4831f0e7b371bb5b96a8c8c0cb0703920adff5` |
| `source/LICENSE-upstream-MIT.txt` | MIT license of the reused civita-schema style | `29e070ebd74dae562600ff3cdc0c49f02c4d42f1dbcdbdb0ff6e6c1d1d6eeff9` |
| `source/README.md` | Figure notes of the approved candidate (description, build and inspection record), reproduced unchanged | `b1a238b3570c715635082d07d94664e5639eddd2a237f736526a268831b48034` |

All files are byte-identical to the approved candidate `cusatis_2026_12_26_3_unconfined_compression.zip` (SHA-256 `bc5ebddcf352db6b371e63649fd7f4286eecdc50cc6e8ac2fdfe4f80125fd6cd`). The wording "pilot candidate" in `source/README.md` and in the source comments records the state at approval; the illustration has since been adopted. Do not edit these files without a new scientific approval; a revised illustration is rebuilt from the TikZ source and recorded with its new hashes.

## Attribution and license

The geometry style is reused from [civita-schema](https://github.com/civita-network/civita-schema) under its MIT license (`source/LICENSE-upstream-MIT.txt`). The illustration and its test-role extension were prepared in the CIVITA unconfined compression scientific discussion (Pilot 3, 2026-12-26) and approved by the researcher under UC-13; as a figure, it follows the treatment of figures in [`LICENSING.md`](../../../LICENSING.md).

## Build

From this folder, with a TeX Live installation providing `standalone`, `tikz` and `lmodern`:

```sh
SOURCE_DATE_EPOCH=0 pdflatex -halt-on-error -no-shell-escape -interaction=nonstopmode configuration.tex
pdftocairo -svg configuration.pdf configuration.svg
```

The approved PDF was produced by pdfTeX 1.40.26 and the SVG by pdftocairo 25.03.0; a recompilation with another TeX version is visually identical but not byte-identical, so the committed approved files are retained.
