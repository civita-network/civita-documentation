"""Tests for scripts/generate_benchmark_catalog.py and the committed Benchmark Catalog (Appendix D).

Run from the repository root:

    CIVITA_BENCHMARKING_DIR=../civita-benchmarking python3 -m unittest discover -s tests -v

Tests that need the authoritative benchmark definitions are skipped when
CIVITA_BENCHMARKING_DIR is not set. All other tests use synthetic definitions
and synthetic documentation in temporary directories; they never define a
benchmark of the authoritative repository.
"""

from __future__ import annotations

import copy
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

import generate_benchmark_catalog as gen  # noqa: E402

COMMIT_A = "a" * 40
BENCHMARKING_DIR = os.environ.get("CIVITA_BENCHMARKING_DIR")

# Synthetic definition of a hypothetical family BCK9001 (never written to the authoritative repository).
SYNTHETIC = {
    "metadata": {"benchmark_id": "BCK9001-1", "benchmark_version": "1.0.0", "benchmark_family": "synthetic_family",
                 "benchmark_name": "Synthetic Benchmark", "benchmark_family_id": "BCK9001"},
    "conventions": {
        "coordinate_system": {"type": "right_handed_cartesian"},
        "sign_conventions": {"normal_stress": "positive_in_tension"},
        "units": {"length": "mm", "time": "s", "force": "N", "density": "t/mm^3"},
    },
    "benchmark_description": {
        "specimen": {"body_id": "specimen",
                     "geometry": {"geometry_type_id": "GLOB-GEO0001", "geometry_type_version": "1.0.0",
                                  "parameters": {"length": 200, "thickness": 100, "depth": 100}},
                     "mass_density": {"value": 2.4e-09, "unit": "t/mm^3"}},
        "additional_bodies": [
            {"body_id": "platen", "geometry": {"type": "rectangular_prism",
                                               "dimensions": {"length_x": 20, "length_y": 110, "length_z": 110},
                                               "center": [210, 50, 50]},
             "mechanical_behavior": "rigid", "mass_density": {"value": 7.85e-09, "unit": "t/mm^3"}}],
        "initial_conditions": {"initial_displacement": "zero"},
        "body_forces": {"gravity": False},
        "kinematic_assumptions": {"theory": "first_order"},
        "interactions": [
            {"interaction_id": "INT0001", "type": "tied", "body_1": "specimen",
             "surface_1": {"plane": "x", "coordinate": 200}, "body_2": "platen",
             "surface_2": {"plane": "x", "coordinate": 200},
             "constraints": {"type": "displacement_compatibility", "components": ["ux", "uy", "uz"],
                             "enforcement": "entire_interface", "normal_separation": False,
                             "tangential_slip": False}}],
        "boundary_conditions": {
            "essential": [
                {"bc_id": "BC0001", "body_id": "platen", "location": "geometric_center",
                 "degrees_of_freedom": {"ux": {"prescribed_quantity": "velocity", "loading_protocol_id": "LDG0001"},
                                        "uy": 0, "uz": 0}},
                {"bc_id": "BC0002", "body_id": "specimen", "location": {"surface": {"plane": "x", "coordinate": 0}},
                 "degrees_of_freedom": {"ry": 0, "rz": 0},
                 "applicability": "formulations_with_rotational_degrees_of_freedom"}],
            "natural": []},
        "loading_protocols": [
            {"loading_protocol_id": "LDG0001", "type": "prescribed_velocity", "body_id": "platen",
             "degree_of_freedom": "ux",
             "history": {"type": "piecewise_linear", "time_unit": "s", "value_unit": "mm/s",
                         "points": [[0, 0], [0.002, -5.0], [0.401, -5.0]], "interpolation": "linear"}}],
    },
    "required_simulation_results": {
        "output_format": "time_history",
        "outputs": [
            {"output_id": "OUT0001", "category": "force_response", "quantity": "platen_reaction",
             "symbol": "R_L", "unit": "N", "requirement": "mandatory", "body_id": "platen",
             "definition": "Reaction of the platen."},
            {"output_id": "OUT0002", "category": "macroscopic_response", "quantity": "average_axial_stress",
             "symbol": "\\sigma_x", "unit": "MPa", "requirement": "optional",
             "calculation": {"type": "derived", "formula": "R_loading / A", "reaction_loading": "OUT0001"}}],
        "output_sampling": {"independent_variable": "time", "time_unit": "s", "start": 0, "end": 0.401,
                            "number_of_output_points": 1000, "distribution": "uniform", "include_endpoints": True},
    },
}

APPENDIX = r"""\chapter{Benchmark Catalog}\label{app:benchmark-catalog}
Introduction of the synthetic catalog.
\input{benchmark-specifications/catalog}
\input{benchmarks/BCK9001}
"""

FAMILY = r"""\section{BCK9001: Synthetic}\label{sec:bck9001}
The interaction INT0001 ties the platen. BC0001 drives it through LDG0001; BC0002 restrains $r_y$ and $r_z$.
%@json BCK9001-1 /benchmark_description/boundary_conditions/essential/bc_id=BC0002/degrees_of_freedom = {"ry": 0, "rz": 0}
%@json BCK9001-1 /benchmark_description/specimen/mass_density/value = 2.4e-9
%@json BCK9001-1 /required_simulation_results/outputs/*/requirement = ["mandatory", "optional"]
%@json BCK9001-1 /required_simulation_results/outputs/*/body_id = ["platen", null]
The outputs are OUT0001 and OUT0002.
\subsection{BCK9001-1: Synthetic Variant}\label{subsec:bck9001-1}
\input{benchmark-specifications/BCK9001-1}
"""


class Fixture:
    """A synthetic benchmarking checkout and documentation tree in a temporary directory."""

    def __init__(self, spec=None, family=FAMILY, appendix=APPENDIX):
        self._tmp = tempfile.TemporaryDirectory()
        base = Path(self._tmp.name)
        self.source = base / "benchmarking"
        self.docs = base / "docs"
        (self.source / "benchmarks" / "BCK9001").mkdir(parents=True)
        (self.docs / "benchmarks").mkdir(parents=True)
        self.write_spec(spec if spec is not None else copy.deepcopy(SYNTHETIC))
        (self.docs / "Appendix-D.tex").write_text(appendix, encoding="utf-8")
        (self.docs / "benchmarks" / "BCK9001.tex").write_text(family, encoding="utf-8")

    def write_spec(self, spec, name="BCK9001-1"):
        family = name.split("-")[0]
        (self.source / "benchmarks" / family).mkdir(parents=True, exist_ok=True)
        (self.source / "benchmarks" / family / f"{name}.json").write_text(json.dumps(spec, indent=2),
                                                                          encoding="utf-8")

    def run(self, *extra) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gen.main(["--benchmarking-dir", str(self.source), "--docs-dir", str(self.docs),
                             "--source-commit", COMMIT_A, *extra])
        return code, out.getvalue(), err.getvalue()

    def close(self):
        self._tmp.cleanup()


class SyntheticGenerationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = Fixture()

    def tearDown(self):
        self.fixture.close()

    def generate(self):
        code, out, err = self.fixture.run()
        self.assertEqual(code, 0, err)
        return out

    def test_generation_and_check(self):
        out = self.generate()
        self.assertIn("4 verified statements", out)
        folder = self.fixture.docs / gen.CATALOG_DIR
        self.assertEqual(sorted(p.name for p in folder.iterdir()),
                         ["BCK9001-1.tex", "catalog.tex", "catalog_manifest.json"])
        tex = (folder / "BCK9001-1.tex").read_text(encoding="utf-8")
        self.assertTrue(tex.startswith(gen.GENERATED_MARKER))
        for label in ("tab:bck9001-1-conventions", "tab:bck9001-1-bodies", "tab:bck9001-1-interactions",
                      "tab:bck9001-1-boundary-conditions", "tab:bck9001-1-loading", "tab:bck9001-1-outputs"):
            self.assertIn(rf"\label{{{label}}}", tex)
        self.assertNotIn("..", tex.replace(r"\ldots", ""))
        self.assertIn("2 outputs, 1 mandatory and 1 optional", tex)
        manifest = json.loads((folder / "catalog_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["source"]["commit"], COMMIT_A)
        record = manifest["benchmarks"][0]
        self.assertEqual(record["mandatory_outputs"], ["OUT0001"])
        self.assertEqual(record["optional_outputs"], ["OUT0002"])
        self.assertEqual(manifest["authored_documentation"], [{"file": "benchmarks/BCK9001.tex",
                                                               "verified_statements": 4}])
        code, out, err = self.fixture.run("--check")
        self.assertEqual(code, 0, err)
        self.assertIn("up to date and consistent", out)

    def test_output_is_deterministic(self):
        self.generate()
        folder = self.fixture.docs / gen.CATALOG_DIR
        first = {p.name: p.read_bytes() for p in folder.iterdir()}
        out = self.generate()
        self.assertIn("0 file(s) changed", out)
        self.assertEqual(first, {p.name: p.read_bytes() for p in folder.iterdir()})

    def test_check_detects_stale_output(self):
        self.generate()
        spec = copy.deepcopy(SYNTHETIC)
        spec["metadata"]["benchmark_name"] = "Renamed Synthetic Benchmark"
        self.fixture.write_spec(spec)
        code, _, err = self.fixture.run("--check")
        self.assertEqual(code, 1)
        self.assertIn("out of date", err)

    def test_check_detects_unexpected_file(self):
        self.generate()
        (self.fixture.docs / gen.CATALOG_DIR / "BCK9001-2.tex").write_text("stale", encoding="utf-8")
        code, _, err = self.fixture.run("--check")
        self.assertEqual(code, 1)
        self.assertIn("unexpected file", err)

    def test_refuses_to_overwrite_authored_file(self):
        folder = self.fixture.docs / gen.CATALOG_DIR
        folder.mkdir()
        (folder / "catalog.tex").write_text("authored text", encoding="utf-8")
        code, _, err = self.fixture.run()
        self.assertEqual(code, 1)
        self.assertIn("not a generated catalog file", err)

    def test_formula_set_in_typewriter_type(self):
        self.generate()
        tex = (self.fixture.docs / gen.CATALOG_DIR / "BCK9001-1.tex").read_text(encoding="utf-8")
        self.assertIn(r"\texttt{formula}: \texttt{R\_\allowbreak{}loading} \texttt{/\allowbreak{}} \texttt{A};", tex)


class SyntheticValidationTests(unittest.TestCase):
    def expect_error(self, fragment, spec=None, family=FAMILY, appendix=APPENDIX, setup=None):
        fixture = Fixture(spec, family, appendix)
        try:
            if setup:
                setup(fixture)
            code, _, err = fixture.run()
        finally:
            fixture.close()
        self.assertEqual(code, 1, err)
        self.assertIn(fragment, err)

    def test_unknown_field_is_refused(self):
        spec = copy.deepcopy(SYNTHETIC)
        spec["required_simulation_results"]["outputs"][0]["tolerance"] = 0.01
        self.expect_error("unsupported field(s) tolerance", spec)

    def test_natural_boundary_conditions_are_refused(self):
        spec = copy.deepcopy(SYNTHETIC)
        spec["benchmark_description"]["boundary_conditions"]["natural"] = [{"bc_id": "BC0003"}]
        self.expect_error("natural boundary conditions", spec)

    def test_dangling_output_reference(self):
        spec = copy.deepcopy(SYNTHETIC)
        spec["required_simulation_results"]["outputs"][1]["calculation"]["reaction_loading"] = "OUT0009"
        self.expect_error("undefined output OUT0009", spec)

    def test_unsupported_symbol(self):
        spec = copy.deepcopy(SYNTHETIC)
        spec["required_simulation_results"]["outputs"][0]["symbol"] = "\\input{x}"
        self.expect_error("unsupported symbol", spec)

    def test_annotation_mismatch(self):
        family = FAMILY.replace('{"ry": 0, "rz": 0}', '{"rx": 0, "ry": 0, "rz": 0}')
        self.expect_error("the documentation states BCK9001-1", family=family)

    def test_wildcard_mismatch(self):
        family = FAMILY.replace('["mandatory", "optional"]', '["mandatory", "mandatory"]')
        self.expect_error("/required_simulation_results/outputs/*/requirement", family=family)

    def test_missing_local_identifier(self):
        family = FAMILY.replace("The outputs are OUT0001 and OUT0002.", "The outputs are OUT0001.")
        self.expect_error("does not document the local identifier(s) OUT0002", family=family)

    def test_unknown_local_identifier(self):
        family = FAMILY + "\nThe output OUT0020 is not defined.\n"
        self.expect_error("OUT0020", family=family)

    def test_hypothetical_benchmark_identifier(self):
        family = FAMILY + "\nA future variant BCK9001-2 could follow.\n"
        self.expect_error("BCK9001-2", family=family)

    def test_identifiers_in_comments_are_ignored(self):
        fixture = Fixture(family=FAMILY + "\n% A future variant BCK9001-2 would use OUT0020.\n")
        try:
            code, _, err = fixture.run()
        finally:
            fixture.close()
        self.assertEqual(code, 0, err)

    def test_orphan_family_documentation(self):
        def add_orphan(fixture):
            (fixture.docs / "benchmarks" / "BCK9002.tex").write_text("orphan", encoding="utf-8")
        self.expect_error("has no benchmark family", setup=add_orphan)

    def test_undocumented_family(self):
        def add_family(fixture):
            spec = copy.deepcopy(SYNTHETIC)
            spec["metadata"].update(benchmark_id="BCK9002-1", benchmark_family_id="BCK9002")
            fixture.write_spec(spec, "BCK9002-1")
        self.expect_error("BCK9002 has no authored documentation", setup=add_family)

    def test_missing_variant_label(self):
        family = FAMILY.replace(r"\label{subsec:bck9001-1}", "")
        self.expect_error("subsec:bck9001-1", family=family)

    def test_missing_variant_input(self):
        family = FAMILY.replace(r"\input{benchmark-specifications/BCK9001-1}", "")
        self.expect_error("does not input the generated benchmark-specifications/BCK9001-1.tex", family=family)

    def test_appendix_must_input_family(self):
        appendix = APPENDIX.replace(r"\input{benchmarks/BCK9001}", "")
        self.expect_error("does not input benchmarks/BCK9001.tex", appendix=appendix)

    def test_metadata_must_match_location(self):
        spec = copy.deepcopy(SYNTHETIC)
        spec["metadata"]["benchmark_id"] = "BCK9001-2"
        self.expect_error("do not match the file location", spec)

    def test_short_commit_is_refused(self):
        fixture = Fixture()
        try:
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = gen.main(["--benchmarking-dir", str(fixture.source), "--docs-dir", str(fixture.docs),
                                 "--source-commit", "abc123"])
        finally:
            fixture.close()
        self.assertEqual(code, 1)
        self.assertIn("full 40-character", err.getvalue())


@unittest.skipUnless(BENCHMARKING_DIR, "CIVITA_BENCHMARKING_DIR is not set")
class AuthoritativeCatalogTests(unittest.TestCase):
    """The committed catalog against the pinned revision of civita-benchmarking."""

    @classmethod
    def setUpClass(cls):
        cls.source = Path(BENCHMARKING_DIR).resolve()
        cls.manifest = json.loads((ROOT / gen.MANIFEST_FILE).read_text(encoding="utf-8"))
        cls.commit = cls.manifest["source"]["commit"]
        head = subprocess.run(["git", "-C", str(cls.source), "rev-parse", "HEAD"], capture_output=True,
                              text=True).stdout.strip()
        if head != cls.commit:
            raise unittest.SkipTest(f"CIVITA_BENCHMARKING_DIR is at {head}, the catalog pins {cls.commit}")
        cls.spec = json.loads((cls.source / "benchmarks/BCK0001/BCK0001-1.json").read_text(encoding="utf-8"))

    def test_committed_catalog_is_current(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gen.main(["--benchmarking-dir", str(self.source), "--docs-dir", str(ROOT),
                             "--source-commit", self.commit, "--check"])
        self.assertEqual(code, 0, err.getvalue())

    def test_bck0001_1_outputs(self):
        outputs = self.spec["required_simulation_results"]["outputs"]
        self.assertEqual([o["output_id"] for o in outputs], [f"OUT{n:04d}" for n in range(1, 20)])
        optional = [o["output_id"] for o in outputs if o["requirement"] == "optional"]
        self.assertEqual(optional, ["OUT0009"])
        record = self.manifest["benchmarks"][0]
        self.assertEqual(len(record["mandatory_outputs"]), 18)
        self.assertEqual(record["optional_outputs"], ["OUT0009"])

    def test_bck0001_1_end_face_rotations(self):
        essential = {bc["bc_id"]: bc for bc in self.spec["benchmark_description"]["boundary_conditions"]["essential"]}
        for bc_id in ("BC0003", "BC0004"):
            self.assertEqual(essential[bc_id]["degrees_of_freedom"], {"ry": 0, "rz": 0})
            self.assertEqual(essential[bc_id]["applicability"], "formulations_with_rotational_degrees_of_freedom")

    def test_bck0001_1_sampling(self):
        sampling = self.spec["required_simulation_results"]["output_sampling"]
        self.assertEqual((sampling["start"], sampling["end"], sampling["number_of_output_points"],
                          sampling["distribution"], sampling["include_endpoints"]), (0, 0.401, 1000, "uniform", True))

    def test_patch_labels_of_geometry_figure(self):
        """Fig. bck0001-geometry labels each patch with the output defined on that face."""
        outputs = {o["output_id"]: o for o in self.spec["required_simulation_results"]["outputs"]}
        text = (ROOT / "benchmarks/BCK0001.tex").read_text(encoding="utf-8")
        figure = text[text.index(r"\label{fig:bck0001-geometry}") - 12000:text.index(r"\label{fig:bck0001-geometry}")]
        for oid, (component, plane, coordinate, sign) in {"OUT0013": ("y", "y", 0, "-"), "OUT0014": ("y", "y", 100, "+"),
                                                          "OUT0015": ("z", "z", 0, "-"), "OUT0016": ("z", "z", 100, "+")}.items():
            region = outputs[oid]["measurement_region"]
            self.assertEqual((outputs[oid]["component"], region["plane"], region["coordinate"]),
                             (f"u{component}", plane, coordinate))
            label = rf"{{{oid}\\ $\overline{{u}}_{component}^{{{sign}}}$, ${plane}={coordinate}$}}"
            self.assertIn(label, figure, f"{oid}: expected the patch label {label} in the geometry figure")

if __name__ == "__main__":
    unittest.main()
