# Archived manual Experimental Database schema entries

These fourteen LaTeX files were the manually written Appendix C entries
(`schemas/*.tex`, documentation commit `c44f7c7`). They are kept here, outside
the active manuscript, so that their text remains available for review. Their
Git history follows them through the move.

Appendix C is now generated from the authoritative definitions in
[`civita-network/civita-experimental-database-schema`](https://github.com/civita-network/civita-experimental-database-schema)
(`database_hierarchy.json` and the `<entity>.schema.json` record schemas) by
[`scripts/generate_schema_reference.py`](../../scripts/generate_schema_reference.py).
The source revision used for each generation is recorded in
[`schemas/catalog_manifest.json`](../../schemas/catalog_manifest.json).
Do not restore these files into `schemas/` or include them in `main.tex`: the
active appendix must not depend on manually maintained field-level definitions.

## Comparison with the authoritative JSON

The comparison was made against
`civita-experimental-database-schema` commit
`ba9d3f7ba34d999fd57410d3e02c84c900b8ac70`. No manual entry contradicts the
authoritative definitions. Ten of the fourteen files were empty placeholders
(`data`, `geometries`, `loading_histories`, `material_batches`,
`printing_variables`, `reinforcement_layouts`, `reinforcement_materials`,
`specimens`, `tests`, and the field-level part of `reinforcement_components`).

| Entry | Manual content | Status in the generated appendix |
| --- | --- | --- |
| `literature_sources` | Link to the schema; validate `source_type` against the controlled vocabulary in Appendix B. | Represented. The `x-civita-vocabulary` annotation of `source_type` is documented with a reference to Appendix B. |
| `keywords` | Link to the schema; each keyword record identifies its source through `source_id`; "Final submissions require at least three keywords per source." | Partly represented. The schema enforces `minItems: 3` on the whole keyword array, which the appendix reports. The per-source minimum and its deferral for work in progress are stated only in the source repository README (section "Keywords"), not in any machine-readable specification, so they cannot be generated. |
| `reinforcement_components` | Cross-reference to the longitudinal bar layer parametrization (Section `subsec:longitudinal_bar_layer`). | Preserved. The generator adds this cross-reference to the description of the `x-civita-reinforcement-library` annotation. |
| `boundary_interfaces` | Purpose, identifier, format, parent, and source association, matching the hierarchy; the planned schema `boundary_interfaces.schema.json` and vocabulary `boundary_interface_types.json` with the type property `boundary_interface_type`; field definitions under development. | Hierarchy content represented. The planned file and property names come from the source repository README and CIVITA-ADR-EDB-0011, not from an implemented specification, and are deliberately not generated. |
| `measurement_devices` | As for `boundary_interfaces`, with `measurement_devices.schema.json`, `measurement_device_types.json`, and `measurement_device_type`; data records may optionally reference a measurement device. | As for `boundary_interfaces`. The optional association of data with measurement devices is represented through the hierarchy relationships. |

### Information that cannot be generated from the JSON

- The per-source minimum of three keywords (README only).
- The planned schema files, vocabularies, and type properties of Boundary
  Interfaces and Measurement Devices (README and ADR-EDB-0011 only; not yet
  implemented).

Whether such requirements should be recorded in machine-readable form is a
decision for the project leader.
