"""Tests for scripts/generate_reinforcement_catalog.py and the committed Reinforcement Library Catalog.

Run from the repository root:

    CIVITA_SCHEMA_DIR=../civita-schema python3 -m unittest discover -s tests -v

Tests that need the authoritative Reinforcement Library are skipped when
CIVITA_SCHEMA_DIR is not set. All other tests use synthetic libraries that are
never added to the authoritative library.
"""

from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_reinforcement_catalog as gen  # noqa: E402

COMMIT_A = "a" * 40
COMMIT_B = "b" * 40
SCHEMA_DIR = os.environ.get("CIVITA_SCHEMA_DIR")
CATALOG_URL = "https://github.com/civita-network/civita-documentation/blob/main/reinforcement_catalog.pdf"

# Regression set: reinforcement types approved when the generator was introduced.
REGRESSION = {
    "GLOB-REINF0001": "longitudinal_bar_layer",
    "GLOB-REINF0002": "stirrup_set",
    "GLOB-REINF0003": "crosstie_set",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def plain(latex: str) -> str:
    """Undo the generator's escaping, for comparison with the stored text."""
    text = latex
    text = re.sub(r"\\texttt\{((?:[^{}]|\{\})*)\}", lambda m: m.group(1), text)
    for token, value in ((r"\allowbreak{}", ""), (r"-{}", "-"), (r"\_", "_"), (r"\textless{}", "<"),
                         (r"\textgreater{}", ">"), (r"\textasciicircum{}", "^"), (r"\textpm{}", "\u00b1"),
                         (r"\textbar{}", "|"), (r"\&", "&"), (r"\%", "%"), (r"\#", "#"), (r"\$", "$"),
                         (r"\{", "{"), (r"\}", "}")):
        text = text.replace(token, value)
    text = re.sub(r"\\char(\d+)\{\}", lambda m: chr(int(m.group(1))), text)
    text = text.replace("'", "\u2019")
    return re.sub(r"\s+", " ", text)


def normalized(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("'", "\u2019"))


# --------------------------------------------------------------------------
# Synthetic fixture
# --------------------------------------------------------------------------

def figure_record(key: str, stem: str) -> dict:
    base = "libraries/reinforcements/figures"
    return {"title": f"Synthetic {key}", "path": f"{base}/generated/{stem}.svg",
            "pdf_path": f"{base}/generated/{stem}.pdf", "source_path": f"{base}/tikz/{stem}.tex",
            "supporting_sources": [f"{base}/tikz/style.tex"]}


def synthetic_library() -> dict:
    section = [
        {"name": "bar_designation", "type": "string", "minLength": 1, "required": False,
         "description": "Key in libraries/reinforcements/bar_designations.json."},
        {"name": "bar_nominal_diameter", "type": "number", "unit": "mm", "required": False,
         "exclusiveMinimum": 0, "description": "Nominal diameter D."},
        {"name": "bar_nominal_area", "type": "number", "unit": "mm2", "required": False,
         "exclusiveMinimum": 0, "description": "Nominal area A."},
    ]
    one_of = {"oneOf": [{"required": ["bar_designation"]}, {"required": ["bar_nominal_diameter"]},
                        {"required": ["bar_nominal_area"]}]}
    return {
        "metadata": {"id": "synthetic", "title": "Synthetic", "version": "0.1.0", "status": "draft",
                     "description": "Synthetic library for tests.", "type": "library",
                     "repository": "https://github.com/civita-network/civita-schema"},
        "library_name": "Synthetic", "version": "0.1.0", "description": "Synthetic.",
        "global_conventions": {"coordinate_system_type": "right_handed_cartesian", "default_length_unit": "mm",
                               "reference_system_convention": "Use the host geometry axes."},
        "reinforcements": {
            "beta_set": {
                "reinforcement_type_id": "GLOB-REINF0002", "name": "beta_set", "version": "1.0.0",
                "status": "draft", "display_name": "Beta Set", "reinforcement_category": "internal",
                "description": "Synthetic set with a nested hook and P_1 notation.",
                "reference_system": {"type": "right_handed_cartesian", "source": "Host axes; start_x locates P_1.",
                                     "figures": {"beta": figure_record("beta", "beta_set")}},
                "parameters": [
                    {"name": "start_x", "type": "number", "unit": "mm", "required": True,
                     "description": "Coordinate of P_1."},
                    {"name": "piece_count", "type": "integer", "unit": "1", "required": True, "minimum": 1,
                     "description": "Number of pieces."},
                    {"name": "piece_spacing", "type": "number", "unit": "mm", "required": False,
                     "exclusiveMinimum": 0, "description": "Pitch p."},
                    {"name": "angle", "type": "number", "unit": "deg", "required": False, "minimum": 0,
                     "exclusiveMaximum": 360, "default": 0, "description": "Rotation. Default 0."},
                    *section,
                    {"name": "end_1", "type": "object", "required": True, "description": "Hook at end_1."},
                ],
                "parameter_constraints": {
                    "properties": {"end_1": {"type": "object", "additionalProperties": False,
                                             "required": ["hook_angle"],
                                             "properties": {"hook_angle": {"enum": [90, 135]},
                                                            "hook_tail_length": {"type": "number",
                                                                                 "exclusiveMinimum": 0}}}},
                    "allOf": [one_of,
                              {"if": {"properties": {"piece_count": {"minimum": 2}}, "required": ["piece_count"]},
                               "then": {"required": ["piece_spacing"]},
                               "else": {"properties": {"piece_spacing": False}}}]},
                "validation_conventions": "Use tau=max(1e-8 mm, 1e-6 * D) and g <= tau.",
                "reconstruction": ["P_i=P_1+(i-1)*piece_spacing*n.", "Sweep D/2 \u00b1 offsets."],
                "derived_parameters": [{"name": "set_extent", "unit": "mm", "definition": "(N-1)*p+D."}],
                "geometric_constraints": ["Require p>D for N>1."],
                "cross_record_constraints": ["During cross-record validation: check cover."],
                "draft_review_notes": ["Provisional."],
            },
            "alpha_layer": {
                "reinforcement_type_id": "GLOB-REINF0001", "name": "alpha_layer", "version": "1.0.0",
                "status": "draft", "display_name": "Alpha Layer",
                "description": "Synthetic layer with an array parameter.",
                "reference_system": {"type": "right_handed_cartesian", "source": "Host axes.",
                                     "figures": {"one": figure_record("one", "alpha_layer_one"),
                                                 "two": figure_record("two", "alpha_layer_two")}},
                "parameters": [
                    {"name": "bar_count", "type": "integer", "unit": "1", "required": True, "minimum": 1,
                     "description": "Number of bars."},
                    {"name": "bar_direction", "type": "string", "required": True, "enum": ["x", "y", "z"],
                     "description": "Axis."},
                    {"name": "spacing_direction", "type": "string", "required": False, "enum": ["x", "y", "z"],
                     "description": "Repetition axis."},
                    {"name": "rebar_bent", "type": "boolean", "required": True, "description": "Bent flag."},
                    {"name": "unbonded_segments", "type": "array", "required": False,
                     "description": "Intervals.",
                     "items": {"type": "object", "additionalProperties": False,
                               "required": ["start_distance"],
                               "properties": {"start_distance": {"type": "number", "minimum": 0,
                                                                 "description": "From the reference start."}}}},
                    *section,
                ],
                "parameter_constraints": {"allOf": [
                    one_of,
                    {"if": {"properties": {"bar_direction": {"const": "x"}}, "required": ["bar_direction"]},
                     "then": {"properties": {"spacing_direction": {"not": {"const": "x"}}}}, "else": {}}]},
                "derived_parameters": [{"name": "layer_width", "unit": "mm", "definition": "D for one bar."}],
            },
        },
        "validation_conventions": {"structural": "Validate against reinforcement_library.schema.json.",
                                   "semantic": "Use validateReinforcementInstance in "
                                               "scripts/reinforcement_library_validation.mjs."},
    }


def synthetic_standard() -> dict:
    return {
        "metadata": {"version": "1.0.0", "status": "draft"},
        "coordinate_system": {"source": "Host axes.", "requirement": "Use the host origin."},
        "layout": {"requirement": "Use one 2 by 2 sheet."},
        "views": {"view_3d": {"type": "axonometric", "panel": {"title": "(a) 3D View"}},
                  "view_xy": {"type": "orthographic", "panel": {"title": "(b) x-y View"},
                              "viewing_direction": [0, 0, -1]}},
        "geometry_representation": {"host": "Dashed.", "reinforcement": "Solid.",
                                    "example_host": "The alpha_layer and beta_set series use a prism."},
        "scope": {"radius_conventions": "Known radius."},
        "tikz_implementation": {"compilation": "Unsuitable for measurement."},
    }


class Fixture:
    def __init__(self, base: Path):
        self.schema = base / "schema"
        self.docs = base / "docs"
        self.library = synthetic_library()
        self.standard = synthetic_standard()
        self.notes = None
        self.write_all()

    def figure_stems(self, library=None):
        library = library or self.library
        return [Path(f["pdf_path"]).stem for e in library["reinforcements"].values()
                for f in e["reference_system"]["figures"].values()]

    def write_all(self):
        base = self.schema / gen.LIBRARY_DIR
        (base / "figures/generated").mkdir(parents=True, exist_ok=True)
        (self.docs / gen.FIGURE_DIR).mkdir(parents=True, exist_ok=True)
        integrity = {}
        for stem in self.figure_stems():
            pdf, svg = f"%PDF-1.5 {stem}".encode(), f"<svg>{stem}</svg>".encode()
            (base / f"figures/generated/{stem}.pdf").write_bytes(pdf)
            (base / f"figures/generated/{stem}.svg").write_bytes(svg)
            (self.docs / gen.FIGURE_DIR / f"{stem}.pdf").write_bytes(pdf)
            integrity[stem] = {"source_sha256": "0" * 64, "pdf_sha256": sha(pdf), "svg_sha256": sha(svg)}
        self.write_json(self.schema / gen.INTEGRITY_PATH, integrity)
        self.write_library()
        self.write_json(self.schema / gen.STANDARD_PATH, self.standard)

    def write_library(self, library=None):
        self.write_json(self.schema / gen.LIBRARY_PATH, library or self.library)

    def write_notes(self, notes):
        self.write_json(self.docs / gen.NOTES_FILE, notes)

    @staticmethod
    def write_json(path: Path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def build(self, commit=COMMIT_A, **kwargs):
        return gen.build(self.schema, self.docs, commit, gen.DEFAULT_REPOSITORY, **kwargs)

    def run(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gen.main(["--schema-dir", str(self.schema), "--docs-dir", str(self.docs),
                             "--source-commit", COMMIT_A, *args])
        return code, out.getvalue() + err.getvalue()


class FixtureCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.fx = Fixture(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def assertGenerationError(self, fragment, **kwargs):
        with self.assertRaises(gen.GenerationError) as context:
            self.fx.build(**kwargs)
        self.assertIn(fragment, str(context.exception))


# --------------------------------------------------------------------------
# Rendering and agreement with the source JSON
# --------------------------------------------------------------------------

class CatalogTests(FixtureCase):
    def test_order_completeness_and_count(self):
        outputs, manifest = self.fx.build()
        self.assertEqual([e["name"] for e in manifest["reinforcements"]], ["alpha_layer", "beta_set"])
        self.assertEqual(manifest["reinforcement_count"], 2)
        self.assertEqual(manifest["figure_count"], 3)
        catalog = outputs[gen.CATALOG_FILE].decode()
        self.assertLess(catalog.index(r"\input{reinforcements/alpha_layer}"),
                        catalog.index(r"\input{reinforcements/beta_set}"))
        self.assertIn("two reinforcement types", catalog)
        self.assertEqual(set(outputs), {gen.CATALOG_FILE, gen.MANIFEST_FILE, "reinforcements/alpha_layer.tex",
                                        "reinforcements/beta_set.tex"})

    def test_generation_is_deterministic(self):
        first, _ = self.fx.build()
        second, _ = self.fx.build()
        self.assertEqual(first, second)

    def test_reordering_json_entries_does_not_change_output(self):
        first, _ = self.fx.build()
        library = copy.deepcopy(self.fx.library)
        library["reinforcements"] = dict(reversed(list(library["reinforcements"].items())))
        library["global_conventions"] = dict(reversed(list(library["global_conventions"].items())))
        self.fx.write_library(library)
        second, _ = self.fx.build()
        # The manifest records the checksum of the (reordered) source file; every LaTeX output is identical.
        first.pop(gen.MANIFEST_FILE), second.pop(gen.MANIFEST_FILE)
        self.assertEqual(first, second)

    def test_stored_text_and_parameters_agree_with_the_source(self):
        outputs, _ = self.fx.build()
        for name, entry in self.fx.library["reinforcements"].items():
            tex = outputs[f"reinforcements/{name}.tex"].decode()
            text = plain(tex)
            self.assertIn(entry["reinforcement_type_id"], text)
            self.assertIn(rf"\label{{subsec:reinforcement_{name}}}", tex)
            stored = [entry["description"], entry["reference_system"]["source"]]
            stored += [entry.get("validation_conventions")] if "validation_conventions" in entry else []
            for key in ("reconstruction", "geometric_constraints", "cross_record_constraints",
                        "draft_review_notes", "section_resolution"):
                stored += entry.get(key, [])
            stored += [d["definition"] for d in entry.get("derived_parameters", [])]
            for parameter in entry["parameters"]:
                stored.append(parameter["description"])
                self.assertIn(rf"\item[\texttt{{{gen.escape_tt(parameter['name'])}}}]", tex)
                if "unit" in parameter:
                    self.assertIn(gen.tt(parameter["unit"]), tex)
                for value in parameter.get("enum", []):
                    self.assertIn(gen.render_value(value), tex)
            for item in stored:
                self.assertIn(normalized(item), text, f"{name}: stored text not reproduced: {item}")
            for key, figure in entry["reference_system"]["figures"].items():
                self.assertIn(rf"\label{{fig:reinforcement_{name}_{key}}}", tex)
                self.assertIn(f"{{./{gen.FIGURE_DIR}/{Path(figure['pdf_path']).name}}}", tex)
                self.assertIn(figure["title"], tex)

    def test_bounds_defaults_nested_fields_and_constraints(self):
        outputs, _ = self.fx.build()
        beta = outputs["reinforcements/beta_set.tex"].decode()
        self.assertIn(r"\mbox{$0 \leq \texttt{angle} < 360$}", beta)
        self.assertIn(r"\textit{Default:} $0$", beta)
        self.assertIn(r"\item[\texttt{hook\_\allowbreak{}angle}]", beta)
        self.assertIn(r"$90$, $135$", beta)
        self.assertIn(r"No other fields are admitted", beta)
        self.assertIn("Exactly one of", beta)
        self.assertIn(r"is supplied and \mbox{$\texttt{piece\_\allowbreak{}count} \geq 2$}: "
                      r"\texttt{piece\_\allowbreak{}spacing} is required. Otherwise: "
                      r"\texttt{piece\_\allowbreak{}spacing} must be omitted.", beta)
        alpha = outputs["reinforcements/alpha_layer.tex"].decode()
        self.assertIn(r"is supplied and equals \texttt{x}: \texttt{spacing\_\allowbreak{}direction} must not be "
                      r"\texttt{x}.", alpha)
        self.assertNotIn("Otherwise", alpha.split("Parameter constraints")[1].split("Derived")[0])
        self.assertIn(r"Each element is an object with the following fields.", alpha)
        self.assertIn(r"\textit{Type:} \texttt{boolean}", alpha)
        self.assertNotIn(r"\textit{Default:}", alpha)

    def test_identifiers_only_known_names_in_typewriter(self):
        outputs, _ = self.fx.build()
        beta = outputs["reinforcements/beta_set.tex"].decode()
        self.assertIn(r"P\_1", beta)  # notation, not a parameter
        self.assertNotIn(r"\texttt{P\_", beta)
        self.assertIn(r"\texttt{start\_\allowbreak{}x} locates", beta)
        catalog = outputs[gen.CATALOG_FILE].decode()
        self.assertIn(r"\texttt{validate\allowbreak{}Reinforcement\allowbreak{}Instance}", catalog)
        self.assertIn(r"\texttt{scripts/\allowbreak{}reinforcement\_\allowbreak{}library\_\allowbreak{}"
                      r"validation.\allowbreak{}mjs}", catalog)
        self.assertIn(r"\texttt{alpha\_\allowbreak{}layer}", catalog)

    def test_catalog_reproduces_conventions_and_figure_standard(self):
        outputs, _ = self.fx.build()
        catalog = plain(outputs[gen.CATALOG_FILE].decode())
        for value in self.fx.library["global_conventions"].values():
            self.assertIn(value, catalog)
        for value in self.fx.library["validation_conventions"].values():
            self.assertIn(value, catalog)
        for group, field in gen.STANDARD_FIELDS:
            self.assertIn(self.fx.standard[group][field], catalog)
        self.assertIn("(b) x-y View", catalog)

    def test_no_documentation_note_without_notes_file(self):
        outputs, manifest = self.fx.build()
        self.assertFalse(any("civitadocnote" in data.decode() for data in outputs.values()
                             if not isinstance(data, dict)))
        self.assertIsNone(manifest["documentation_notes"]["file"])

    def test_documentation_notes_are_marked_and_validated(self):
        self.fx.write_notes({"description": "x", "entries": {
            "alpha_layer": {"overview": "Read start_x carefully.", "figures": {"two": "Second figure."}}}})
        outputs, manifest = self.fx.build()
        alpha = outputs["reinforcements/alpha_layer.tex"].decode()
        self.assertEqual(alpha.count(r"\begin{civitadocnote}"), 2)
        self.assertIn("Second figure.", alpha)
        self.assertEqual(manifest["reinforcements"][0]["documentation_notes"], ["figures.two", "overview"])
        self.assertEqual(manifest["documentation_notes"]["file"], gen.NOTES_FILE)
        self.fx.write_notes({"entries": {"gamma": {"overview": "x"}}})
        self.assertGenerationError("not an authoritative entry")
        self.fx.write_notes({"entries": {"alpha_layer": {"figures": {"three": "x"}}}})
        self.assertGenerationError("does not declare")

    def test_rejects_unsupported_or_inconsistent_definitions(self):
        cases = [
            (lambda e: e.update(unexpected="x"), "unsupported field 'unexpected'"),
            (lambda e: e["parameters"][0].update(type="matrix"), "unsupported parameter type"),
            (lambda e: e["parameters"][0].update(pattern="x"), "unsupported field 'pattern'"),
            (lambda e: e["parameters"][0].pop("unit"), "numerical parameter without unit"),
            (lambda e: e["parameters"][0].pop("required"), "'required' must be a Boolean"),
            (lambda e: e["parameter_constraints"]["allOf"].append({"anyOf": []}), "unsupported rule"),
            (lambda e: e["parameter_constraints"]["allOf"].append(
                {"if": {"properties": {"bar_count": {"pattern": "x"}}, "required": ["bar_count"]},
                 "then": {"required": ["bar_direction"]}}), "unsupported condition keyword"),
            (lambda e: e["parameter_constraints"]["allOf"].append(
                {"if": {"properties": {"bar_count": {"minimum": 2}}, "required": ["bar_count"]},
                 "then": {"required": ["unknown_name"]}}), "is not a parameter"),
            (lambda e: e["reference_system"].update(type="cylindrical"), "unsupported reference system type"),
            (lambda e: e.update(derived_parameters=[{"name": "bar_count", "unit": "1", "definition": "x"}]),
             "must be unique"),
            (lambda e: e.update(description="Unsupported \u2603 character"), "unsupported character"),
        ]
        for change, fragment in cases:
            with self.subTest(fragment=fragment):
                library = copy.deepcopy(self.fx.library)
                change(library["reinforcements"]["alpha_layer"])
                self.fx.write_library(library)
                self.assertGenerationError(fragment)
        self.fx.write_library()

    def test_rejects_duplicate_identifiers_and_mismatched_keys(self):
        library = copy.deepcopy(self.fx.library)
        library["reinforcements"]["beta_set"]["reinforcement_type_id"] = "GLOB-REINF0001"
        self.fx.write_library(library)
        self.assertGenerationError("duplicate reinforcement_type_id")
        library = copy.deepcopy(self.fx.library)
        library["reinforcements"]["beta_set"]["name"] = "other"
        self.fx.write_library(library)
        self.assertGenerationError("does not match its name")
        library = copy.deepcopy(self.fx.library)
        library["reinforcements"]["beta_set"]["reinforcement_type_id"] = "GLOB-REINF02"
        self.fx.write_library(library)
        self.assertGenerationError("invalid reinforcement_type_id")

    def test_requires_full_commit(self):
        self.assertGenerationError("full 40-character", commit="abc123")


class FigureTests(FixtureCase):
    def test_missing_documentation_pdf_fails(self):
        (self.fx.docs / gen.FIGURE_DIR / "beta_set.pdf").unlink()
        self.assertGenerationError("documentation figure figs/reinforcements/beta_set.pdf is missing")

    def test_inconsistent_documentation_pdf_fails(self):
        (self.fx.docs / gen.FIGURE_DIR / "beta_set.pdf").write_bytes(b"%PDF other")
        self.assertGenerationError("differs from the authoritative")

    def test_sync_figures_copies_authoritative_pdf(self):
        (self.fx.docs / gen.FIGURE_DIR / "beta_set.pdf").unlink()
        self.fx.build(sync_figures=True)
        self.assertEqual((self.fx.docs / gen.FIGURE_DIR / "beta_set.pdf").read_bytes(), b"%PDF-1.5 beta_set")

    def test_unreviewed_figure_fails(self):
        (self.fx.schema / gen.LIBRARY_DIR / "figures/generated/beta_set.pdf").write_bytes(b"%PDF changed")
        self.assertGenerationError("does not match its reviewed checksum")
        integrity = json.loads((self.fx.schema / gen.INTEGRITY_PATH).read_text())
        del integrity["beta_set"]
        self.fx.write_json(self.fx.schema / gen.INTEGRITY_PATH, integrity)
        self.assertGenerationError("has no record")

    def test_missing_svg_fails(self):
        (self.fx.schema / gen.LIBRARY_DIR / "figures/generated/beta_set.svg").unlink()
        self.assertGenerationError("is missing or empty")

    def test_invalid_figure_paths_fail(self):
        for change, fragment in (
                (lambda f: f.update(path="../x.svg"), "invalid path"),
                (lambda f: f.update(pdf_path="libraries/reinforcements/figures/generated/other.pdf"),
                 "is not the companion"),
                (lambda f: f.update(extra="x"), "unsupported field 'extra'")):
            with self.subTest(fragment=fragment):
                library = copy.deepcopy(self.fx.library)
                change(library["reinforcements"]["beta_set"]["reference_system"]["figures"]["beta"])
                self.fx.write_library(library)
                self.assertGenerationError(fragment)

    def test_each_figure_belongs_to_its_entry_only(self):
        outputs, manifest = self.fx.build()
        alpha = outputs["reinforcements/alpha_layer.tex"].decode()
        beta = outputs["reinforcements/beta_set.tex"].decode()
        self.assertNotIn("beta_set.pdf", alpha)
        self.assertNotIn("alpha_layer_one.pdf", beta)
        self.assertEqual([f["key"] for f in manifest["reinforcements"][0]["figures"]], ["one", "two"])


class ProvenanceAndCliTests(FixtureCase):
    def test_manifest_records_immutable_source(self):
        _, manifest = self.fx.build()
        source = manifest["source"]
        self.assertEqual(source["commit"], COMMIT_A)
        self.assertEqual(source["library_sha256"], sha((self.fx.schema / gen.LIBRARY_PATH).read_bytes()))
        self.assertEqual(source["figure_standard_sha256"], sha((self.fx.schema / gen.STANDARD_PATH).read_bytes()))
        self.assertEqual(source["integrity_sha256"], sha((self.fx.schema / gen.INTEGRITY_PATH).read_bytes()))
        figure = manifest["reinforcements"][1]["figures"][0]
        self.assertEqual(figure["figure_pdf_sha256"], sha(b"%PDF-1.5 beta_set"))

    def test_unchanged_inputs_preserve_recorded_commit(self):
        _, first = self.fx.build(COMMIT_A)
        _, second = self.fx.build(COMMIT_B, previous_manifest=first, preserve_unchanged=True)
        self.assertEqual(second["source"]["commit"], COMMIT_A)
        library = copy.deepcopy(self.fx.library)
        library["reinforcements"]["alpha_layer"]["description"] = "Changed."
        self.fx.write_library(library)
        _, third = self.fx.build(COMMIT_B, previous_manifest=first, preserve_unchanged=True)
        self.assertEqual(third["source"]["commit"], COMMIT_B)

    def test_check_detects_out_of_date_and_unexpected_files(self):
        self.assertEqual(self.fx.run()[0], 0)
        self.assertEqual(self.fx.run("--check")[0], 0)
        (self.fx.docs / "reinforcements/alpha_layer.tex").write_text("edited\n")
        code, output = self.fx.run("--check")
        self.assertEqual(code, 1)
        self.assertIn("reinforcements/alpha_layer.tex is out of date", output)
        (self.fx.docs / "reinforcements/alpha_layer.tex").unlink()
        self.assertEqual(self.fx.run()[0], 0)
        (self.fx.docs / "reinforcements/stale.tex").write_text(gen.GENERATED_MARKER + "\n")
        code, output = self.fx.run("--check")
        self.assertEqual(code, 1)
        self.assertIn("unexpected file reinforcements/stale.tex", output)
        self.assertEqual(self.fx.run()[0], 0)
        self.assertFalse((self.fx.docs / "reinforcements/stale.tex").exists())

    def test_write_refuses_to_overwrite_manual_files(self):
        (self.fx.docs / "reinforcements").mkdir(exist_ok=True)
        (self.fx.docs / "reinforcements/alpha_layer.tex").write_text("manual\n")
        code, output = self.fx.run()
        self.assertEqual(code, 1)
        self.assertIn("is not a generated catalog file", output)


# --------------------------------------------------------------------------
# Committed catalog and document organization
# --------------------------------------------------------------------------

def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in text.splitlines())


class CommittedCatalogTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / gen.MANIFEST_FILE).read_text())

    def test_catalog_matches_manifest(self):
        self.assertEqual(self.manifest["catalog_sha256"], sha((ROOT / gen.CATALOG_FILE).read_bytes()))
        names = [e["name"] for e in self.manifest["reinforcements"]]
        self.assertEqual(self.manifest["reinforcement_count"], len(names))
        catalog = (ROOT / gen.CATALOG_FILE).read_text()
        for entry in self.manifest["reinforcements"]:
            self.assertEqual(entry["latex_sha256"], sha((ROOT / entry["latex"]).read_bytes()))
            self.assertIn(rf"\input{{reinforcements/{entry['name']}}}", catalog)
            for figure in entry["figures"]:
                self.assertEqual(figure["figure_pdf_sha256"], sha((ROOT / figure["figure_pdf"]).read_bytes()))
        files = {p.name for p in (ROOT / gen.CATALOG_DIR).iterdir()}
        self.assertEqual(files, {"catalog.tex", "catalog_manifest.json"} | {f"{n}.tex" for n in names})

    def test_source_revision_is_immutable(self):
        self.assertRegex(self.manifest["source"]["commit"], r"^[0-9a-f]{40}$")

    def test_companion_document_structure(self):
        driver = strip_comments((ROOT / "reinforcement_catalog.tex").read_text())
        self.assertIn(r"\input{Reinforcement-Library-Catalog}", driver)
        self.assertIn(r"\InputIfFileExists{provenance/build_identity}", driver)
        body = strip_comments((ROOT / "Reinforcement-Library-Catalog.tex").read_text())
        self.assertIn(r"\input{reinforcements/catalog}", body)
        self.assertIn(r"\label{sec:reinforcement-definitions}", body)
        # The body uses sections only, so that it can later become an appendix.
        self.assertNotIn(r"\chapter", body)
        self.assertNotIn(r"\appendix", body)

    def test_appendix_organization(self):
        """Appendix B includes the shared catalog source (CIVITA-ADR-DOC-0001, EDD-06). Appendix F, the
        Temporal Parametrization Catalog, follows the fixed appendices A to E (CIVITA-ADR-EDB-0021), and
        Appendix G, the Boundary Interface Types Catalog, follows F (CIVITA-ADR-EDB-0018, BI-T07)."""
        main = strip_comments((ROOT / "main.tex").read_text()).split(r"\end{document}")[0]
        appendix = main.split(r"\appendix", 1)[1]
        self.assertEqual(re.findall(r"\\input\{([^}]*)\}", appendix),
                         ["Appendix-A", "Appendix-B", "Appendix-C", "Appendix-D", "Appendix-E",
                          "Appendix-F", "Appendix-G"])
        appendix_b = strip_comments((ROOT / "Appendix-B.tex").read_text())
        self.assertIn(r"\label{app:reinforcement-library}", appendix_b)
        self.assertEqual(re.findall(r"\\input\{([^}]*)\}", appendix_b), ["Reinforcement-Library-Catalog"])
        self.assertNotIn("reinforcements/", main)

    def test_scientific_provenance_section_is_not_printed(self):
        main = strip_comments((ROOT / "main.tex").read_text()).split(r"\end{document}")[0]
        self.assertNotIn(r"\input{provenance/scientific_provenance}", main)
        self.assertIn(r"% \input{provenance/scientific_provenance}", (ROOT / "main.tex").read_text())
        self.assertTrue((ROOT / "provenance/scientific_provenance.tex").is_file())
        self.assertIn(r"\InputIfFileExists{provenance/build_identity}", main)

    def test_section_6_3_refers_to_the_catalog(self):
        part = strip_comments((ROOT / "Part-II.tex").read_text())
        section = part.split(r"\section{Reinforcement Parametrization Library}", 1)[1].split(r"\section{", 1)[0]
        self.assertIn(r"\label{sec:reinforcement-library}", section)
        self.assertEqual(re.findall(r"\\subsection\{([^}]*)\}", section),
                         ["Scope and Applications", "Reinforcement Definition Structure",
                          "Coordinate Systems and Geometric Conventions", "Extensibility and Versioning"])
        self.assertIn(r"Appendix~\ref{app:reinforcement-library}", section)
        self.assertIn(rf"\href{{{CATALOG_URL}}}", section)  # standalone edition
        self.assertNotIn(r"\includegraphics", section)
        self.assertNotIn("figs/reinforcements", part)

    def test_catalog_labels_do_not_collide_with_the_manual(self):
        labels = set()
        for path in ROOT.glob("*.tex"):
            if path.name in ("reinforcement_catalog.tex", "Reinforcement-Library-Catalog.tex", "Appendix-B.tex"):
                continue
            labels |= set(re.findall(r"\\label\{([^}]+)\}", strip_comments(path.read_text(encoding="utf-8"))))
        for folder in ("geometries", "vocabularies", "schemas", "test-types", "test-type-specifications",
                       "benchmarks", "benchmark-specifications"):
            for path in (ROOT / folder).glob("*.tex"):
                labels |= set(re.findall(r"\\label\{([^}]+)\}", path.read_text(encoding="utf-8")))
        catalog_labels = {"sec:reinforcement-definitions", "sec:reinforcement-catalog"}
        for entry in self.manifest["reinforcements"]:
            catalog_labels |= set(entry["labels"])
        self.assertEqual(labels & catalog_labels, set())


@unittest.skipUnless(SCHEMA_DIR, "CIVITA_SCHEMA_DIR is not set")
class AuthoritativeLibraryTests(unittest.TestCase):
    def setUp(self):
        self.schema = Path(SCHEMA_DIR)
        self.library = json.loads((self.schema / gen.LIBRARY_PATH).read_text(encoding="utf-8"))
        self.manifest = json.loads((ROOT / gen.MANIFEST_FILE).read_text())

    def head(self):
        try:
            return subprocess.run(["git", "-C", str(self.schema), "rev-parse", "HEAD"], check=True,
                                  capture_output=True, text=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None

    def test_regression_entries_present(self):
        if self.head() != self.manifest["source"]["commit"]:
            self.skipTest("the schema checkout is not at the pinned revision")
        ids = {e["reinforcement_type_id"]: n for n, e in self.library["reinforcements"].items()}
        for rid, name in REGRESSION.items():
            self.assertEqual(ids.get(rid), name)

    def test_every_authoritative_entry_is_documented_exactly_once(self):
        if self.head() != self.manifest["source"]["commit"]:
            self.skipTest("the schema checkout is not at the pinned revision")
        documented = [e["name"] for e in self.manifest["reinforcements"]]
        self.assertEqual(sorted(documented), sorted(self.library["reinforcements"]))
        self.assertEqual(len(documented), len(set(documented)))
        for entry in self.manifest["reinforcements"]:
            source = self.library["reinforcements"][entry["name"]]
            self.assertEqual(entry["parameter_names"], [p["name"] for p in source["parameters"]])
            self.assertEqual([f["key"] for f in entry["figures"]], list(source["reference_system"]["figures"]))
            tex = (ROOT / entry["latex"]).read_text()
            for figure in entry["figures"]:
                self.assertIn(figure["figure_pdf"], tex)

    def test_committed_catalog_matches_regeneration(self):
        commit = self.manifest["source"]["commit"]
        if self.head() != commit:
            self.skipTest("the schema checkout is not at the pinned revision")
        outputs, _ = gen.build(self.schema, ROOT, commit, self.manifest["source"]["repository"])
        for path, data in outputs.items():
            self.assertEqual((ROOT / path).read_bytes(), data, f"{path} differs from the regenerated output")


if __name__ == "__main__":
    unittest.main()
