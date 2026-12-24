# Archived manual Experimental Database vocabulary entries

These twenty-five LaTeX files were the manually maintained Appendix B entries
(`vocabularies/*.tex`, documentation commit `5f32fd9`), together with the
section headings of the former `Appendix-B.tex`. They are kept here, outside
the active manuscript, so that their content remains available for review.
Their Git history follows them through the move.

Appendix B is now generated from the authoritative controlled vocabularies by
[`scripts/generate_vocabulary_catalog.py`](../../scripts/generate_vocabulary_catalog.py):
the component-specific vocabularies of
[`civita-network/civita-experimental-database-schema`](https://github.com/civita-network/civita-experimental-database-schema)
referenced by implemented entity schemas, and the global vocabularies of
[`civita-network/civita-schema`](https://github.com/civita-network/civita-schema)
referenced by those schemas. The source revisions used for each generation are
recorded in [`vocabularies/catalog_manifest.json`](../../vocabularies/catalog_manifest.json).
Do not restore these files into `vocabularies/` or include them in `main.tex`:
the active appendix must not depend on manually maintained term definitions.

## Comparison with the authoritative JSON

The comparison was made against `civita-experimental-database-schema` commit
`ba9d3f7ba34d999fd57410d3e02c84c900b8ac70` and `civita-schema` commit
`92e94f07db167ffa8f2779a42e2611074d9aed20`. Twenty-four of the twenty-five
files were one-line placeholder comments ("Controlled vocabulary entries will be
added later"). The only manually written content was one sentence in
`literature_source_vocabularies.tex` linking the Literature Source Types
vocabulary for the `source_type` field. No manual entry contained a term or a
definition, so no scientific information is lost and no manual entry
contradicts the authoritative definitions.

| Former heading (file) | Current resource | Status in the generated appendix |
| --- | --- | --- |
| Literature Source Vocabularies (`literature_source_vocabularies`) | `source_types.json` | Represented with all terms. The manual sentence is superseded by the generated identification. |
| Material Classes (`material_classes`) | `materials_class.json` | Represented. |
| Cement Types (`cement_types`) | `cement_types.json` | Represented. |
| Supplementary Cementitious Materials (`supplementary_cementitious_materials`) | `fly_ash_classes.json` only | Fly Ash Classes represented. No broader supplementary cementitious material vocabulary exists. |
| Aggregate Types (`aggregate_types`) | `aggregate_types.json` | Represented. |
| Fiber Types (`fiber_types`) | `fiber_types.json` | Represented. |
| Chemical Admixture Types (`chemical_admixture_types`) | `superplasticizer_types.json`, `water_reducer_types.json`, `air_entrainment_types.json`, `rheology_modifier_types.json`, `hydration_accelerator_types.json` | Represented as five separate vocabularies, as referenced by the Material Batches schema. |
| Reinforcement Material Types (`reinforcement_material_types`) | `reinforcement_material_types.json` | Represented. |
| Reinforcement Types (`reinforcement_types`) | Global Reinforcement Library parametrizations | Not a controlled vocabulary; not reproduced. |
| Bar Designations (`bar_designations`) | Global `libraries/reinforcements/bar_designations.json` | Represented with sources, units and dimensions. |
| Adhesive Types (`adhesive_types`) | None | No resource exists; heading not retained. |
| Anchorage Types (`anchorage_types`) | None | No resource exists; heading not retained. |
| Specimen Geometry Types (`specimen_geometry_types`) | Global Geometry Library (Appendix A) and Geometry Standards vocabulary | The legacy `specimen_geometry_type` field is replaced by generic geometry types; the Geometry Standards vocabulary is represented. |
| Structural Form Types (`structural_form_types`) | `structural_form_types.json` | Represented. |
| Test Types (`test_types`) | `test_types.json` | Represented as an empty authoritative vocabulary. `test_types_library.json` is superseded and excluded. |
| Observed Mechanisms (`observed_mechanisms`) | `observed_mechanisms.json` | Retained for review during Data development; listed, terms not reproduced. |
| Curing Conditions (`curing_conditions`) | `conditioning_types.json` | Conditioning Types represented as an empty authoritative vocabulary. `curing_conditions.json` is superseded and excluded. |
| Hygral and Thermal Boundary Conditions (`hygral_and_thermal_boundary_conditions`) | `hygral_boundary_conditions.json`, `thermal_boundary_conditions.json` | Retained for Boundary Interfaces review; listed, terms not reproduced. |
| Device and Support Types (`device_and_support_types`, former section "Devices and Supports Vocabularies") | Planned `boundary_interface_types.json` and `measurement_device_types.json` | The combined heading conflicts with CIVITA-ADR-EDB-0011 and is not retained. The planned vocabularies are listed as planned; `devices_and_supports_library.json` is listed as legacy. |
| Loading Modes (`loading_modes`) | `loading_mode_types.json` | Preliminary; the Loading Histories entity has no implemented schema. Listed, terms not reproduced. |
| Loading Control Variables (`loading_control_variables`) | None | No resource exists; heading not retained. |
| Extraction Methods (`extraction_methods`) | `extraction_method_types.json` | Preliminary; listed, terms not reproduced. |
| Data Types (`data_types`) | `data_types.json` | Preliminary; listed, terms not reproduced. |
| Reported Quantities (`reported_quantities`) | `quantity_reported.json` | Preliminary; listed, terms not reproduced. |
| Reported Quantity Types (`reported_quantity_types`) | `quantity_reported_types.json` | Preliminary; listed, terms not reproduced. |
