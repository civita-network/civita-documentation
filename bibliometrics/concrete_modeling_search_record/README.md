# Search record: publications on computational/numerical modeling of concrete

This package documents the bibliometric search behind the figures, so that anyone can check or rerun it.

## 1. What was measured

The number of publications per year, 1990–2025, on computational or numerical modeling of concrete and cement-based materials. The same count is also given as a share of all concrete-related publications in the same database.

## 2. Data source

| Item | Value |
|---|---|
| Database | OpenAlex (https://openalex.org) |
| Access method | OpenAlex REST API, `/works` endpoint, `group_by=publication_year` |
| Retrieval date | 10 December 2026 (America/Chicago time) |
| Run by | The author, on their own computer (Windows, Python 3.14.3), using `concrete_modeling_trend.py` from this package |
| Database citation | Priem, J., Piwowar, H., & Orr, R. (2022). OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv:2205.01833. |

OpenAlex changes continuously, so a rerun will give slightly different counts. Always quote the retrieval date with the numbers.

## 3. Search strategy

**Fields searched:** title and abstract (`title_and_abstract.search` filter). OpenAlex applies stemming, so for example "model" also matches "models" and "modeling".

**Material block (M):**
```
(concrete OR "reinforced concrete" OR cementitious OR "cement paste" OR mortar OR UHPC)
```

**Method block (C):**
```
("finite element" OR "numerical model" OR "numerical simulation" OR "computational model"
 OR "discrete element" OR "lattice model" OR "mesoscale model" OR "multiscale model"
 OR peridynamics OR "phase field" OR "molecular dynamics" OR "damage model"
 OR "constitutive model")
```

**Topic query:** `M AND C`
**Baseline query (for normalization):** `M` alone

**Filters applied to both queries:**
- Document type: `article|review`. In OpenAlex, conference papers are typed as `article`, so they are included.
- Publication years: 1990–2025. 2026 is left out because it was incomplete at retrieval.

**Exact API requests** (replace `YOUR_EMAIL`):

Topic:
```
https://api.openalex.org/works?filter=title_and_abstract.search%3A%28concrete+OR+%22reinforced+concrete%22+OR+cementitious+OR+%22cement+paste%22+OR+mortar+OR+UHPC%29+AND+%28%22finite+element%22+OR+%22numerical+model%22+OR+%22numerical+simulation%22+OR+%22computational+model%22+OR+%22discrete+element%22+OR+%22lattice+model%22+OR+%22mesoscale+model%22+OR+%22multiscale+model%22+OR+peridynamics+OR+%22phase+field%22+OR+%22molecular+dynamics%22+OR+%22damage+model%22+OR+%22constitutive+model%22%29%2Ctype%3Aarticle%7Creview%2Cpublication_year%3A1990-2025&group_by=publication_year&mailto=YOUR_EMAIL
```

Baseline:
```
https://api.openalex.org/works?filter=title_and_abstract.search%3A%28concrete+OR+%22reinforced+concrete%22+OR+cementitious+OR+%22cement+paste%22+OR+mortar+OR+UHPC%29%2Ctype%3Aarticle%7Creview%2Cpublication_year%3A1990-2025&group_by=publication_year&mailto=YOUR_EMAIL
```

## 4. Derived quantities

- `share_pct` = 100 × modeling_papers / all_concrete_papers, for each year
- Yearly increment = modeling_papers(year N) − modeling_papers(year N−1), for 1991–2025

## 5. Key results (retrieved 10 Dec 2026)

| Quantity | Value |
|---|---|
| Modeling papers, 1990–2025 total | 65,568 |
| All concrete papers, 1990–2025 total | 763,029 |
| Overall share | 8.6% |
| Modeling papers, 1990 / 2025 | 164 / 6,759 |
| Share, 1990 / 2025 | 4.2% / 11.2% |
| Modeling papers, 2016–2025 | 39,245 (about 60% of the total) |
| Largest yearly increments | +1,167 (2025), +861 (2024), +673 (2021) |
| Years with a decrease | 2009 (−9), 2012 (−46), 2014 (−91), 2015 (−302), 2016 (−56) |

The full year-by-year data is in `concrete_modeling_counts.csv`.

## 6. Checks done on the numbers

- The CSV has all 36 years (1990–2025), with no gaps.
- `share_pct` recomputed from the raw counts matches the file (maximum difference about 1e-15).
- The yearly increments sum to 6,595, which equals 6,759 − 164.
- The plotting scripts read the CSV directly; no values were typed by hand. Every number written on the figures matches the CSV.

## 7. Validation status and known limitations

- **Precision has not been checked.** No random sample of retrieved records has been screened by hand. Some records will be off topic (for example "concrete" in its everyday sense, or papers that mention a method only in passing).
- **Recall has not been checked.** Papers that use only terms outside the query (for example "FEM" or "mesoscale simulation") are missed.
- **The 2014–2016 dip** may be an OpenAlex indexing artifact rather than a real drop. It has not been cross-checked in Scopus or Web of Science.
- **The 2025 jump in total concrete papers** (+20%) may partly reflect OpenAlex adding new sources. The share series is less affected by this than the raw counts.
- **Abstract coverage** in OpenAlex is weaker for older records, which may make early-year counts lower than they should be.

## 8. History of the script

The first version included the document type `proceedings-article`, which OpenAlex does not use, and the API returned HTTP 400 (no data). That type was removed. The CSV in this package comes from the corrected version included here.

## 9. How to reproduce

```
python -m pip install requests pandas matplotlib
python concrete_modeling_trend.py --email you@example.edu
```

This writes `concrete_modeling_counts.csv` (it overwrites the archived copy, so run it in a separate folder to compare). To redraw the figures from the archived CSV, run the scripts in `plots/` from the package's top folder:

```
python plots/plot_publications_per_year.py
python plots/plot_yearly_increments.py
python plots/plot_two_panel.py
```

## 10. Package contents

| File | What it is |
|---|---|
| `README.md` | This record |
| `concrete_modeling_trend.py` | Script that queried OpenAlex and wrote the CSV |
| `concrete_modeling_counts.csv` | Data as retrieved on 10 Dec 2026 |
| `plots/plot_publications_per_year.py` | Script for the publications-per-year figure |
| `plots/plot_yearly_increments.py` | Script for the yearly-increment figure |
| `plots/plot_two_panel.py` | Script for the two-panel figure (counts and share) |
| `plots/*.png` | The figures, 300 dpi |
| `SHA256SUMS.txt` | Checksums, to confirm no file has been changed |

To check the files on Windows PowerShell: `Get-FileHash <file> -Algorithm SHA256`. On Mac or Linux: `sha256sum -c SHA256SUMS.txt`.
