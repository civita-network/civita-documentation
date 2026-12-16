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

## License and Copyright

Rights-holder-authorized CIVITA-authored scientific documentation is licensed under [CC BY 4.0](LICENSE). Original build automation uses [MIT](LICENSE-MIT). See [the local license scope](LICENSING.md) for figures, presentations, roster information, and third-party material. Copyright in original software contributions remains with the respective contributors or other applicable rights holders.

See the [CIVITA licensing policy](https://github.com/civita-network/civita/blob/main/LICENSING.md), [authors and attribution](https://github.com/civita-network/civita/blob/main/AUTHORS.md), and [contribution guidelines](https://github.com/civita-network/civita/blob/main/CONTRIBUTING.md).
