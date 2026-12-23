# Archived manual Geometry Library entries

These seven LaTeX files were the manually written Appendix A entries for the
CIVITA Geometry Library (documentation commit `c21bdd0`). They are kept here,
outside the active manuscript, so that their explanatory text remains available
for review. Their Git history follows them through the move.

Appendix A is now generated from the authoritative definitions in
[`civita-network/civita-schema`](https://github.com/civita-network/civita-schema)
(`libraries/geometry/geometry_library.json`) by
[`scripts/generate_geometry_catalog.py`](../../scripts/generate_geometry_catalog.py).
The source revision used for each generation is recorded in
[`geometries/catalog_manifest.json`](../../geometries/catalog_manifest.json).
Do not restore these files into `geometries/` or include them in `main.tex`:
the active catalog must not depend on manually maintained scientific
definitions.

## Comparison with the authoritative JSON

The comparison was made against civita-schema commit
`92e94f07db167ffa8f2779a42e2611074d9aed20`. No manual entry contradicts the
authoritative definition. Every identifier, version, parameter name, unit,
coordinate convention, derived expression, and geometric constraint in the
manual entries agrees with the JSON. The manual text did not include
`i_section_prism` (`GLOB-GEO0008`).

### Information in the manual entries that is absent from the JSON

The JSON schema has no field for an explanation of an individual geometric
constraint, so the following explanatory sentences cannot be generated. They
are interpretive and are not needed to determine admissibility, but they were
written during earlier scientific discussions. Whether to record such
rationale in the authoritative definitions, which would require a schema
change, is a decision for the project leader.

| Geometry | Manual text not represented in the JSON |
| --- | --- |
| `notched_prism` | The second constraint "prevents the notch from penetrating the full specimen depth"; the third and fourth "ensure that the notch remains within the longitudinal boundaries of the specimen". The rationale for the first constraint is in the JSON `notch_convention`. |
| `notched_cylinder` | The second constraint "ensures that the notch remains within the longitudinal extent of the cylinder". The rationale for the first and third constraints is in the JSON `notch_convention`. |
| `ell_shape` | The constraints "ensure that both orthogonal legs have positive dimensions and that the L-shaped profile contains a well-defined reentrant corner". |
| `dogbone` | The constraints "ensure strictly positive transition lengths and lateral width reductions". This follows from the JSON, which declares `exclusiveMinimum: 0` for both derived parameters. |

### Wording that differs from the JSON

| Geometry | Manual | JSON |
| --- | --- | --- |
| `dogbone` | `width`: "maximum specimen width, measured across the enlarged heads" | "Overall specimen width across the enlarged heads along the local x axis." The JSON does not use the word "maximum". |
| `dogbone` | Transition type: "the lateral boundaries connecting the enlarged heads to the reduced central region" | "the transitions between the enlarged heads and the reduced central region" |
| `notched_prism` | `notch_depth`: "positive distance ... measured along the local z direction" | Adds "regardless of the sign of the coordinate displacement". |

### Information in the JSON that the manual entries omitted

- Display names, parameter types, and the explicit unit of every parameter.
- The admissible ranges of derived parameters (`exclusiveMinimum: 0` for
  `notch_tip_radius`, `dogbone_transition_length`, and
  `dogbone_transition_width`).
- The `notes` of `cylinder` and `notched_cylinder` and the complete
  `notch_convention` text of `notched_prism` and `notched_cylinder`.
- The ordered profile vertices of `ell_shape`.

The generated entries include all of this information.
