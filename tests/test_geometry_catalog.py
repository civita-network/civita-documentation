"""Tests for scripts/generate_geometry_catalog.py and the committed Appendix A catalog.

Run from the repository root:

    CIVITA_SCHEMA_DIR=../civita-schema python3 -m unittest discover -s tests -v

Tests that need the authoritative Geometry Library are skipped when
CIVITA_SCHEMA_DIR is not set. All other tests use synthetic libraries that are
never added to the authoritative library.
"""

from __future__ import annotations

import copy
import io
import json
import os
import random
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_geometry_catalog as gen  # noqa: E402

COMMIT_A = "a" * 40
COMMIT_B = "b" * 40
SCHEMA_DIR = os.environ.get("CIVITA_SCHEMA_DIR")

# Regression set: geometries approved at the time the generator was introduced.
REGRESSION = {
    "GLOB-GEO0001": "prism",
    "GLOB-GEO0002": "cube",
    "GLOB-GEO0003": "cylinder",
    "GLOB-GEO0004": "notched_prism",
    "GLOB-GEO0005": "dogbone",
    "GLOB-GEO0006": "ell_shape",
    "GLOB-GEO0007": "notched_cylinder",
    "GLOB-GEO0008": "i_section_prism",
}


# --------------------------------------------------------------------------
# Helpers: convert rendered LaTeX back to arithmetic and evaluate it exactly
# --------------------------------------------------------------------------

def latex_to_python(latex: str) -> str:
    text = latex.replace("\n", " ")
    for token in ("&", r"\qquad", r"\quad", r"\\"):
        text = text.replace(token, " ")
    text = re.sub(r"\\texttt\{([^{}]*)\}", lambda m: m.group(1).replace(r"\_", "_"), text)
    text = text.replace(r"\bigl(", "(").replace(r"\bigr)", ")")
    text = text.replace(r"\Bigl(", "(").replace(r"\Bigr)", ")")
    text = text.replace(r"\cdot", "*").replace(r"\,", "*")
    # Replace \frac{A}{B} by ((A)/(B)), innermost first.
    while r"\frac" in text:
        start = text.rindex(r"\frac")
        pos = start + len(r"\frac")
        groups = []
        for _ in range(2):
            assert text[pos] == "{", text
            depth, end = 0, pos
            while True:
                if text[end] == "{":
                    depth += 1
                elif text[end] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                end += 1
            groups.append(text[pos + 1:end])
            pos = end + 1
        text = text[:start] + f"(({groups[0]})/({groups[1]}))" + text[pos:]
    assert "\\" not in text and "{" not in text, f"unconverted LaTeX: {text}"
    return text


def fraction_eval(expression: str, values: dict) -> Fraction:
    env = {name: Fraction(value) for name, value in values.items()}
    code = re.sub(r"(?<![A-Za-z_])([0-9]+(?:\.[0-9]+)?)", r'Fraction("\1")', expression)
    return eval(code, {"Fraction": Fraction, "__builtins__": {}}, env)  # noqa: S307


def ast_eval(node, values) -> Fraction:
    if isinstance(node, gen.Num):
        return Fraction(node.text)
    if isinstance(node, gen.Var):
        return Fraction(values[node.name])
    left, right = ast_eval(node.left, values), ast_eval(node.right, values)
    return {"+": left + right, "-": left - right, "*": left * right, "/": left / right}[node.op]


def random_source(rng: random.Random, names, depth=0) -> str:
    if depth > 3 or rng.random() < 0.3:
        return rng.choice(names) if rng.random() < 0.6 else rng.choice(["2", "0.5", "3.25", "12"])
    op = rng.choice("+-*/")
    left, right = random_source(rng, names, depth + 1), random_source(rng, names, depth + 1)
    expression = f"{left} {op} {right}"
    return f"({expression})" if rng.random() < 0.7 else expression


# --------------------------------------------------------------------------
# Synthetic library fixtures
# --------------------------------------------------------------------------

def numeric(name, description="Synthetic dimension.", **extra):
    entry = {"name": name, "required": True, "type": "number", "unit": "mm",
             "description": description, "exclusiveMinimum": 0}
    entry.update(extra)
    return entry


def box_geometry(gid, name):
    return {
        "geometry_type_id": gid, "name": name, "version": "1.0.0",
        "display_name": name.replace("_", " ").title(),
        "description": f"Synthetic {name}.",
        "reference_system": {
            "type": "right_handed_cartesian",
            "figure": {"path": f"libraries/geometry/figures/generated/{name}.svg"},
            "origin": "Corner O.", "x_axis": "Along a.", "y_axis": "Along b.", "z_axis": "Along c.",
        },
        "parameters": [numeric("a"), numeric("b"), numeric("c")],
    }


def future_geometry():
    """A non-prismatic geometry exercising every optional schema feature."""
    return {
        "geometry_type_id": "GLOB-GEO0105",
        "name": "segmented_ring_panel",
        "version": "0.3.1",
        "display_name": "Segmented Ring Panel",
        "description": "Synthetic panel of segment_count ring segments, used only for generator tests.",
        "reference_system": {
            "type": "right_handed_cartesian",
            "figure": {"path": "libraries/geometry/figures/generated/segmented_ring_panel.svg"},
            "origin": "Center O of the ring at z = 0.",
            "x_axis": "Radial direction toward the first segment.",
            "y_axis": "Tangential direction at the first segment.",
            "z_axis": "Axis of revolution.",
            "notes": "Angles are measured counterclockwise about z.",
            "segment_convention": "Segments are numbered counterclockwise; inner_radius may be zero.",
            "stacking_convention": {"order": "bottom_to_top", "gap": "panel_gap", "levels": [1, 2.5]},
            "profile_convention": {
                "plane": "x-y",
                "reentrant_corner": {"y": "inner_radius", "x": "0.5 * outer_radius"},
                "vertices_xy": [[0, 0], ["outer_radius", 0], ["outer_radius / 2", "inner_radius"]],
                "extrusion": {"axis": "z", "direction": "negative", "from": "panel_gap", "distance": "height"},
            },
        },
        "parameters": [
            numeric("outer_radius"),
            {"name": "inner_radius", "required": True, "type": "number", "unit": "mm",
             "description": "Inner radius; zero gives a solid disc.", "minimum": 0},
            {"name": "segment_count", "required": True, "type": "integer", "unit": "1",
             "description": "Number of segments.", "minimum": 1, "maximum": 12},
            {"name": "opening_angle", "required": False, "type": "number", "unit": "deg",
             "description": "Opening angle.", "exclusiveMinimum": 0, "exclusiveMaximum": 360,
             "default": 90.5},
            {"name": "panel_gap", "required": False, "type": "number", "unit": "mm",
             "description": "Signed gap between stacked panels."},
            numeric("height"),
            {"name": "edge_finish", "required": False, "type": "string",
             "enum": ["sawn", "cast_against_formwork"], "default": "sawn",
             "description": "Edge finish of each segment."},
        ],
        "derived_parameters": [
            {"name": "radial_width", "type": "number", "unit": "mm", "description": "Ring width.",
             "expression": "outer_radius - inner_radius", "exclusiveMinimum": 0},
            {"name": "angle_per_segment", "type": "number", "unit": "deg",
             "description": "Angle per segment.", "expression": "opening_angle / segment_count"},
            {"name": "nested_ratio", "type": "number", "unit": "1", "description": "Ratio.",
             "expression": "(outer_radius - (inner_radius - height)) / (2 * (height + panel_gap)) - 1",
             "minimum": 0, "exclusiveMaximum": 4},
        ],
        "geometric_constraints": [
            {"left": "inner_radius", "operator": "<", "right": "outer_radius"},
            {"left": "outer_radius - inner_radius", "operator": ">=", "right": "height / 10"},
            {"left": "segment_count * opening_angle", "operator": "<=", "right": "360"},
            {"left": "height", "operator": ">", "right": "0.25"},
        ],
    }


class Fixture:
    """Temporary schema and documentation directories."""

    def __init__(self, geometries, figures=True):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.schema, self.docs = base / "schema", base / "docs"
        (self.schema / "libraries/geometry/figures/generated").mkdir(parents=True)
        (self.docs / gen.FIGURE_DIR).mkdir(parents=True)
        self.library = {
            "metadata": {"version": "9.9.9", "status": "draft"},
            "version": "9.9.9",
            "global_conventions": {"default_length_unit": "mm",
                                   "geometry_type_identifier_pattern": "^GLOB-GEO[0-9]{4}$",
                                   "reference_system_convention": "Right-handed axes."},
            "geometries": {g["name"]: g for g in geometries},
        }
        self.write_library()
        if figures:
            for geometry in geometries:
                self.add_figure(geometry)

    def add_figure(self, geometry, pdf=None):
        svg = geometry["reference_system"]["figure"]["path"]
        stem = Path(svg).stem
        content = pdf or f"%PDF synthetic {stem}".encode()
        (self.schema / svg).write_text("<svg/>")
        (self.schema / svg).with_suffix(".pdf").write_bytes(content)
        (self.docs / gen.FIGURE_DIR / f"{stem}.pdf").write_bytes(content)

    def write_library(self, text=None):
        path = self.schema / gen.LIBRARY_PATH
        path.write_text(text if text is not None else json.dumps(self.library, indent=2))

    def build(self, commit=COMMIT_A, **kwargs):
        return gen.build(self.schema, self.docs, commit, gen.DEFAULT_REPOSITORY, **kwargs)

    def write(self, outputs):
        for path, data in outputs.items():
            target = self.docs / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

    def close(self):
        self.tmp.cleanup()


class FixtureCase(unittest.TestCase):
    def fixture(self, geometries, **kwargs):
        fixture = Fixture(geometries, **kwargs)
        self.addCleanup(fixture.close)
        return fixture


# --------------------------------------------------------------------------
# Expression rendering
# --------------------------------------------------------------------------

class ExpressionTests(unittest.TestCase):
    names = {"a", "b", "c", "long_name"}

    def test_precedence_and_associativity(self):
        cases = {
            "a - b - c": r"\texttt{a} - \texttt{b} - \texttt{c}",
            "a - (b - c)": r"\texttt{a} - \bigl(\texttt{b} - \texttt{c}\bigr)",
            "a - (b + c)": r"\texttt{a} - \bigl(\texttt{b} + \texttt{c}\bigr)",
            "(a + b) * c": r"\bigl(\texttt{a} + \texttt{b}\bigr) \cdot \texttt{c}",
            "a / b / c": r"\frac{\frac{\texttt{a}}{\texttt{b}}}{\texttt{c}}",
            "a / (b / c)": r"\frac{\texttt{a}}{\frac{\texttt{b}}{\texttt{c}}}",
            "0.5 * (a - 2 * b)": r"0.5\,\bigl(\texttt{a} - 2\,\texttt{b}\bigr)",
            "a * 2": r"\texttt{a} \cdot 2",
            "2 * 3": r"2 \cdot 3",
            "0 - 0.5 * a": r"0 - 0.5\,\texttt{a}",
            "12.50": "12.50",
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(gen.render_expression(source, self.names), expected)

    def test_rejects_expressions_outside_the_grammar(self):
        for source in ["-a", "a ^ 2", "sqrt(a)", "1.", ".5", "1e3", "a +", "(a", "a)", "unknown", "a b"]:
            with self.subTest(source=source), self.assertRaises(gen.GenerationError):
                gen.parse_expression(source, self.names)

    def test_rendered_latex_preserves_meaning(self):
        rng = random.Random(20261223)
        names = ["a", "b", "c", "long_name"]
        for _ in range(500):
            source = random_source(rng, names)
            node = gen.parse_expression(source, set(names))
            values = {name: Fraction(rng.randint(1, 97), rng.randint(1, 13)) for name in names}
            try:
                expected = ast_eval(node, values)
            except ZeroDivisionError:
                continue
            latex = gen.render_expression(source, set(names))
            with self.subTest(source=source, latex=latex):
                self.assertEqual(fraction_eval(latex_to_python(latex), values), expected)

    def test_line_breaking_preserves_meaning(self):
        names = [f"parameter_number_{i}" for i in range(8)]
        source = " + ".join(f"{n} * (parameter_number_0 - {names[-1]})" for n in names) + " - 3"
        node = gen.parse_expression(source, set(names))
        latex = gen.render_relation(r"\texttt{x}", 6, "=", gen.render_atoms(node))
        self.assertIn(r"\\", latex)
        right = latex.split("=", 1)[1]
        values = {n: Fraction(i + 2, 3) for i, n in enumerate(names)}
        self.assertEqual(fraction_eval(latex_to_python(right), values), ast_eval(node, values))


# --------------------------------------------------------------------------
# Catalog generation with synthetic libraries
# --------------------------------------------------------------------------

class CatalogTests(FixtureCase):
    def test_order_completeness_and_count(self):
        geometries = [box_geometry("GLOB-GEO0010", "zeta_block"), box_geometry("GLOB-GEO0002", "alpha_block"),
                      future_geometry(), box_geometry("GLOB-GEO0009", "middle_block")]
        fixture = self.fixture(geometries)
        outputs, manifest = fixture.build()
        catalog = outputs[gen.CATALOG_FILE].decode()
        inputs = re.findall(r"\\input\{geometries/([a-z0-9_]+)\}", catalog)
        self.assertEqual(inputs, ["alpha_block", "middle_block", "zeta_block", "segmented_ring_panel"])
        self.assertEqual(manifest["geometry_count"], 4)
        self.assertIn("documents the four geometry types", catalog)
        self.assertEqual(sorted(p for p in outputs if p.endswith(".tex") and p != gen.CATALOG_FILE),
                         sorted(f"geometries/{n}.tex" for n in inputs))
        for name in inputs:
            self.assertEqual(outputs[f"geometries/{name}.tex"].decode().count(rf"\label{{subsec:geometry_{name}}}"), 1)

    def test_reordering_json_entries_does_not_change_output(self):
        geometries = [box_geometry("GLOB-GEO0003", "c_block"), future_geometry(), box_geometry("GLOB-GEO0001", "a_block")]
        first = self.fixture(geometries)
        reordered = copy.deepcopy(list(reversed(geometries)))
        ring = next(g for g in reordered if g["name"] == "segmented_ring_panel")
        ring["reference_system"] = dict(reversed(list(ring["reference_system"].items())))
        ring["reference_system"]["profile_convention"]["reentrant_corner"] = {"x": "0.5 * outer_radius", "y": "inner_radius"}
        second = self.fixture(reordered)
        (out_a, manifest_a), (out_b, manifest_b) = first.build(), second.build()
        # The LaTeX is identical; only the recorded hash of the reordered JSON file differs.
        self.assertEqual({k: v for k, v in out_a.items() if k != gen.MANIFEST_FILE},
                         {k: v for k, v in out_b.items() if k != gen.MANIFEST_FILE})
        for manifest in (manifest_a, manifest_b):
            manifest["source"].pop("library_sha256")
            manifest.pop("input_fingerprint")
        self.assertEqual(manifest_a, manifest_b)

    def test_generation_is_deterministic(self):
        fixture = self.fixture([future_geometry(), box_geometry("GLOB-GEO0001", "a_block")])
        self.assertEqual(fixture.build()[0], fixture.build()[0])

    def test_future_geometry_is_rendered_without_loss(self):
        fixture = self.fixture([future_geometry()])
        outputs, _ = fixture.build()
        tex = outputs["geometries/segmented_ring_panel.tex"].decode()
        expected_fragments = [
            r"\texttt{GLOB-GEO0105}", r"\texttt{0.3.1}", "Segmented Ring Panel",
            r"{./figs/geometries/segmented_ring_panel.pdf}", r"\label{fig:segmented_ring_panel}",
            "Center O of the ring at z = 0.", "Axis of revolution.", "Angles are measured counterclockwise",
            r"\item[Segment convention.]", r"\texttt{inner\_radius} may be zero",
            r"\item[Stacking convention.]", r"\item[\texttt{order}] bottom", r"\item[\texttt{levels}]", "$2.5$",
            r"local $x$--$y$ plane", r"$x = 0.5\,\texttt{outer\_radius}$, $y = \texttt{inner\_radius}$",
            r"$\frac{\texttt{outer\_radius}}{2}$", r"negative $z$ direction from $z = \texttt{panel\_gap}$",
            r"distance $\texttt{height}$",
            "seven independent parameters, of which four are required and three are optional",
            r"\textit{Type:} \texttt{integer}", r"\texttt{1} (dimensionless)", r"\texttt{deg}",
            r"\mbox{$1 \leq \texttt{segment\_count} \leq 12$}",
            r"\mbox{$0 < \texttt{opening\_angle} < 360$}", r"\textit{Default:} $90.5$",
            r"\mbox{$\texttt{inner\_radius} \geq 0$}",
            r"\item[\texttt{panel\_gap}] Signed gap between stacked panels.\\", "no numerical bounds declared",
            r"categorical (\texttt{string})", r"\texttt{sawn}, \texttt{cast\_against\_formwork}",
            r"\textit{Default:} \texttt{sawn}",
            "three derived parameters",
            r"\texttt{radial\_width} &= \texttt{outer\_radius} - \texttt{inner\_radius}",
            r"\frac{\texttt{opening\_angle}}{\texttt{segment\_count}}",
            r"\mbox{$0 \leq \texttt{nested\_ratio} < 4$}",
            "four geometric constraints",
            r"\texttt{inner\_radius} &< \texttt{outer\_radius}",
            r"\texttt{outer\_radius} - \texttt{inner\_radius} &\geq \frac{\texttt{height}}{10}",
            r"\texttt{segment\_count} \cdot \texttt{opening\_angle} &\leq 360",
            r"\texttt{height} &> 0.25",
        ]
        for fragment in expected_fragments:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, tex)
        nested = re.search(r"\\texttt\{nested\\_ratio\} &= (.*)", tex).group(1)
        node = gen.parse_expression(future_geometry()["derived_parameters"][2]["expression"],
                                    {"outer_radius", "inner_radius", "height", "panel_gap"})
        values = {"outer_radius": 50, "inner_radius": 7, "height": Fraction(9, 2), "panel_gap": -1}
        self.assertEqual(fraction_eval(latex_to_python(nested), values), ast_eval(node, values))

    def test_optional_sections_absent(self):
        outputs, _ = self.fixture([box_geometry("GLOB-GEO0001", "a_block")]).build()
        tex = outputs["geometries/a_block.tex"].decode()
        self.assertIn("No derived parameters are defined.", tex)
        self.assertIn("No geometric constraints are defined", tex)
        self.assertIn("three independent parameters, all required", tex)
        self.assertNotIn("Profile convention", tex)

    def test_rejects_unsupported_or_inconsistent_definitions(self):
        mutations = {
            "unknown geometry field": lambda g: g.update(colour="red"),
            "unknown parameter field": lambda g: g["parameters"][0].update(step=1),
            "unknown reference field": lambda g: g["reference_system"].update(sketch="x"),
            "categorical in expression": lambda g: g.update(derived_parameters=[
                {"name": "d", "type": "number", "unit": "mm", "description": "D.", "expression": "edge_finish"}]),
            "unary minus": lambda g: g.update(geometric_constraints=[{"left": "-height", "operator": "<", "right": "0"}]),
            "unknown operator": lambda g: g.update(geometric_constraints=[{"left": "height", "operator": "==", "right": "1"}]),
            "duplicate name": lambda g: g["parameters"].append(numeric("height")),
            "categorical without enum": lambda g: g["parameters"][-1].pop("enum"),
        }
        for label, mutate in mutations.items():
            with self.subTest(label=label):
                geometry = future_geometry()
                mutate(geometry)
                with self.assertRaises(gen.GenerationError):
                    self.fixture([geometry]).build()

    def test_rejects_duplicate_identifiers_and_mismatched_keys(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block"), box_geometry("GLOB-GEO0001", "b_block")])
        with self.assertRaisesRegex(gen.GenerationError, "duplicate geometry_type_id"):
            fixture.build()
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        fixture.library["geometries"] = {"other": fixture.library["geometries"]["a_block"]}
        fixture.write_library()
        with self.assertRaisesRegex(gen.GenerationError, "does not match its name"):
            fixture.build()

    def test_requires_full_commit(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        with self.assertRaises(gen.GenerationError):
            fixture.build(commit="main")


class FigureTests(FixtureCase):
    def test_missing_documentation_pdf_fails(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        (fixture.docs / gen.FIGURE_DIR / "a_block.pdf").unlink()
        with self.assertRaisesRegex(gen.GenerationError, "is missing"):
            fixture.build()

    def test_inconsistent_documentation_pdf_fails(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        (fixture.docs / gen.FIGURE_DIR / "a_block.pdf").write_bytes(b"%PDF stale")
        with self.assertRaisesRegex(gen.GenerationError, "differs from the authoritative"):
            fixture.build()

    def test_sync_figures_copies_authoritative_pdf(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        (fixture.docs / gen.FIGURE_DIR / "a_block.pdf").write_bytes(b"%PDF stale")
        outputs, manifest = fixture.build(sync_figures=True)
        self.assertEqual((fixture.docs / gen.FIGURE_DIR / "a_block.pdf").read_bytes(), b"%PDF synthetic a_block")
        self.assertEqual(manifest["geometries"][0]["figure_pdf"], "figs/geometries/a_block.pdf")

    def test_missing_authoritative_companion_pdf_fails(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        (fixture.schema / "libraries/geometry/figures/generated/a_block.pdf").unlink()
        with self.assertRaisesRegex(gen.GenerationError, "companion PDF"):
            fixture.build()

    def test_missing_authoritative_svg_fails(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        (fixture.schema / "libraries/geometry/figures/generated/a_block.svg").unlink()
        with self.assertRaisesRegex(gen.GenerationError, "does not exist"):
            fixture.build()

    def test_ambiguous_or_invalid_figure_paths_fail(self):
        first, second = box_geometry("GLOB-GEO0001", "a_block"), box_geometry("GLOB-GEO0002", "b_block")
        second["reference_system"]["figure"]["path"] = first["reference_system"]["figure"]["path"]
        with self.assertRaisesRegex(gen.GenerationError, "declared by both"):
            self.fixture([first, second]).build()
        third = box_geometry("GLOB-GEO0003", "c_block")
        other = box_geometry("GLOB-GEO0004", "d_block")
        other["reference_system"]["figure"]["path"] = "libraries/other/c_block.svg"
        fixture = self.fixture([third])
        fixture.library["geometries"]["d_block"] = other
        (fixture.schema / "libraries/other").mkdir(parents=True)
        fixture.add_figure(other)
        fixture.write_library()
        with self.assertRaisesRegex(gen.GenerationError, "same documentation PDF"):
            fixture.build()
        for path in ["../a.svg", "/abs/a.svg", "libraries/a.png"]:
            geometry = box_geometry("GLOB-GEO0001", "a_block")
            geometry["reference_system"]["figure"]["path"] = path
            with self.subTest(path=path), self.assertRaises(gen.GenerationError):
                self.fixture([geometry], figures=False).build()


class ProvenanceAndCliTests(FixtureCase):
    def run_cli(self, fixture, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gen.main(["--schema-dir", str(fixture.schema), "--docs-dir", str(fixture.docs), *args])
        return code, out.getvalue() + err.getvalue()

    def test_manifest_records_immutable_source(self):
        outputs, manifest = self.fixture([box_geometry("GLOB-GEO0001", "a_block")]).build()
        self.assertEqual(manifest["source"]["commit"], COMMIT_A)
        self.assertEqual(json.loads(outputs[gen.MANIFEST_FILE]), manifest)
        self.assertIn(f"civita-network/civita-schema@{COMMIT_A}", outputs["geometries/a_block.tex"].decode())
        self.assertIn(f"tree/{COMMIT_A}", outputs[gen.CATALOG_FILE].decode())

    def test_unchanged_inputs_preserve_recorded_commit(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        first, manifest = fixture.build(COMMIT_A)
        same, kept = fixture.build(COMMIT_B, previous_manifest=manifest, preserve_unchanged=True)
        self.assertEqual(kept["source"]["commit"], COMMIT_A)
        self.assertEqual(first, same)
        fixture.library["geometries"]["a_block"]["description"] = "Changed."
        fixture.write_library()
        _, changed = fixture.build(COMMIT_B, previous_manifest=manifest, preserve_unchanged=True)
        self.assertEqual(changed["source"]["commit"], COMMIT_B)

    def test_check_detects_out_of_date_and_unexpected_files(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        self.assertEqual(self.run_cli(fixture, "--source-commit", COMMIT_A)[0], 0)
        self.assertEqual(self.run_cli(fixture, "--source-commit", COMMIT_A, "--check")[0], 0)
        target = fixture.docs / "geometries/a_block.tex"
        target.write_text(target.read_text() + "% manual edit\n")
        code, message = self.run_cli(fixture, "--source-commit", COMMIT_A, "--check")
        self.assertEqual(code, 1)
        self.assertIn("out of date", message)
        self.run_cli(fixture, "--source-commit", COMMIT_A)
        (fixture.docs / "geometries/extra.tex").write_text("manual")
        code, message = self.run_cli(fixture, "--source-commit", COMMIT_A, "--check")
        self.assertEqual(code, 1)
        self.assertIn("unexpected file geometries/extra.tex", message)

    def test_write_refuses_to_overwrite_or_delete_manual_files(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block")])
        (fixture.docs / "geometries").mkdir()
        (fixture.docs / "geometries/a_block.tex").write_text("manual entry")
        code, message = self.run_cli(fixture, "--source-commit", COMMIT_A)
        self.assertEqual(code, 1)
        self.assertIn("not a generated catalog file", message)
        self.assertEqual((fixture.docs / "geometries/a_block.tex").read_text(), "manual entry")

    def test_stale_generated_entries_are_removed(self):
        fixture = self.fixture([box_geometry("GLOB-GEO0001", "a_block"), box_geometry("GLOB-GEO0002", "b_block")])
        self.run_cli(fixture, "--source-commit", COMMIT_A)
        del fixture.library["geometries"]["b_block"]
        fixture.write_library()
        self.assertEqual(self.run_cli(fixture, "--source-commit", COMMIT_A)[0], 0)
        self.assertFalse((fixture.docs / "geometries/b_block.tex").exists())


# --------------------------------------------------------------------------
# Committed documentation
# --------------------------------------------------------------------------

def active_sources(path: Path, seen=None) -> list[Path]:
    """main.tex and every file it inputs, up to the first \\end{document}."""
    seen = seen if seen is not None else []
    text = path.read_text(encoding="utf-8")
    if path.name == "main.tex":
        text = text.split(r"\end{document}", 1)[0]
    text = "\n".join(line.split("%", 1)[0] if not line.lstrip().startswith("%") else "" for line in text.splitlines())
    seen.append(path)
    for name in re.findall(r"\\(?:input|include)\{([^}]+)\}", text):
        child = ROOT / (name if name.endswith(".tex") else name + ".tex")
        if child not in seen:
            active_sources(child, seen)
    return seen


class CommittedCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / gen.MANIFEST_FILE).read_text())
        cls.catalog = (ROOT / gen.CATALOG_FILE).read_text()

    def test_appendix_includes_generated_catalog_only(self):
        appendix = (ROOT / "Appendix-A.tex").read_text()
        self.assertIn(r"\input{geometries/catalog}", appendix)
        self.assertEqual(re.findall(r"\\input\{geometries/(?!catalog\})", appendix), [])

    def test_catalog_matches_manifest(self):
        inputs = re.findall(r"\\input\{geometries/([a-z0-9_]+)\}", self.catalog)
        names = [entry["name"] for entry in self.manifest["geometries"]]
        self.assertEqual(inputs, names)
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(self.manifest["geometry_count"], len(names))
        ids = [entry["geometry_type_id"] for entry in self.manifest["geometries"]]
        self.assertEqual(ids, sorted(ids, key=lambda gid: int(gid[8:])))
        self.assertIn(f"documents the {gen.count_word(len(names))} geometry types", self.catalog)
        files = {p.name for p in (ROOT / "geometries").iterdir()}
        self.assertEqual(files, {f"{n}.tex" for n in names} | {"catalog.tex", "catalog_manifest.json"})

    def test_entries_have_stable_labels_identifiers_and_figures(self):
        for entry in self.manifest["geometries"]:
            name = entry["name"]
            tex = (ROOT / entry["latex"]).read_text()
            with self.subTest(name=name):
                self.assertTrue(tex.startswith(gen.GENERATED_MARKER))
                self.assertIn(self.manifest["source"]["commit"], tex)
                self.assertIn(rf"\label{{subsec:geometry_{name}}}", tex)
                self.assertIn(rf"\label{{fig:{name}}}", tex)
                self.assertIn(rf"\texttt{{{entry['geometry_type_id']}}}", tex)
                self.assertIn(rf"\textbf{{Version:}} \texttt{{{entry['version']}}}", tex)
                self.assertIn(f"{{./{entry['figure_pdf']}}}", tex)
                pdf = ROOT / entry["figure_pdf"]
                self.assertTrue(pdf.is_file())
                self.assertEqual(gen.sha256(pdf.read_bytes()), entry["figure_pdf_sha256"])
                self.assertEqual(gen.sha256(tex.encode()), entry["latex_sha256"])

    def test_source_revision_is_immutable(self):
        self.assertRegex(self.manifest["source"]["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(self.manifest["source"]["library_path"], gen.LIBRARY_PATH)

    def test_no_duplicate_labels_in_active_document(self):
        labels = {}
        for path in active_sources(ROOT / "main.tex"):
            text = "\n".join(l.split("%", 1)[0] for l in path.read_text(encoding="utf-8").split(r"\end{document}", 1)[0].splitlines())
            for label in re.findall(r"\\label\{([^}]+)\}", text):
                labels.setdefault(label, []).append(path.name)
        duplicates = {label: files for label, files in labels.items() if len(files) > 1}
        self.assertEqual(duplicates, {})

    def test_active_inputs_and_graphics_exist(self):
        for path in active_sources(ROOT / "main.tex"):
            text = path.read_text(encoding="utf-8").split(r"\end{document}", 1)[0]
            text = "\n".join(l.split("%", 1)[0] for l in text.splitlines())
            for graphic in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\s*\{([^}]+)\}", text):
                with self.subTest(source=path.name, graphic=graphic):
                    self.assertTrue((ROOT / graphic).is_file())


@unittest.skipUnless(SCHEMA_DIR, "set CIVITA_SCHEMA_DIR to a civita-schema checkout")
class AuthoritativeLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = Path(SCHEMA_DIR).resolve()
        cls.library = json.loads((cls.schema / gen.LIBRARY_PATH).read_text())
        cls.manifest = json.loads((ROOT / gen.MANIFEST_FILE).read_text())

    def test_regression_geometries_present(self):
        by_id = {g["geometry_type_id"]: name for name, g in self.library["geometries"].items()}
        for gid, name in REGRESSION.items():
            with self.subTest(gid=gid):
                self.assertEqual(by_id.get(gid), name)

    def test_every_authoritative_geometry_is_documented_exactly_once(self):
        documented = [entry["geometry_type_id"] for entry in self.manifest["geometries"]]
        self.assertEqual(sorted(documented), sorted(g["geometry_type_id"] for g in self.library["geometries"].values()))
        for name, geometry in self.library["geometries"].items():
            entry = next(e for e in self.manifest["geometries"] if e["name"] == name)
            tex = (ROOT / entry["latex"]).read_text()
            with self.subTest(name=name):
                self.assertEqual(entry["version"], geometry["version"])
                reference = geometry["reference_system"]
                names = {p["name"] for p in geometry["parameters"]} | {d["name"] for d in geometry.get("derived_parameters", [])}
                for key in ("origin", "x_axis", "y_axis", "z_axis"):
                    self.assertIn(gen.prose(reference[key], names), tex)
                for parameter in geometry["parameters"]:
                    self.assertIn(rf"\item[\texttt{{{gen.escape(parameter['name'])}}}]", tex)
                    self.assertIn(gen.prose(parameter["description"], names), tex)
                self.assertEqual(tex.count(r"\textit{Status:} required"), sum(p["required"] for p in geometry["parameters"]))
                self.assertEqual(tex.count(r"\textit{Status:} optional"), sum(not p["required"] for p in geometry["parameters"]))
                numeric = {p["name"] for p in geometry["parameters"] if p["type"] in ("number", "integer")}
                for constraint in geometry.get("geometric_constraints", []):
                    self.assertIn(gen.render_constraint(constraint, numeric, name), tex)
                for derived in geometry.get("derived_parameters", []):
                    self.assertIn(rf"\item[\texttt{{{gen.escape(derived['name'])}}}]", tex)

    def test_i_section_prism_details(self):
        tex = (ROOT / "geometries/i_section_prism.tex").read_text()
        self.assertIn("nine independent parameters, all required", tex)
        self.assertIn("two derived parameters", tex)
        self.assertIn("three geometric constraints", tex)
        for name in ("top_transition_height", "bottom_transition_height"):
            self.assertIn(rf"\mbox{{$\texttt{{{gen.escape(name)}}} \geq 0$}}", tex)
        self.assertEqual(tex.count(r"\textit{Admissible range:} \mbox{$\texttt"), 9)
        self.assertEqual(tex.count(" > 0$}") , 7 + 2)  # seven positive inputs, two positive derived values
        self.assertIn(r"local $y$--$z$ plane", tex)
        self.assertIn(r"extruded along the positive $x$ direction from $x = 0$ over the distance $\texttt{length}$", tex)
        self.assertEqual(len(re.findall(r"^\d+ & \$", tex, re.M)), 12)

    def test_committed_catalog_matches_regeneration(self):
        """Equivalent to --check when the checkout is at the recorded commit."""
        commit = self.manifest["source"]["commit"]
        outputs, _ = gen.build(self.schema, ROOT, commit, self.manifest["source"]["repository"])
        for path, data in outputs.items():
            with self.subTest(path=path):
                self.assertEqual((ROOT / path).read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
