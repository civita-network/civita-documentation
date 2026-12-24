# A-06 citation audit: Parts I, II and III

| Field | Value |
| --- | --- |
| Audit finding | A-06, insufficient scientific literature citations |
| Scope | Active content of `main.tex` up to the first `\end{document}`: `Part-I.tex`, `Part-II.tex`, `Part-III.tex`. The generated Appendices A, B and C and the legacy text after `\end{document}` are outside the scope. |
| Date | 2026-12-24 |
| Status | Historical record of the initial audit and proposal; A-06 formally closed on 2026-12-24. The project-leader decisions on R-1 to R-13 and the consolidated editorial revision of 2026-12-24, which removed eight of the references below and added Wilkinson et al. (2016), are recorded in the [scientific citation review](A-06_scientific_citation_review.md#implementation-status). The tables below are not updated to the current manuscript. |
| Companion report | [Scientific citation review](A-06_scientific_citation_review.md) |

## Method

Every paragraph of the active narrative was read and its statements classified:

- **A**: scientific statement requiring a reference;
- **B**: scientific principle that benefits from a reference;
- **C**: CIVITA-specific scientific architecture, governed by the approved
  specifications and ADRs (no external citation);
- **D**: quantitative or historical assertion requiring direct evidence;
- **E**: project objective, proposal, or intended capability.

Category C statements are listed by section rather than sentence by sentence;
their authoritative sources are the CIVITA specifications referenced in the
Scientific Provenance section and Appendices A to C. Chapters 9 to 12 of Part
III currently contain only section headings and were not audited.

Candidate references were retrieved from their Crossref records
(`api.crossref.org`) on 2026-12-24: authors, title, journal, volume, issue,
pages or article number, year, DOI, publisher and record type. Relevance was
assessed from the Crossref abstract where Crossref holds one (marked *abstract*)
and otherwise from the title and the established content of the work (marked
*title*). Full texts were not accessed for this audit; no detailed finding of a
paper is claimed beyond what is stated in the table.

Verification status: **verified** (metadata verified and the publication
supports the statement as cited), **uncertain** (metadata verified, support
partial or general), **unsupported** (no suitable peer-reviewed evidence
identified).

## Audit table

| # | Location | Claim (abridged) | Cat. | Citation needed | Candidate reference | Verification status | Recommended action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| I-1 | Ch. 1, Sec. 1.1, para. 1, sent. 1 | "Despite several decades of research" on computational models for concrete | A | Yes | Hillerborg et al. 1976; Bažant and Oh 1983; Schlangen and van Mier 1992; Lee and Fenves 1998; Cusatis et al. 2011 (representative approaches; *title*) | Verified | Cite (done) |
| I-2 | Ch. 1, Sec. 1.1, para. 1, sent. 1 | Computational models for concrete "have achieved only limited adoption in engineering practice" | D | Yes | None identified | Unsupported | Flag (review item R-1) |
| I-3 | Ch. 1, Sec. 1.1, para. 1, sent. 2 to 3 | Limited translation "not due to a lack of scientific activity"; publications "increased dramatically" | D | Yes | Figure 1.1 (provenance unresolved) | Unsupported | Flag (R-4, R-5) |
| I-4 | Ch. 1, Sec. 1.1, para. 1, sent. 4 | Scopus publication counts by period (few hundred; 1,500 to 2,000; 7,000 to 8,000; more than 20,000) | D | Yes (data source) | Original Scopus search (not recorded) | Unsupported | Flag; retain figure (R-5) |
| I-5 | Ch. 1, Fig. 1.1 and caption | Growth of Scopus-indexed publications, mid-1970s to mid-2020s | D | Yes (data source) | Original Scopus search (not recorded) | Unsupported | Flag; retain figure (R-5) |
| I-6 | Ch. 1, Sec. 1.1, para. 2, sent. 1 | Growth "not matched by a comparable increase in practical confidence, standardization, or routine use" | D | Yes | None identified | Unsupported | Flag (R-1) |
| I-7 | Ch. 1, Sec. 1.1, para. 2, sent. 2 | Significant intellectual and financial resources continue to be invested in new models | D | Optional | None identified | Unsupported | Flag as minor (R-2) |
| I-8 | Ch. 1, Sec. 1.1, para. 2, sent. 3 | Many efforts "remain incremental" and are "often not accompanied by rigorous validation ... or systematic benchmarking" | A/D | Yes | None identified for concrete models | Unsupported | Flag; revision proposed (R-2) |
| I-9 | Ch. 1, Sec. 1.1, para. 3, sent. 1 | "Lack of a broadly accepted framework" for assessing reliability and predictive capability | A | Yes | General V&V frameworks exist: Oberkampf et al. 2004 (*abstract*); Schwer 2007 (*title*) | Uncertain (statement needs qualification) | Flag; revision proposed (R-3) |
| I-10 | Ch. 1, Sec. 1.1, para. 3, sent. 2 to 3 | Without curated databases and protocols, publication volume grows without progress in adoption | E/D | Optional | None | Unsupported (argument) | Retain; flag relation between volume and impact (R-4) |
| I-11 | Ch. 1, Sec. 1.1, para. 4 | Launch of the Grand Challenge | E | No | | | Retain |
| I-12 | Ch. 1, Secs. 1.2 and 1.3 | Objectives of the Grand Challenge; role of CIVITA | E/C | No | | | Retain |
| I-13 | Ch. 2, Sec. 2.1, para. 2 | Progress requires transparent calibration, rigorous validation against independent observations, and reproducible comparisons | B | Yes | Oberkampf et al. 2004 (*abstract*); Peng 2011 (*abstract*) | Verified | Cite (done) |
| I-14 | Ch. 2, Sec. 2.1, para. 3 | CIVITA is model-agnostic (constitutive theories, discrete and continuum, multiscale) | C | No | Representative approaches already cited at I-1 | | Retain |
| I-15 | Ch. 2, Sec. 2.1, para. 4 | Guiding principles: openness, traceability, reproducibility, interoperability, preservation | B/C | Optional | Wilkinson et al. 2016 (FAIR) | Uncertain (venue outside policy) | Not cited; flag (R-6) |
| I-16 | Ch. 2, Secs. 2.2 to 2.4 | Architecture; Experimental and Computational Databases; Computational Framework concept | C | No | CIVITA-ADR-0001 and specifications | | Retain |
| I-17 | Ch. 2, Sec. 2.4, para. 2 | Explicit identification separates formulation effects from algorithm and implementation effects | B/C | Optional | None added | | Retain |
| I-18 | Ch. 2, Sec. 2.5, para. 2 | Parameter identification strategies include optimization-based and probabilistic approaches | A/E | Yes | Kennedy and O'Hagan 2001 (*abstract*) for probabilistic (Bayesian) calibration | Verified (probabilistic); optimization-based uncited | Cite (done); flag optional addition (R-10) |
| I-19 | Ch. 2, Sec. 2.6, para. 1 | Validation assesses predictive capability by comparison with independent experimental evidence | B | Yes | Oberkampf et al. 2004 (*abstract*); Schwer 2007 (*title*) | Verified | Cite (done) |
| I-20 | Ch. 2, Secs. 2.7 and 2.8 | Benchmarking module; interoperability and integrated workflows | C/E | No | | | Retain |
| I-21 | Ch. 3, Secs. 3.1 to 3.4 | Governance, participation, review, sustainability | E | No | | | Retain |
| II-1 | Ch. 4, Secs. 4.1 and 4.2 | Shared conceptual framework; scientific objects; separation of definitions and applications | C | No | | | Retain |
| II-2 | Ch. 4, Sec. 4.3, Identification | Identifiers and their scope | C | No | | | Retain |
| II-3 | Ch. 4, Sec. 4.3, Provenance | Each scientific object should preserve information establishing its origin and context | B | Yes | Moreau et al. 2011 (Open Provenance Model; *title*) | Verified | Cite (done) |
| II-4 | Ch. 4, Sec. 4.3, Versioning and closing para. | Identification, provenance and versioning are the foundation of reproducible workflows | B | Yes | Stodden et al. 2016 (*abstract*) | Verified | Cite (done) |
| II-5 | Ch. 5, Sec. 5.1 | Naming (snake_case) and identifier conventions | C | No | CIVITA specifications | | Retain |
| II-6 | Ch. 5, Sec. 5.2, para. 1 to 3 | SI as reference system; explicit units; conversions preserve meaning | B | Optional | SI Brochure (BIPM; not peer-reviewed) | | Retain; flag standards policy (R-12) |
| II-7 | Ch. 5, Sec. 5.2, para. 4 to 6 | Right-handed Cartesian systems; local systems; sign conventions | C | No | | | Retain |
| II-8 | Ch. 5, Sec. 5.3, para. 1 to 4 | Separation of meaning from software; JSON, CSV, HDF5 representations | B/C | Optional | ECMA-404, RFC 8259, HDF5 (technical standards, not peer-reviewed) | | Retain; flag standards policy (R-12) |
| II-9 | Ch. 5, Sec. 5.3, para. 5 | Interoperability requires consistent definitions beyond file-format compatibility | B | Optional | None added | | Retain |
| II-10 | Ch. 6, Secs. 6.1 to 6.4 | Parametrization libraries; Geometry and Reinforcement Libraries; extensibility, versioning | C | No | `civita-schema` (linked; Appendix A; Scientific Provenance) | | Retain |
| III-1 | Ch. 7, Sec. 7.1, para. 2, sent. 1 to 2 | Experimental information remains distributed across publications, reports, dissertations, repositories, archives | A/D | Yes | Borgman 2012 (*abstract*; research-data availability in general) | Uncertain (general, not concrete-specific) | Cite (done); flag (R-9) |
| III-2 | Ch. 7, Sec. 7.1, para. 2, sent. 3 to 4 | Results frequently reported with heterogeneous terminology, incomplete metadata, inconsistent formats | A/D | Yes | Candidate: Reineck et al. 2013, ACI-DAfStb shear database (metadata incomplete in Crossref) | Unsupported | Flag (R-7) |
| III-3 | Ch. 7, Sec. 7.1, para. 3 | Missing context limits comparison of observations and predictions | A | Optional | Follows from III-2 | | Retain |
| III-4 | Ch. 7, Sec. 7.1, para. 4 to 6 | Scope of the database; representation independent of applications | C/E | No | | | Retain |
| III-5 | Ch. 7, Sec. 7.2 | Scientific objectives | E | No | | | Retain |
| III-6 | Ch. 7, Sec. 7.3, para. 1 | Database conceived in accordance with the FAIR data principles | B | Yes | Wilkinson et al. 2016, Scientific Data 3, 160018 (*abstract*) | Uncertain (APC open-access venue; policy exception needed) | Not cited; flag (R-6) |
| III-7 | Ch. 7, Sec. 7.3, principle paragraphs | Findability, accessibility, interoperability, reusability, traceability, extensibility, separation | C | No | CIVITA specifications | | Retain |
| III-8 | Ch. 7, Sec. 7.4, para. 4 | Digitized values may differ from original measurements (resolution, procedure) | A | Optional | Drevon et al. 2017 considered and rejected: reports high reliability in another domain | | Retain without citation |
| III-9 | Ch. 7, Sec. 7.4, para. 5 | Derived quantities distinguishable from measured ones | B | No | | | Retain |
| III-10 | Ch. 7, Sec. 7.4, para. 6 | Data quality has several complementary dimensions | B | Yes | Wang and Strong 1996 (*title*) | Uncertain (general framework; CIVITA dimension set is its own) | Cite (done); flag (R-11) |
| III-11 | Ch. 7, Sec. 7.4, para. 7 to 8 | Missing versus not applicable; schema compliance does not establish correctness | B/C | No | | | Retain |
| III-12 | Ch. 7, Sec. 7.5, para. 3 | "A substantial fraction" of experimental knowledge is available only through published figures and tables | D | Yes | None identified | Unsupported | Flag; revision proposed (R-7) |
| III-13 | Ch. 7, Sec. 7.5, para. 5 | AI-assisted extraction requires careful verification | B | Optional | None added (recent peer-reviewed evidence would be needed) | | Retain; optional (R-13) |
| III-14 | Ch. 7, Sec. 7.5, other para.; Sec. 7.6 | Contribution modalities; relations with other CIVITA components | C/E | No | | | Retain |
| III-15 | Ch. 8, Secs. 8.1 to 8.7, 8.10, 8.11, 8.13 | Data model, entities, relationships, identifiers | C | No | `civita-experimental-database-schema` (Appendix C; Scientific Provenance) | | Retain |
| III-16 | Ch. 8, Sec. 8.8, para. 1 | Additive manufacturing introduces process-dependent characteristics that may significantly influence the response | A | Yes | Buswell et al. 2018 (*title*); Wolfs et al. 2019 (*title*) | Verified | Cite (done) |
| III-17 | Ch. 8, Sec. 8.9, para. 4 | Platen dimensions and friction, supports and rollers, bearing-pad compliance may affect the response | A | Yes | Kotsovos 1983 (*title*, partial abstract); van Mier et al. 1997, RILEM TC 148-SSC round robin (*title*) | Verified for platens; supports and pads uncited | Cite at "loading platens" (done) |
| III-18 | Ch. 8, Sec. 8.11, para. 1 | Feedback-controlled tests may prescribe a measured variable such as CMOD | A | Optional | None added | | Retain |
| III-19 | Ch. 8, Sec. 8.12, para. 2 | Field measurements by digital image correlation | A | Optional | Pan et al. 2009 (*title*) | Verified | Cite (done) |
| III-20 | Ch. 8, Sec. 8.12, para. 3 to 4 | Repetitions and statistical summaries; contextual interpretation of data | C | No | | | Retain |
| III-21 | Chs. 9 to 12 | Section headings only | | | | | Not audited |

**Totals.** 51 audited items (III-21 excluded): 21 in Part I, 10 in Part II,
20 in Part III. By primary category: A 12, B 14, C 13, D 7, E 5. Citations
were added at 11 locations (4 in Part I, 2 in Part II, 5 in Part III) with 18
references. 18 items are flagged; they are grouped into the 13 review items
R-1 to R-13 of the [scientific citation review](A-06_scientific_citation_review.md).

## Verified references

All entries are journal articles (Crossref type `journal-article`) in
subscription or hybrid journals of established publishers. Metadata were taken
from Crossref on 2026-12-24.

| Key | Reference | DOI | Cited at |
| --- | --- | --- | --- |
| `hillerborg_modeer_petersson_1976` | Hillerborg, Modéer, Petersson. Cement and Concrete Research 6(6):773–781, 1976 | [10.1016/0008-8846(76)90007-7](https://doi.org/10.1016/0008-8846(76)90007-7) | I-1 |
| `bazant_oh_1983` | Bažant, Oh. Matériaux et Constructions 16(3):155–177, 1983 | [10.1007/BF02486267](https://doi.org/10.1007/BF02486267) | I-1 |
| `schlangen_vanmier_1992` | Schlangen, van Mier. Materials and Structures 25(9):534–542, 1992 | [10.1007/BF02472449](https://doi.org/10.1007/BF02472449) | I-1 |
| `lee_fenves_1998` | Lee, Fenves. Journal of Engineering Mechanics 124(8):892–900, 1998 | [10.1061/(ASCE)0733-9399(1998)124:8(892)](https://doi.org/10.1061/(ASCE)0733-9399(1998)124:8(892)) | I-1 |
| `cusatis_pelessone_mencarelli_2011` | Cusatis, Pelessone, Mencarelli. Cement and Concrete Composites 33(9):881–890, 2011 | [10.1016/j.cemconcomp.2011.02.011](https://doi.org/10.1016/j.cemconcomp.2011.02.011) | I-1 |
| `oberkampf_trucano_hirsch_2004` | Oberkampf, Trucano, Hirsch. Applied Mechanics Reviews 57(5):345–384, 2004 | [10.1115/1.1767847](https://doi.org/10.1115/1.1767847) | I-13, I-19 |
| `peng_2011` | Peng. Science 334(6060):1226–1227, 2011 | [10.1126/science.1213847](https://doi.org/10.1126/science.1213847) | I-13 |
| `kennedy_ohagan_2001` | Kennedy, O'Hagan. J. R. Stat. Soc. B 63(3):425–464, 2001 | [10.1111/1467-9868.00294](https://doi.org/10.1111/1467-9868.00294) | I-18 |
| `schwer_2007` | Schwer. Engineering with Computers 23(4):245–252, 2007 | [10.1007/s00366-007-0072-z](https://doi.org/10.1007/s00366-007-0072-z) | I-19 |
| `moreau_etal_2011` | Moreau et al. (14 authors). Future Generation Computer Systems 27(6):743–756, 2011 | [10.1016/j.future.2010.07.005](https://doi.org/10.1016/j.future.2010.07.005) | II-3 |
| `stodden_etal_2016` | Stodden et al. (9 authors). Science 354(6317):1240–1241, 2016 | [10.1126/science.aah6168](https://doi.org/10.1126/science.aah6168) | II-4 |
| `borgman_2012` | Borgman. J. Am. Soc. Inf. Sci. Technol. 63(6):1059–1078, 2012 | [10.1002/asi.22634](https://doi.org/10.1002/asi.22634) | III-1 |
| `wang_strong_1996` | Wang, Strong. Journal of Management Information Systems 12(4):5–33, 1996 | [10.1080/07421222.1996.11518099](https://doi.org/10.1080/07421222.1996.11518099) | III-10 |
| `buswell_etal_2018` | Buswell, Leal de Silva, Jones, Dirrenberger. Cement and Concrete Research 112:37–49, 2018 | [10.1016/j.cemconres.2018.05.006](https://doi.org/10.1016/j.cemconres.2018.05.006) | III-16 |
| `wolfs_bos_salet_2019` | Wolfs, Bos, Salet. Cement and Concrete Research 119:132–140, 2019 | [10.1016/j.cemconres.2019.02.017](https://doi.org/10.1016/j.cemconres.2019.02.017) | III-16 |
| `kotsovos_1983` | Kotsovos. Matériaux et Constructions 16(1):3–12, 1983 | [10.1007/BF02474861](https://doi.org/10.1007/BF02474861) | III-17 |
| `vanmier_etal_1997` | van Mier et al. (24 authors). Materials and Structures 30(4):195–209, 1997 | [10.1007/BF02486177](https://doi.org/10.1007/BF02486177) | III-17 |
| `pan_etal_2009` | Pan, Qian, Xie, Asundi. Measurement Science and Technology 20(6):062001, 2009 | [10.1088/0957-0233/20/6/062001](https://doi.org/10.1088/0957-0233/20/6/062001) | III-19 |

Corrections to Crossref: the last author of `moreau_etal_2011` is recorded by
Crossref as given name "Jan Van", family name "den Bussche"; the entry uses the
published name Jan Van den Bussche. Crossref records the second author of
`buswell_etal_2018` as "Leal de Silva", which the entry keeps; the spelling was
not checked against the article itself.

## Candidates considered and not added

| Candidate | DOI | Reason |
| --- | --- | --- |
| Wilkinson et al. 2016, The FAIR Guiding Principles, Scientific Data 3:160018 | 10.1038/sdata.2016.18 | Foundational and metadata verified, but the journal is article-processing-charge open access, not Diamond; outside the literature-selection policy without an approved exception (R-6) |
| Drevon, Fursa, Malcolm 2017, WebPlotDigitizer reliability, Behavior Modification 41(2):323–339 | 10.1177/0145445516673998 | Reports high reliability and validity in single-case design research; would not support the cautionary statement at III-8 as written |
| Reineck et al. 2013, ACI-DAfStb database of shear tests on slender RC beams without stirrups, ACI Structural Journal 110(5) | 10.14359/51685839 | Crossref record lacks authors and pages; relevance to III-2 and III-12 (assembly and screening of literature data) requires project-leader judgment (R-7) |

## Formal closure of A-06 and conclusion of the audit cycle (2026-12-24)

The project leader explicitly approved formal closure of A-06 on 2026-12-24. All approved R-1 to R-13 editorial decisions and OT-A06-1 are accepted as implemented. The OpenAlex integration source is `592a549127749878f53cf740acd73c564f719a7b`, published at `10bdcda42d93c8e4ede93eb82f29756e7741fcac`. The superseding R-5 decision remains controlling: search precision and recall were not assessed and are not closure requirements. Existing citation verification limits, rights confirmations and the optional R-7 editorial observation remain disclosed; closure does not resolve those limitations. D-4 remains deferred under Workstream 06; D-3 remains assigned to Workstream 01.

The current documentation audit cycle is concluded. The accepted PDF baseline is documentation commit `5bde4ee65c429927bf57c480fa50544347553be2` (147-page manual, 22-page reinforcement catalog; 250 tests reported passing). A-07, A-09 and A-10 are formally closed; prior implemented audit corrections are retained. Deferred A-07.19 figure-label improvements, D-4, next normal Overleaf pull observation, and rights confirmations remain follow-ups. Future work proceeds under Workstream 06, including formal assessment, remaining chapters, Parts IV–VII, Appendix D benchmark catalog and release preparation, subject to current approved architecture. This is neither a formal workstream assessment nor a scientific resource release. No scientific source, PDF, tag or branch changes are authorized by this closure.
