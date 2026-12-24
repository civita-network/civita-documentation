# A-06 scientific citation review: items requiring project-leader judgment

| Field | Value |
| --- | --- |
| Audit finding | A-06, insufficient scientific literature citations |
| Date | 2026-12-24 |
| Prepared for | CIVITA project leader |
| Basis | [Citation audit](A-06_citation_audit.md) of the active Parts I to III |
| Status | Project-leader decision review of R-1 to R-13 completed (commit `ab7a85c`). Approved editorial decisions implemented in the consolidated editorial revision (2026-12-24); see [Implementation status](#implementation-status). OT-A06-1 implemented (2026-12-24): the archived OpenAlex search record is integrated and Figure 1.1 replaced; see [OT-A06-1](#outstanding-task-ot-a06-1-openalex-figure-replacement-and-archived-source-integration). A-06 formally closed by project-leader approval on 2026-12-24; see final closure record. |

The initial implementation added 18 verified references at 11 locations
without changing the scientific meaning of any sentence; only `\cite` commands
were inserted. Each item below gives the issue, the evidence found, the
proposed resolution, and the project-leader decision. The proposed wording in
each item was a suggestion for review; the approved wording is the text of the
project-leader decision, and its implementation is recorded under
[Implementation status](#implementation-status).

## Substantive statements (scientific judgment required)

### R-1. Limited adoption of computational concrete models in practice

*Location.* Part I, Ch. 1, Sec. 1.1, para. 1 ("have achieved only limited
adoption in engineering practice") and para. 2 ("not been matched by a
comparable increase in practical confidence, standardization, or routine use in
engineering design").

*Issue.* These are the central premises of the Grand Challenge. No
peer-reviewed study quantifying the adoption of computational concrete models
in engineering practice was identified, and the citations [1–5] after "several
decades of research" document the research history only, not limited adoption.

*Proposed resolution.* Either supply evidence (for example a survey of design
practice or code provisions for nonlinear analysis), or state the premise as
the assessment of the Working Group, for example: "In the assessment of the
Grand Challenge Working Group, computational models for concrete have not yet
achieved an adoption in engineering practice commensurate with several decades
of research." The argument keeps its force while its status becomes explicit.

**Project-leader decision: Approved (Option A).** Adopt both revisions below, retaining the existing five citations after the research-history clause, not as evidence of adoption rates.

- Opening sentence: Despite several decades of research, advanced computational models capable of describing the nonlinear behavior, progressive damage, and failure of concrete have achieved only limited adoption in routine engineering practice.
- Second paragraph: However, this growth in scientific activity has not been accompanied by a comparable increase in the routine engineering application of advanced computational models for predicting concrete damage and failure.

*Implementation (2026-12-24).* Both approved sentences implemented in Part I, Sec. 1.1. The retention of the five citations was superseded by R-8 (Option C); the citations were removed.

### R-2. Incremental model development without rigorous validation

*Location.* Part I, Ch. 1, Sec. 1.1, para. 2, sentences 2 and 3.

*Issue.* "Many of these efforts remain incremental and are often not
accompanied by rigorous validation, transparent comparison against experimental
evidence, or systematic benchmarking" is a claim about the prevalence of a
practice (Category D). No systematic review of validation practice in
concrete modeling was identified. The preceding statement on the resources
invested is unquantified.

*Proposed resolution.* Retain if supported by a systematic review known to the
project leader; otherwise qualify, for example: "Yet many of these efforts are
reported without systematic validation against independent experimental
evidence or comparison with competing approaches, which limits the
cumulative assessment of their predictive capability."

**Project-leader decision: Approved (Option B).** Replace the two sentences addressed by R-2 with:

> Significant intellectual and financial resources continue to be invested in the development of new models, refinements of existing formulations, and increasingly complex numerical implementations. Yet, many of these developments are reported without systematic validation against independent experimental evidence or quantitative benchmarking against competing approaches, limiting the cumulative assessment of their predictive capabilities.

The prevalence assertion remains a qualitative scientific assessment without an identified systematic survey.

*Implementation (2026-12-24).* Implemented as approved in Part I, Sec. 1.1, para. 2. The statements are a qualitative scientific assessment, not the conclusion of a quantitative literature survey.

### R-3. "Lack of a broadly accepted framework" for model assessment

*Location.* Part I, Ch. 1, Sec. 1.1, para. 3, sentence 1.

*Issue.* General verification and validation frameworks for computational
mechanics exist and are now cited elsewhere in the manual: Oberkampf, Trucano
and Hirsch (2004) and the ASME guide for computational solid mechanics
summarized by Schwer (2007). Read literally, the sentence could be contested.
The defensible gap is the absence of a concrete-specific, community-accepted
framework with curated experimental data, standardized protocols, and
comparative assessments.

*Proposed resolution.* "The central problem is the lack of a broadly accepted,
concrete-specific framework, building on general verification and validation
methodology (Oberkampf et al. 2004; Schwer 2007), for assessing whether such models are reliable,
predictive, and useful for practical applications."

**Project-leader decision: Approved (Option B).** Replace the sentence addressed by R-3 with:

> The central problem is the lack of a broadly accepted, concrete-specific framework, building upon established verification and validation methodologies [references], for assessing whether computational models are reliable, predictive, and useful for practical engineering applications.

Use existing citation keys `oberkampf_trucano_hirsch_2004` and `schwer_2007` for the established methodologies.

*Implementation (2026-12-24).* Implemented as approved in Part I, Sec. 1.1, para. 3, with `\cite{oberkampf_trucano_hirsch_2004,schwer_2007}` immediately after "methodologies".

### R-4. Publication volume and practical engineering impact

*Location.* Part I, Ch. 1, Sec. 1.1, paras. 1 to 3.

*Issue.* The argument contrasts growth in publication counts with stagnant
practical adoption. Absolute counts of Scopus-indexed publications grow in
nearly every field, partly because the indexed literature itself grows, so the
curve alone does not show disproportionate activity in concrete modeling. No
unrelated bibliometric study was cited to justify the values.

*Proposed resolution.* Either present the data as absolute counts and avoid
implying disproportion ("the number of publications ... has grown
substantially"), or normalize by the total number of Scopus-indexed
engineering publications for the same years once the original data are
available (R-5).

### R-5. Scopus publication-growth figure (Figure 1.1): provenance assessment

| Requirement | Finding |
| --- | --- |
| Original source of the data | Not recorded. `figs/scopus.png` was added in commit `d6d0db5` (2026-11-12, "update chapters on CIVITA") with no data file, script, or description. |
| Database | Scopus, according to the figure title and caption only. |
| Exact search query | Not recorded. The figure title, "Computational modeling of concrete (Scopus)", is not a query and was not used to infer one. |
| Search fields | Not recorded (for example TITLE-ABS-KEY or TITLE). |
| Covered years | Read from the plot: about 1975 to 2025. |
| Search or extraction date | Not recorded. If extracted during 2025, the last point may be a partial year; if early 2026, the 2025 value may still be incomplete because of indexing delays. |
| Document types included | Not recorded. |
| Plotted values versus stated counts | Consistent to the precision of a visual reading, with one imprecision: the plot shows about 1,400 to 1,500 publications around 2000 and reaches about 2,000 only around 2003, while the text states "about 1,500–2,000 papers per year around 2000". The other statements agree with the curve: a few hundred per year in the late 1970s and early 1980s; about 6,900 to 7,700 in 2012 to 2015 ("roughly 7,000–8,000"); about 20,800 at the last point ("more than 20,000"). |
| Independent reproducibility | Not possible from the repository. |
| A-04 provenance declaration | Category manual. The declaration basis now states that the bibliometric provenance is unresolved under A-06 and lists the missing information; the consolidated manifest was regenerated with the documented workflow. |
| Rights | `LICENSING.md` already records `figs/scopus.png` as retaining its original terms pending confirmation of rights. |

*Proposed resolution.* The figure and its narrative were preserved unchanged.
Author-supplied information is required: the exact Scopus query string and
fields, document-type and subject-area filters, covered years, extraction
date, and the exported yearly counts (CSV). With these, the counts can be
committed with a small plotting script, the declaration can be upgraded, and a
sentence or footnote can state the query and extraction date. Optionally
correct "about 1,500–2,000 papers per year around 2000" to "about 1,500 papers
per year around 2000". The figure label `fig:scopus-concrete-nodeling`
contains a typographical error; it was kept because the provenance
declarations reference it.

**Project-leader decision on R-4 and R-5 (2026-12-24).** R-4 Option A approved: retain absolute publication counts and do not normalize to other disciplines, but use the newly supplied OpenAlex publication-growth figure when validated. R-5 Option B approved: **defer replacement until search precision has been validated**. The candidate OpenAlex figure covers 1990–2025, 65,568 records in articles/conference papers/reviews retrieved December 2026, using a title-and-abstract search for concrete/cementitious terms AND modeling-method terms; its annotation expressly states precision not yet validated. Required before replacing the Scopus figure: preserve the exact machine-readable OpenAlex query and filters, retrieval snapshot/date, year counts, and conduct/document a reproducible relevance/precision assessment using an identified sampling protocol. Until validation, leave the existing figure and manuscript narrative unchanged. Upon approval replace Scopus wording, source/caption and label with OpenAlex-appropriate wording, and update provenance and rights records. User supplied the candidate graphic in conversation; no GitHub figure replacement authorized before validation.

*Implementation (2026-12-24).* No change. The Scopus figure `figs/scopus.png`, its numerical discussion, caption, and label `fig:scopus-concrete-nodeling` are preserved, together with the provenance declaration and the rights qualification in `LICENSING.md`. No normalized counts were introduced, the OpenAlex figure was not recreated, and neither bibliometric dataset is represented as validated. The validation is recorded as [OT-A06-1](#outstanding-task-ot-a06-1-openalex-figure-replacement-and-archived-source-integration).

**Project-leader superseding decision on R-5 (2026-12-24, after receipt of archived OpenAlex search package).** The requirement for further search-precision validation is **withdrawn**. Accept the author-supplied OpenAlex publication-count search as a descriptive bibliometric illustration, based on its documented query, 10 December 2026 retrieval, archived annual counts, plotting scripts and checksums. Replace the legacy Scopus figure and associated obsolete Scopus numerical narrative with the supplied OpenAlex absolute-count figure (1990–2025; 164 in 1990, 6,759 in 2025). Add a **short factual provenance statement in the LaTeX figure caption** identifying the OpenAlex source, title-and-abstract keyword search, document-type scope and retrieval date; avoid claiming precision or recall were validated. The figure embedded image has its own source/limitations note. Do not perform additional precision or recall screening. Preserve author-provided original CSV, scripts, README and checksums as reproducibility support and update figure declarations, licensing and publication provenance. This decision supersedes the prior R-5 Option B validation gate, while preserving R-4 Option A absolute counts. Implementation remains for consolidated A-06 editorial work.

*Implementation of the superseding decision (2026-12-24).* Implemented under [OT-A06-1](#outstanding-task-ot-a06-1-openalex-figure-replacement-and-archived-source-integration): the Scopus figure, its narrative, and label are replaced by the archived OpenAlex absolute-count figure with a caption provenance statement, label `fig:openalex-concrete-modeling`; the original package is preserved in `bibliometrics/`. No precision or recall screening was performed. The earlier implementation note above is superseded.

### R-6. FAIR Guiding Principles: literature-selection exception

*Location.* Part III, Ch. 7, Sec. 7.3, para. 1 ("conceived in accordance with
the FAIR data principles"); also relevant to Part I, Ch. 2, Sec. 2.1, para. 4.

*Issue.* The foundational reference is Wilkinson, M. D., et al. (2016), "The
FAIR Guiding Principles for scientific data management and stewardship",
*Scientific Data* 3, 160018, DOI 10.1038/sdata.2016.18 (metadata verified in
Crossref; 53 authors; peer-reviewed Comment). *Scientific Data* is an
article-processing-charge open-access journal, not Diamond Open Access, so the
reference falls outside the CIVITA literature-selection policy. It was not
added.

*Proposed resolution.* Approve an explicit exception for this foundational
definition, which the manual names directly, or retain the statement without
a citation. If approved, add the entry with key `wilkinson_etal_2016` and cite
it after "FAIR data principles".

**Project-leader decision: R-6 Option A approved (individual exception).** The general CIVITA literature-selection preference remains unchanged: avoid APC-funded open-access journals unless individually approved. Approve the specific citation of Wilkinson et al. (2016), *The FAIR Guiding Principles for scientific data management and stewardship*, *Scientific Data* 3, 160018, DOI `10.1038/sdata.2016.18`, as a foundational peer-reviewed source directly defining the FAIR principles cited in CIVITA. This approval does not create a general exception for *Scientific Data* or other APC-funded journals. Add BibTeX key `wilkinson_etal_2016` and a targeted citation following “FAIR data principles” during consolidated editorial implementation.

*Implementation (2026-12-24).* Entry `wilkinson_etal_2016` added to `references.bib` from the Crossref record of DOI `10.1038/sdata.2016.18` (retrieved 2026-12-24: 53 authors, *Scientific Data* 3(1), article 160018, published 2016-03-15, Springer Science and Business Media LLC). The individually approved exception is documented in a comment above the entry and is not a general approval of APC-funded open-access journals. Cited in Part III, Ch. 7, Sec. 7.3, after "FAIR data principles". The related mention in Part I, Sec. 2.1, para. 4 was not cited, because the decision places the citation in Sec. 7.3 only.

### R-7. Heterogeneous and incomplete reporting of concrete experiments

*Location.* Part III, Ch. 7, Sec. 7.1, para. 2 (heterogeneous terminology,
incomplete metadata, inconsistent formats) and Sec. 7.5, para. 3 ("A
substantial fraction of experimental knowledge ... is available only through
published figures, tables, and descriptive information").

*Issue.* These describe the state of the concrete literature (Category D). No
peer-reviewed study quantifying them was verified. A possible illustration is
the assembly and screening of published shear tests in the ACI-DAfStb
databases (Reineck et al., *ACI Structural Journal* 110(5), 2013, DOI
10.14359/51685839), but its Crossref record lacks authors and pages, and it
concerns code-type design models rather than computational models.

*Proposed resolution.* Supply a reference known to the project leader, or
qualify the quantitative wording, for example "Much of the experimental
knowledge ... is available only through ...".

**Project-leader decision: R-7 Option A approved.** Retain the existing Section 7.1 statement. Replace the statement in Section 7.5 concerning a substantial fraction of experimental knowledge with:

> Experimental information relevant to concrete mechanics is often accessible through published figures, tables, and descriptive information rather than through directly reusable, structured datasets. This creates additional challenges for systematic data extraction, scientific interpretation, and integration into curated experimental databases.

The prevalence assessment remains qualitative; no quantitative survey is asserted.

*Implementation (2026-12-24).* Sec. 7.1 unchanged. The Sec. 7.5 statement was replaced with the approved text. The surrounding text was checked for duplication; see [Observations for project-leader review](#observations-for-project-leader-review). No further revision was made.

### R-8. Selection of the representative modeling references [1–5]

*Location.* Part I, Ch. 1, Sec. 1.1, para. 1.

*Issue.* The citations after "several decades of research" illustrate distinct
approaches: the fictitious crack model (Hillerborg et al. 1976), the crack band
model (Bažant and Oh 1983), lattice modeling (Schlangen and van Mier 1992),
continuum plastic-damage modeling (Lee and Fenves 1998), and the Lattice
Discrete Particle Model (Cusatis et al. 2011). The last is co-authored by the
project leader. Because CIVITA is model-agnostic, the selection should be
balanced and is a matter of scientific judgment. The citation follows
"research" so that it is not read as evidence of limited adoption.

*Proposed resolution.* Confirm or adjust the selection (for example add or
substitute microplane, smeared-crack, or phase-field formulations).

**Project-leader decision: R-8 Option C approved.** Remove the five model-specific citations from the introductory sentence in Chapter 1, preserving the model-agnostic motivation and the approved R-1 wording. Remove the corresponding bibliography entries only if unused elsewhere in active content. Model-specific references may be introduced in future chapters where scientifically relevant.

*Implementation (2026-12-24).* The five citations were removed from the opening sentence of Chapter 1 with the approved R-1 wording preserved. None of the five keys is cited elsewhere in the active documentation, so their entries were removed from `references.bib`.

## Qualified support (confirmation requested)

### R-9. Borgman (2012) for the distribution of experimental information

Borgman discusses the availability and sharing of research data across fields
in general, not concrete research specifically (Part III, Sec. 7.1). Confirm
that general support is acceptable or replace it with a domain-specific
reference.

**Project-leader decision: R-9 Option C approved.** Remove the Borgman (2012) citation and retain the existing discussion as a qualitative assessment motivating the CIVITA Experimental Database. Remove the bibliography entry if unused elsewhere in active content.

*Implementation (2026-12-24).* Citation removed from Sec. 7.1, para. 2; the discussion is unchanged. The key was not cited elsewhere; the entry was removed.

### R-10. Optimization-based parameter identification

Only probabilistic calibration is cited (Kennedy and O'Hagan 2001; Part I,
Sec. 2.5). The project leader may supply a preferred reference for
optimization-based identification of concrete model parameters, or accept the
asymmetry in this draft module description.

**Project-leader decision: R-10 Option B approved.** Remove the Kennedy and O'Hagan (2001) reference from this draft section and replace the sentence with: “The module is intended to accommodate a broad range of parameter identification methodologies, including deterministic and probabilistic formulations, while preserving the information necessary to reproduce the calibration process.” Remove the bibliography entry only if it is otherwise unused. Defer detailed classification and support for specific methods to development of the Parameter Identification Module. **General editorial guidance from the project leader:** Several CIVITA component sections are preliminary and will be substantively revised when their respective components are developed. For the present documentation it is acceptable for appropriately identified preliminary or contextual statements to remain qualitative or anecdotal, provided they do not claim quantitative prevalence or established evidence without support and do not misrepresent sources. Avoid premature citation expansion or treating every qualitative observation as a literature-supported finding. Record this guidance for the remaining A-06 review items.

*Implementation (2026-12-24).* Sentence replaced with the approved text in Part I, Sec. 2.5; the rest of the preliminary module description is unchanged. The Kennedy and O'Hagan (2001) key was not cited elsewhere; the entry was removed.

### R-11. Wang and Strong (1996) for data-quality dimensions

The reference establishes data quality as a multidimensional concept from the
information-systems literature. The CIVITA dimensions (completeness,
consistency, traceability, scientific plausibility) are a CIVITA definition and
are not attributed to the reference (Part III, Sec. 7.4). Confirm.

**Project-leader decision: R-11 Option B approved.** Remove the Wang and Strong (1996) citation and replace the opening sentence with: “CIVITA considers data quality through several complementary dimensions, including completeness, consistency, traceability, and scientific plausibility.” Retain the individual definitions. Remove the bibliography entry if unused elsewhere in active content.

*Implementation (2026-12-24).* Opening sentence replaced with the approved text in Part III, Sec. 7.4; the four definitions are unchanged. The Wang and Strong (1996) key was not cited elsewhere; the entry was removed.

## Policy questions

### R-12. Technical standards

The SI (Part II, Sec. 5.2) and the JSON, CSV and HDF5 formats (Sec. 5.3) are
defined by standards bodies (BIPM, ECMA/IETF, The HDF Group), not peer-reviewed
literature. They were not cited. Decide whether standards may be cited in the
bibliography or in a separate list of normative references.

**Project-leader decision: R-12 Option C approved.** Postpone formal citation of technical standards and data-format specifications until the relevant CIVITA components are developed. Retain current descriptions of SI units, JSON, CSV, HDF5, and other conventions; verify authoritative designations, versions, and documentation and introduce appropriate normative references during component development. No general policy change and no immediate manuscript or bibliography edits. Implementation deferred to component-specific development.

*Implementation (2026-12-24).* No change, as approved. Deferred to component development.

### R-13. Further optional citations

Optional locations without citations: AI-assisted data extraction (Part III,
Sec. 7.5), support and bearing-pad effects (Sec. 8.9), and feedback-controlled
testing (Sec. 8.11). They were left uncited to avoid citation inflation.

**Project-leader decision: R-13 Option B approved.** Retain the existing descriptions without additional citations for AI-assisted extraction, support and bearing-pad effects, and feedback-controlled testing. Defer detailed literature support to development of the relevant CIVITA components. Scientific accuracy remains required. This completes the project-leader decisions on R-1 through R-13; consolidated editorial implementation remains pending, and the R-4/R-5 OpenAlex figure replacement remains conditional on documented precision validation.

*Implementation (2026-12-24).* No change, as approved. Deferred to component development.

## Implementation status

Consolidated editorial revision of 2026-12-24, implementing the decisions
recorded in commit `ab7a85c51e6d30b03bba0fa67c8dfdd02bbeb565`. The
implementation commit is identified in the Git history of this file and in the
Workstream 06 record of `civita-project-management`.

| Status | Items |
| --- | --- |
| Approved and implemented | R-1, R-2, R-3 (Part I, Sec. 1.1); R-4 and R-5 (Part I, Sec. 1.1 and Figure 1.1; `bibliometrics/`; OT-A06-1); R-6 (Part III, Sec. 7.3; bibliography); R-7 (Part III, Sec. 7.5); R-8 (Part I, Sec. 1.1; bibliography); R-9 (Part III, Sec. 7.1; bibliography); R-10 (Part I, Sec. 2.5; bibliography); R-11 (Part III, Sec. 7.4; bibliography) |
| Approved, requiring no immediate change | R-12; R-13 |
| Deferred to component development | R-12 (normative references to technical standards and data formats); R-13 (AI-assisted extraction, support and bearing-pad effects, feedback-controlled testing); detailed methodological support for R-10 |
| Outstanding | None within A-06. Closure is a project-leader decision. |

**Bibliography.** The initial 18 entries were reduced to 11. Removed (each
verified unused in the active documentation): `hillerborg_modeer_petersson_1976`,
`bazant_oh_1983`, `schlangen_vanmier_1992`, `lee_fenves_1998`,
`cusatis_pelessone_mencarelli_2011` (R-8), `borgman_2012` (R-9),
`kennedy_ohagan_2001` (R-10), `wang_strong_1996` (R-11). Added:
`wilkinson_etal_2016` (R-6, individually approved literature-selection
exception). Retained: `oberkampf_trucano_hirsch_2004`, `schwer_2007`,
`peng_2011`, `stodden_etal_2016`, `moreau_etal_2011`, `wilkinson_etal_2016`,
`kotsovos_1983`, `vanmier_etal_1997`, `pan_etal_2009`, `buswell_etal_2018`,
`wolfs_bos_salet_2019`. The README examples of the key convention, which named
two removed keys, now name retained keys. The inactive legacy material after
the first `\end{document}` of `main.tex` was not modified (A-10).

**Literature-selection policy.** The general preference for peer-reviewed
literature in reputable journals, avoiding APC-funded open-access journals, is
unchanged. Exceptions require individual project-leader approval. Wilkinson et
al. (2016) is the only approved exception.

**Status of the remaining manuscript statements.** The statements revised
under R-1, R-2, R-7, and R-10 are qualitative scientific assessments or
descriptions of intended capabilities, not conclusions of a quantitative
survey. Preliminary component descriptions may remain qualitative, as recorded
under R-10.

### Observations for project-leader review

Not implemented; reported under the R-7 instruction to identify, rather than
make, any further substantive revision.

1. Part III, Sec. 7.5, para. 3. The sentence following the R-7 replacement
   begins "When adequately documented, these observations can provide valuable
   evidence". Its antecedent is now the "experimental information" of the
   first replacement sentence, separated from it by the second replacement
   sentence. The meaning is unchanged; a minor editorial refinement (for
   example "this information") could be considered.
2. The R-7 text and Sec. 7.1, para. 2 address related aspects of the
   experimental record (distribution and heterogeneous reporting in Sec. 7.1;
   figure- and table-based access in Sec. 7.5). They do not repeat each other,
   and no duplication was introduced. The new reference to "systematic data
   extraction" anticipates the extraction modalities described in the next
   paragraph of Sec. 7.5, consistently with them.

## Outstanding task OT-A06-1: OpenAlex figure replacement and archived-source integration

| Field | Value |
| --- | --- |
| Origin | R-4 Option A and the subsequently **superseded** R-5 Option B; current R-5 decision recorded in commit `ca925b532b2672eae57c50f98026a9d6f44d707e` |
| Status | **Implemented 2026-12-24** (see [Implementation record](#ot-a06-1-implementation-record)). No precision or recall validation performed, as decided. |
| Affected content | Part I, Chapter 1, Section 1.1, opening figure narrative and Figure 1.1; `provenance/declarations.json`, `documentation_provenance.json`, `LICENSING.md`, generated PDF and build identity |
| Supplied source package | Project leader uploaded `concrete_modeling_search_record.zip` and `README papers search.md` in the CIVITA conversation. The archive was uploaded to branch `incoming/openalex-search-record` (commit `7d2b6a39c74419441225bc9787bec64fedd64cff`) and is now committed in `bibliometrics/`. No separate `README papers search.md` was uploaded; the package's own `README.md`, covered by its checksums, is used as the search record. |
| Dataset | OpenAlex title-and-abstract Boolean keyword search for concrete/cementitious materials and numerical/computational-modeling methods; `type=article|review` (conference papers categorized as articles); publication years 1990–2025; retrieved 10 December 2026 (America/Chicago) |
| Reported results | 65,568 matched records in 1990–2025, including 164 in 1990 and 6,759 in 2025; these are search-match counts, not a validated census of all relevant research. |
| Scientific limitation | Search precision and recall were not assessed. This is transparently disclosed in the supplied README and **is not a blocker** under the current project-leader decision. |

**Approved implementation requirements:**

1. Incorporate the *original* uploaded OpenAlex package into the documentation repository or a clearly linked immutable project repository: CSV of annual counts, query script, plotting scripts, README, checksums, and the selected absolute-count PNG. Preserve the original data and provenance; do not substitute an approximate or recreated dataset.
2. Verify archived checksums and internal numerical consistency. Avoid claiming the archived OpenAlex counts are a full scientific census or that precision/recall were validated. Repeating live API requests will return changing counts; the archived retrieval is the relevant record.
3. Replace the obsolete Scopus PNG and numerical narrative with the author-supplied OpenAlex annual-publication figure (1990–2025), keeping the approved **absolute count** presentation.
4. Use a concise caption provenance statement, along these lines: “Annual publications on computational and numerical modeling of concrete, 1990–2025. Source: OpenAlex title-and-abstract keyword search, articles and reviews (including conference papers); retrieved December 10, 2026.” Distinguish retrieved matches from all papers if helpful.
5. Correct the LaTeX figure label (for example, `fig:openalex-concrete-modeling`) and all references; update generated-figure versus external-source declarations, figure licensing/rights, reproducibility and build provenance according to the authoritative repository tooling.
6. Run bibliography, provenance and documentation tests, compile the PDF, visually inspect the changed figure, and verify publication workflows.

**Decisions superseded:** The prior R-5 sampling-protocol, manual relevance classification and precision-estimation requirements are formally withdrawn. Do not request another project-leader decision about conducting precision validation.

**Closure criterion:** A-06 can be reconsidered for closure after integration of the archived OpenAlex package, figure and manuscript replacement, provenance/licensing updates and verification. Other independently identified findings (including A-07 and A-10) remain separate.

### OT-A06-1 implementation record

| Requirement | Implementation and evidence |
| --- | --- |
| 1. Original package | `bibliometrics/concrete_modeling_search_record.zip` (SHA-256 `3d98868c1b768373b1a311269858c12e98ecadf879deb48ad9707d7510d1f3ec`, identical to upload commit `7d2b6a3`) and its unchanged extraction `bibliometrics/concrete_modeling_search_record/` (README, CSV, query script, three plotting scripts, three figures, `SHA256SUMS.txt`). `bibliometrics/.gitattributes` disables line-ending conversion so the checksums verify on every platform. Described in `bibliometrics/README.md`. |
| 2. Integrity and consistency | All nine entries of `SHA256SUMS.txt` verify; extracted files are byte-identical to the archive members. The CSV has 36 consecutive years (1990 to 2025); `share_pct` agrees with the raw counts; totals 65,568 (modeling) and 763,029 (all concrete), 164 in 1990, 6,759 in 2025, 39,245 in 2016 to 2025, increments summing to 6,595, the three largest increments and the five decreases all agree with the package README. The archived plotting script reproduces the supplied absolute-count figure from the archived CSV with identical pixels (matplotlib 3.11.2). These checks are automated in `tests/test_bibliometric_record.py`. No new OpenAlex request was made. |
| 3. Figure | `figs/scopus.png` removed. Figure 1.1 includes `bibliometrics/concrete_modeling_search_record/plots/concrete_modeling_publications_per_year.png` unchanged, at text width so that its embedded source note remains legible. Absolute counts only; the share, increment, and two-panel figures of the package are preserved but not used. |
| 4. Narrative | Part I, Sec. 1.1, para. 1: the Scopus sentence is replaced by the OpenAlex counts for 1990, 2000, 2010, and 2025, the 1990 to 2025 total, and the share published in 2016 to 2025 (about 60%), all from the archived CSV and described as matches of a title-and-abstract keyword search. The surrounding sentences, including the approved R-1 wording, are unchanged. |
| 5. Caption | "Annual publications on computational and numerical modeling of concrete, 1990--2025. Source: OpenAlex title-and-abstract keyword search, articles and reviews (including conference papers), retrieved December 10, 2026. The counts are search matches, not a complete census of the relevant literature." |
| 6. Label | `fig:scopus-concrete-nodeling` replaced by `fig:openalex-concrete-modeling` in `Part-I.tex` and in the figure declaration; the generated Scientific Provenance section was regenerated. No other active reference to the old label exists. |
| 7. Provenance and rights | `provenance/declarations.json`: entry `scopus-publications` replaced by `openalex-publications` (category manual, with the archive checksum and limitations in its basis); `documentation_provenance.json` and `provenance/scientific_provenance.tex` regenerated with `scripts/documentation_provenance.py generate`. `LICENSING.md`: the figure and `bibliometrics/` retain their original terms pending confirmation of rights; OpenAlex data are CC0. README section "Bibliometric record (Figure 1.1)" added. |

Remaining limitations, disclosed and not blocking under the R-5 superseding
decision: search precision and recall were not assessed; the 2014 to 2016
decrease may be an indexing artifact; abstract coverage is weaker for older
records; the embedded figure note reads "precision not yet validated", which is
accurate and was kept because the figure is used unchanged. Rights in the
author-supplied figure, scripts, and README remain to be confirmed, as for the
other manual figures.

## Verification limits

- Bibliographic metadata of all 18 initial references were verified against
  Crossref on 2026-12-24. The metadata of `wilkinson_etal_2016`, including the
  complete list of 53 authors, were verified against its Crossref record on
  2026-12-24 for the consolidated editorial revision.
- Relevance was assessed from the Crossref abstract for Oberkampf et al. 2004,
  Peng 2011, Stodden et al. 2016, Borgman 2012, and Kennedy and O'Hagan 2001,
  from a partial abstract for Kotsovos 1983, and otherwise from the title and
  the established content of each work. Full texts were not accessed. The
  project leader's confirmation of citation relevance is requested.
- The open-access screen was applied at journal level: all journals are
  subscription or hybrid. Individual articles in hybrid journals may be openly
  licensed; confirm that the policy concerns the journal model.

## Formal closure of A-06 and conclusion of the audit cycle (2026-12-24)

The project leader explicitly approved formal closure of A-06 on 2026-12-24. All approved R-1 to R-13 editorial decisions and OT-A06-1 are accepted as implemented. The OpenAlex integration source is `592a549127749878f53cf740acd73c564f719a7b`, published at `10bdcda42d93c8e4ede93eb82f29756e7741fcac`. The superseding R-5 decision remains controlling: search precision and recall were not assessed and are not closure requirements. Existing citation verification limits, rights confirmations and the optional R-7 editorial observation remain disclosed; closure does not resolve those limitations. D-4 remains deferred under Workstream 06; D-3 remains assigned to Workstream 01.

The current documentation audit cycle is concluded. The accepted PDF baseline is documentation commit `5bde4ee65c429927bf57c480fa50544347553be2` (147-page manual, 22-page reinforcement catalog; 250 tests reported passing). A-07, A-09 and A-10 are formally closed; prior implemented audit corrections are retained. Deferred A-07.19 figure-label improvements, D-4, next normal Overleaf pull observation, and rights confirmations remain follow-ups. Future work proceeds under Workstream 06, including formal assessment, remaining chapters, Parts IV–VII, Appendix D benchmark catalog and release preparation, subject to current approved architecture. This is neither a formal workstream assessment nor a scientific resource release. No scientific source, PDF, tag or branch changes are authorized by this closure.
