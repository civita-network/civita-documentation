"""Regression tests for the Appendix B generator (scripts/generate_vocabulary_catalog.py).

The authoritative-source tests need clean checkouts of
civita-network/civita-experimental-database-schema and civita-network/civita-schema,
named by the environment variables CIVITA_EDB_SCHEMA_DIR and CIVITA_SCHEMA_DIR.
Without both they are skipped. The synthetic tests build isolated source
repositories in temporary directories. Their entities and terms (alpha_sources,
synthetic_kind_one, ...) are clearly synthetic, exist only in those temporary
directories, and are never written to an authoritative repository or to the
manuscript.
"""

from __future__ import annotations

import copy
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("generate_vocabulary_catalog",
                                              DOCS / "scripts" / "generate_vocabulary_catalog.py")
gen = importlib.util.module_from_spec(SPEC)
sys.modules["generate_vocabulary_catalog"] = gen
SPEC.loader.exec_module(gen)

EDB_DIR = os.environ.get("CIVITA_EDB_SCHEMA_DIR")
SCHEMA_DIR = os.environ.get("CIVITA_SCHEMA_DIR")
EDB_COMMIT = "0123456789abcdef0123456789abcdef01234567"
SCHEMA_COMMIT = "89abcdef0123456789abcdef0123456789abcdef"
VOCAB = gen.EDB_VOCAB_DIR
RAW = gen.RAW_PREFIX + "main/"

SYNTHETIC_CONFIG = {
    "areas": (
        {"slug": "alpha", "title": "Alpha Area", "entities": ("alpha_sources",)},
        {"slug": "beta", "title": "Beta Area", "entities": ("beta_items", "gamma_tests")},
        {"slug": "delta", "title": "Delta Area", "entities": ("delta_pending",)},
    ),
    "classification": {
        "legacy_registry.json": {"class": "superseded", "entity": "gamma_tests", "basis": "SYNTHETIC-ADR-1",
                                 "note": "Synthetic superseded registry."},
    },
    "planned": (
        {"file": "planned_kinds.json", "entity": "delta_pending", "property": "planned_kind",
         "basis": "SYNTHETIC-ADR-2"},
    ),
}


def hierarchy():
    return {"metadata": {"id": "synthetic.hierarchy", "version": "0.0.1", "status": "draft"},
            "source_association": {"field": "source_id", "source_entity": "alpha_sources"},
            "database_hierarchy": {name: {"identifier": f"{name}_id"} for name in
                                   ("alpha_sources", "beta_items", "gamma_tests", "delta_pending")}}


def schema(key, properties, extra=None):
    value = {"$schema": "https://json-schema.org/draft/2020-12/schema",
             "metadata": {"id": f"civita.experimental.{key}", "type": "record_schema", "version": "1.0.0",
                          "status": "draft"},
             "type": "object", "properties": properties}
    value.update(extra or {})
    return value


def simple_vocab(name, entries, modern=True):
    value = {"vocabulary_name": name, "field_name": name[:-1], "naming_convention": "lowercase_underscore_separated",
             "entries": entries}
    if modern:
        value = {"metadata": {"id": f"civita.experimental.{name}", "title": f"CIVITA Synthetic {name}",
                              "description": f"Synthetic vocabulary {name}.", "type": "vocabulary",
                              "version": "1.0.0", "status": "draft",
                              "repository": "https://example.invalid/synthetic"}, **value}
    else:
        value = {"version": "1.0", "description": f"Synthetic legacy-format vocabulary {name}.", **value}
    return value


def bar_vocab():
    return {
        "metadata": {"id": gen.BAR_DESIGNATIONS_ID, "title": "CIVITA Synthetic Bar Designations",
                     "description": "Synthetic designations.", "type": "vocabulary", "version": "1.0.0",
                     "status": "draft", "repository": "https://example.invalid/synthetic"},
        "units": {"bar_nominal_diameter": "mm", "bar_nominal_area": "mm2"},
        "conventions": {"identifier": "Synthetic identifier convention."},
        "sources": {"synthetic_standard_one": {"organization": "Synthetic Organization", "standard": "SYN 1",
                                               "edition": "SYN 1:2000", "jurisdiction": "XX",
                                               "locator": "Synthetic table \u2013 page 2",
                                               "table_url": "https://example.invalid/table.pdf#page=2"}},
        "entries": {
            "synthetic_standard_one_10": {"designation": "#10", "bar_nominal_diameter": 9.5, "bar_nominal_area": 71,
                                          "source_id": "synthetic_standard_one", "metric_designation": "M10"},
            "synthetic_standard_one_20": {"designation": "#20", "bar_nominal_diameter": 19.05,
                                          "bar_nominal_area": 284, "source_id": "synthetic_standard_one",
                                          "notes": "Synthetic note."},
        },
    }


def geometry_library():
    return {"metadata": {"id": "civita.common.geometry_library", "type": "library", "version": "1.0.0"},
            "geometries": {"synthetic_block": {"geometry_type_id": "GLOB-GEO9999", "name": "synthetic_block",
                                               "version": "1.0.0",
                                               "parameters": [{"name": "length", "unit": "mm"},
                                                              {"name": "depth", "unit": "mm"},
                                                              {"name": "taper", "unit": "mm"}]}}}


def geometry_standards():
    return {
        "metadata": {"id": gen.GEOMETRY_STANDARDS_ID, "title": "CIVITA Synthetic Geometry Standards",
                     "description": "Synthetic standards.", "type": "vocabulary", "version": "1.0.0",
                     "status": "draft", "repository": "https://example.invalid/synthetic"},
        "conventions": {"identifier": "Synthetic convention."},
        "sources": {"synthetic_source": {"publisher": "Synthetic Publisher", "reference": "Synthetic Manual",
                                         "edition": "Rev 1", "url": "https://example.invalid/manual.pdf",
                                         "sha256": "ab" * 32,
                                         "verification_references": [{"reference": "Synthetic check.",
                                                                      "use": "Synthetic use."}]}},
        "entries": {"synthetic_block_type_a": {
            "designation": "Synthetic Type A", "description": "Synthetic block.", "source_id": "synthetic_source",
            "geometry_type_id": "GLOB-GEO9999", "geometry_type_version": "1.0.0", "representation": "approximate",
            "original_dimensions": {"D1": {"value": "54", "unit": "in", "description": "Synthetic depth.",
                                           "locator": "Synthetic locator D1"},
                                    "D2": {"value": "2.5", "unit": "in", "description": "Synthetic taper."}},
            "source_conditions": [{"left": "D1", "operator": "=", "right": "54", "description": "Synthetic."}],
            "standard_parameters": {
                "depth": {"mapping": "direct", "expression": "D1", "value": 1371.6},
                "taper": {"mapping": "area_preserving_equivalent", "expression": "2 * D2 / 3",
                          "description": "Synthetic equivalence method.",
                          "canonical_rounding": {"decimal_places": 3}, "value": 42.333}},
            "contributor_parameters": ["length"],
            "published_properties": {"cross_sectional_area": {"value": "659", "unit": "in2",
                                                              "note": "Synthetic note."}},
            "limitations": ["Synthetic limitation."]}},
    }


class SyntheticRepository:
    """Two temporary source repositories and a documentation directory."""

    def __init__(self):
        self.root = Path(tempfile.mkdtemp(prefix="civita-vocab-test-"))
        self.edb = self.root / "edb"
        self.common = self.root / "common"
        self.docs = self.root / "docs"
        for folder in (self.edb / VOCAB / "OLD", self.common / "libraries" / "geometry",
                       self.common / "libraries" / "reinforcements", self.docs / "vocabularies"):
            folder.mkdir(parents=True)
        (self.docs / "Appendix-C.tex").write_text("\\chapter{C}\n\\label{app:experimental-vocabularies}\n"
                                                  "\\input{vocabularies/catalog}\n")
        (self.docs / "Part-III.tex").write_text("\\section{A}\\label{sec:entity-alpha_sources}\n"
                                                "\\label{app:geometry-library}\n")
        self.write_edb(gen.HIERARCHY_PATH, hierarchy())
        self.write_edb("alpha_sources.schema.json", schema("alpha_sources", {
            "kind": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/kinds.json"}}))
        self.write_edb("beta_items.schema.json", schema("beta_items", {
            "material": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/materials.json"},
            "kind": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/kinds.json"},
            "parameters": {"type": "object"}},
            {"x-civita-geometry-standards": RAW + "libraries/geometry/geometry_standards.json",
             "x-civita-reinforcement-library": RAW + "libraries/reinforcements/synthetic_library.json"}))
        self.write_edb("gamma_tests.schema.json", schema("gamma_tests", {
            "test_type": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/test_kinds.json"},
            "stages": {"type": "array", "items": {"type": "object", "properties": {
                "stage_type": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/stage_types.json"}}}}}))
        self.write_vocab("kinds.json", simple_vocab("kinds", [
            {"term": "synthetic_kind_one", "definition": "First synthetic kind."},
            {"term": "Synthetic_Kind_Two", "definition": "Second synthetic kind & more."}]))
        self.write_vocab("materials.json", simple_vocab("materials", [
            {"term": "synthetic_material", "display_name": "Synthetic Material", "definition": "Synthetic.",
             "category": "synthetic_category", "aliases": ["SM"]},
            {"term": "other_synthetic", "display_name": "Other", "definition": "Other synthetic.",
             "category": "synthetic_category", "aliases": []}], modern=False))
        self.write_vocab("test_kinds.json", simple_vocab("test_kinds", [
            {"term": "synthetic_bond", "definition": "Synthetic bond purpose.",
             "aliases": [{"alias": "synthetic_pullout", "ambiguous": True},
                         {"alias": "synthetic_pull", "ambiguous": False}],
             "schema": "gamma_tests.schema.json#/$defs/test_kinds/synthetic_bond"}]))
        self.write_vocab("stage_types.json", simple_vocab("stage_types", []))
        self.write_vocab("legacy_registry.json", {"library_name": "legacy", "entries": [
            {"term": "synthetic_legacy_term", "definition": "Must never appear."}]})
        self.write_vocab("OLD/archived-OLD.json", {"entries": [{"term": "synthetic_archived_term"}]})
        (self.edb / VOCAB / "README.md").write_text("Synthetic.")
        self.write_common("libraries/geometry/geometry_library.json", geometry_library())
        self.write_common("libraries/geometry/geometry_standards.json", geometry_standards())
        self.write_common("libraries/geometry/geometry_standards.schema.json", {"type": "object"})
        self.write_common("libraries/reinforcements/bar_designations.json", bar_vocab())
        self.write_common("libraries/reinforcements/synthetic_library.json", {
            "metadata": {"id": "civita.common.synthetic_library", "type": "library", "version": "1.0.0"},
            "reinforcements": {"synthetic_layer": {"name": "synthetic_layer", "parameters": [
                {"name": "bar_designation",
                 "description": "Key in libraries/reinforcements/bar_designations.json."}]}}})

    def write_edb(self, relative, value):
        path = self.edb / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2))

    def write_vocab(self, name, value):
        self.write_edb(f"{VOCAB}/{name}", value)

    def write_common(self, relative, value):
        path = self.common / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2, ensure_ascii=False))

    def read_vocab(self, name):
        return json.loads((self.edb / VOCAB / name).read_text())

    def build(self, config=None, **kwargs):
        return gen.build(self.edb, self.common, self.docs, EDB_COMMIT, SCHEMA_COMMIT,
                         config=config or SYNTHETIC_CONFIG, **kwargs)

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)


class SyntheticTests(unittest.TestCase):
    def setUp(self):
        self.repo = SyntheticRepository()
        self.addCleanup(self.repo.cleanup)

    def text(self, outputs):
        return "\n".join(data.decode("utf-8") for path, data in sorted(outputs.items()) if path.endswith(".tex"))

    # --- Completeness and classification -----------------------------------

    def test_authoritative_inventory(self):
        outputs, manifest = self.repo.build()
        keys = [v["key"] for v in manifest["vocabularies"]]
        # Schema annotation order: the geometry-standards annotation precedes the
        # reinforcement-library annotation in the synthetic beta_items schema.
        self.assertEqual(keys, ["kinds", "materials", "geometry_standards", "bar_designations", "test_kinds",
                                "stage_types"])
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(manifest["vocabulary_count"], 6)
        self.assertEqual(manifest["empty_vocabulary_count"], 1)
        for key in keys:
            self.assertIn(f"vocabularies/{key}.tex", outputs)
            self.assertIn(f"\\label{{vocab:{key}}}", outputs[f"vocabularies/{key}.tex"].decode())
        catalog = outputs["vocabularies/catalog.tex"].decode()
        self.assertLess(catalog.index("vocabularies/kinds"), catalog.index("vocabularies/materials"))

    def test_shared_vocabulary_documented_once(self):
        _, manifest = self.repo.build()
        kinds = next(v for v in manifest["vocabularies"] if v["key"] == "kinds")
        self.assertEqual([r["entity"] for r in kinds["referenced_by"]], ["alpha_sources", "beta_items"])
        self.assertEqual(kinds["area"], "alpha")

    def test_legacy_and_archived_resources_excluded(self):
        outputs, manifest = self.repo.build()
        text = self.text(outputs)
        self.assertNotIn("synthetic\\_legacy\\_term", text)
        self.assertNotIn("synthetic\\_archived\\_term", text)
        classes = {o["path"]: o["class"] for o in manifest["other_resources"]}
        self.assertEqual(classes[f"{VOCAB}/legacy_registry.json"], "superseded")
        self.assertEqual(classes[f"{VOCAB}/OLD/archived-OLD.json"], "archived")
        self.assertNotIn("legacy_registry", [v["key"] for v in manifest["vocabularies"]])

    def test_unclassified_resource_fails(self):
        self.repo.write_vocab("new_unreviewed.json", simple_vocab("new_unreviewed", [{"term": "x", "definition": "y"}]))
        with self.assertRaisesRegex(gen.GenerationError, "new_unreviewed.json is not referenced.*requires review"):
            self.repo.build()

    def test_reference_to_classified_legacy_resource_fails(self):
        self.repo.write_edb("delta_pending.schema.json", schema("delta_pending", {
            "legacy": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/legacy_registry.json"}}))
        with self.assertRaisesRegex(gen.GenerationError, "classified as superseded"):
            self.repo.build()

    def test_planned_vocabulary_not_presented_as_implemented(self):
        outputs, manifest = self.repo.build()
        self.assertEqual(manifest["planned"][0]["path"], f"{VOCAB}/planned_kinds.json")
        self.assertFalse(manifest["planned"][0]["exists"])
        self.assertNotIn("vocabularies/planned_kinds.tex", outputs)
        catalog = outputs["vocabularies/catalog.tex"].decode()
        self.assertIn("Planned, file absent", catalog)
        self.assertIn("No authoritative controlled vocabulary of this area", catalog)

    def test_planned_file_without_reference_fails(self):
        self.repo.write_vocab("planned_kinds.json", simple_vocab("planned_kinds", []))
        with self.assertRaisesRegex(gen.GenerationError, "planned_kinds.json exists but no implemented"):
            self.repo.build()

    def test_planned_vocabulary_upgrades_when_referenced(self):
        self.repo.write_vocab("planned_kinds.json", simple_vocab("planned_kinds", []))
        self.repo.write_edb("delta_pending.schema.json", schema("delta_pending", {
            "planned_kind": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/planned_kinds.json"}}))
        outputs, manifest = self.repo.build()
        self.assertEqual(manifest["planned"], [])
        self.assertIn("planned_kinds", [v["key"] for v in manifest["vocabularies"]])
        self.assertIn("vocabularies/planned_kinds.tex", outputs)

    def test_new_vocabulary_and_term_are_controlled_changes(self):
        before, _ = self.repo.build()
        self.repo.write_vocab("new_kinds.json", simple_vocab("new_kinds", [{"term": "synthetic_new",
                                                                            "definition": "New."}]))
        self.repo.write_edb("delta_pending.schema.json", schema("delta_pending", {
            "new_kind": {"type": "string", "x-civita-vocabulary": f"{VOCAB}/new_kinds.json"}}))
        data = self.repo.read_vocab("kinds.json")
        data["entries"].append({"term": "synthetic_kind_three", "definition": "Added synthetic term."})
        self.repo.write_vocab("kinds.json", data)
        after, manifest = self.repo.build()
        changed = sorted(p for p in after if before.get(p) != after[p])
        self.assertEqual(changed, ["vocabularies/catalog.tex", "vocabularies/catalog_manifest.json",
                                   "vocabularies/kinds.tex", "vocabularies/new_kinds.tex"])
        kinds = next(v for v in manifest["vocabularies"] if v["key"] == "kinds")
        self.assertEqual(kinds["terms"][-1], "synthetic_kind_three")

    def test_unreferenced_global_vocabulary_not_catalogued(self):
        self.repo.write_common("libraries/geometry/extra_vocabulary.json", simple_vocab("extra", []) | {
            "metadata": {"id": "civita.common.extra", "type": "vocabulary", "version": "1.0.0"}})
        _, manifest = self.repo.build()
        self.assertNotIn("extra_vocabulary", [v["key"] for v in manifest["vocabularies"]])
        self.assertIn("global_unreferenced", [o["class"] for o in manifest["other_resources"]])

    # --- Scientific fidelity -----------------------------------------------

    def test_terms_and_definitions_preserved(self):
        outputs, manifest = self.repo.build()
        kinds = next(v for v in manifest["vocabularies"] if v["key"] == "kinds")
        self.assertEqual(kinds["terms"], ["synthetic_kind_one", "Synthetic_Kind_Two"])
        tex = outputs["vocabularies/kinds.tex"].decode()
        self.assertLess(tex.index(gen.tt("synthetic_kind_one")), tex.index(gen.tt("Synthetic_Kind_Two")))
        self.assertIn("Second synthetic kind \\& more.", tex)

    def test_aliases_categories_and_ambiguity(self):
        outputs, _ = self.repo.build()
        materials = outputs["vocabularies/materials.tex"].decode()
        self.assertIn("\\texttt{SM}", materials)
        self.assertIn("\\texttt{synthetic\\_\\allowbreak{}category}", materials)
        self.assertIn("\\textit{Synthetic Material}", materials)
        self.assertIn("No lifecycle status is declared", materials)
        tests = outputs["vocabularies/test_kinds.tex"].decode()
        self.assertIn("synthetic\\_\\allowbreak{}pullout} (\\textit{ambiguous}: \\texttt{true})", tests)
        self.assertIn("synthetic\\_\\allowbreak{}pull} (\\textit{ambiguous}: \\texttt{false})", tests)
        self.assertIn("Definition in schema", tests)

    def test_invalid_ambiguity_flag_fails(self):
        data = self.repo.read_vocab("test_kinds.json")
        data["entries"][0]["aliases"][0] = {"alias": "synthetic_pullout"}
        self.repo.write_vocab("test_kinds.json", data)
        with self.assertRaisesRegex(gen.GenerationError, "Boolean ambiguous"):
            self.repo.build()

    def test_empty_vocabulary_documented_without_terms(self):
        outputs, manifest = self.repo.build()
        tex = outputs["vocabularies/stage_types.tex"].decode()
        self.assertIn("scientific terms have not yet been approved or populated", tex)
        self.assertIn("No canonical term is presently admissible", tex)
        self.assertNotIn("longtable", tex)
        self.assertIn(gen.tt("stages[].stage_type"), tex)
        entry = next(v for v in manifest["vocabularies"] if v["key"] == "stage_types")
        self.assertEqual((entry["term_count"], entry["terms"]), (0, []))

    def test_structured_numerical_attributes_and_units(self):
        outputs, manifest = self.repo.build()
        tex = outputs["vocabularies/bar_designations.tex"].decode()
        self.assertIn("\\texttt{synthetic\\_\\allowbreak{}standard\\_\\allowbreak{}one\\_\\allowbreak{}10} & \\#10 "
                      "& M10 & 9.5 & 71", tex)
        self.assertIn("& 19.05 & 284 & Synthetic note.", tex)
        self.assertIn("Nominal diameter [\\texttt{mm}]", tex)
        self.assertIn("Nominal area [\\texttt{mm2}]", tex)
        self.assertIn("Synthetic table \\textendash{} page 2", tex)
        self.assertIn("Global controlled vocabulary", tex)
        bar = next(v for v in manifest["vocabularies"] if v["key"] == "bar_designations")
        self.assertEqual(bar["scope"], "global")
        library = [r for r in bar["referenced_by"] if r["kind"] == "library"]
        self.assertEqual(library[0]["library_entries"], ["synthetic_layer"])
        self.assertIn("parameter \\texttt{bar\\_\\allowbreak{}designation}", tex)

    def test_specialized_source_metadata(self):
        outputs, _ = self.repo.build()
        tex = outputs["vocabularies/geometry_standards.tex"].decode()
        for expected in ("Synthetic Type A", "Synthetic locator D1", "\\texttt{in}", "1371.6", "42.333",
                         "3 decimal places", "Synthetic equivalence method.", "Synthetic limitation.",
                         "Synthetic check.", "GLOB-{}\\allowbreak{}GEO9999", "\\label{vocab:geometry_standards:synthetic_block_type_a}",
                         "659 \\texttt{in2}"):
            self.assertIn(expected, tex)
        self.assertNotIn("subsec:geometry_synthetic_block", tex)  # no such label in the manuscript

    def test_unknown_generic_geometry_fails(self):
        data = geometry_standards()
        data["entries"]["synthetic_block_type_a"]["geometry_type_version"] = "9.9.9"
        self.repo.write_common("libraries/geometry/geometry_standards.json", data)
        with self.assertRaisesRegex(gen.GenerationError, "not in the Geometry Library"):
            self.repo.build()

    def test_unsupported_formats_produce_diagnostics(self):
        cases = [
            ("kinds.json", lambda d: d.update({"unexpected_section": {}}), "unsupported vocabulary format"),
            ("kinds.json", lambda d: d["entries"][0].update({"weight": 1}), "unsupported entry fields"),
            ("kinds.json", lambda d: d.update({"library_name": "x"}), "registry is not a controlled vocabulary"),
            ("kinds.json", lambda d: d["entries"].append(dict(d["entries"][0])), "duplicate term"),
            ("kinds.json", lambda d: d["metadata"].update({"type": "library"}), "not 'vocabulary'"),
            ("kinds.json", lambda d: d["entries"][0].update({"definition": "Em \u2014 dash"}), "U\\+2014"),
        ]
        for name, mutate, message in cases:
            with self.subTest(message=message):
                repo = SyntheticRepository()
                try:
                    data = repo.read_vocab(name)
                    mutate(data)
                    repo.write_vocab(name, data)
                    with self.assertRaisesRegex(gen.GenerationError, message):
                        repo.build()
                finally:
                    repo.cleanup()

    def test_duplicate_json_keys_fail(self):
        (self.repo.edb / VOCAB / "kinds.json").write_text('{"entries": [], "entries": []}')
        with self.assertRaisesRegex(gen.GenerationError, "duplicate JSON key"):
            self.repo.build()

    def test_missing_vocabulary_fails(self):
        (self.repo.edb / VOCAB / "materials.json").unlink()
        with self.assertRaisesRegex(gen.GenerationError, "does not exist"):
            self.repo.build()

    def test_cross_references_only_to_existing_labels(self):
        outputs, _ = self.repo.build()
        self.assertIn("\\ref{sec:entity-alpha_sources}", outputs["vocabularies/kinds.tex"].decode())
        self.assertNotIn("sec:entity-beta_items", outputs["vocabularies/materials.tex"].decode())

    def test_dedicated_catalog(self):
        """A complex vocabulary is generated but documented in its own appendix (CIVITA-ADR-DOC-0001, EDD-03)."""
        config = dict(SYNTHETIC_CONFIG, dedicated={"kinds": {"label": "app:kinds", "title": "Kinds Catalog"}})
        with self.assertRaisesRegex(gen.GenerationError, "app:kinds"):
            self.repo.build(config=config)
        (self.repo.docs / "Appendix-D.tex").write_text("\\chapter{D}\\label{app:kinds}\n")
        outputs, manifest = self.repo.build(config=config)
        catalog = outputs["vocabularies/catalog.tex"].decode()
        self.assertNotIn("\\input{vocabularies/kinds}", catalog)
        self.assertIn("\\input{vocabularies/materials}", catalog)
        self.assertIn("Appendix~\\ref{app:kinds}", catalog)
        self.assertIn("vocabularies/kinds.tex", outputs)
        documented = {v["latex"]: v["documented_in"] for v in manifest["vocabularies"]}
        self.assertEqual(documented["vocabularies/kinds.tex"], "app:kinds")
        self.assertEqual(documented["vocabularies/materials.tex"], gen.APPENDIX_LABEL)

    def test_no_em_dashes(self):
        outputs, _ = self.repo.build()
        for path, data in outputs.items():
            self.assertNotIn("\u2014", data.decode("utf-8"), path)
            self.assertNotIn("---", data.decode("utf-8"), path)

    # --- Reproducibility ---------------------------------------------------

    def test_deterministic(self):
        first, _ = self.repo.build()
        second, _ = self.repo.build()
        self.assertEqual(first, second)

    def test_provenance(self):
        outputs, manifest = self.repo.build()
        self.assertEqual(manifest["generator"]["version"], gen.GENERATOR_VERSION)
        self.assertEqual(manifest["sources"]["experimental_database"]["commit"], EDB_COMMIT)
        self.assertEqual(manifest["sources"]["global"]["commit"], SCHEMA_COMMIT)
        inputs = manifest["sources"]["experimental_database"]["inputs"]
        self.assertEqual(inputs[f"{VOCAB}/kinds.json"],
                         gen.sha256((self.repo.edb / VOCAB / "kinds.json").read_bytes()))
        for entry in manifest["vocabularies"]:
            self.assertEqual(entry["latex_sha256"], gen.sha256(outputs[entry["latex"]]))
        self.assertEqual(manifest["catalog_sha256"], gen.sha256(outputs["vocabularies/catalog.tex"]))
        self.assertIn(EDB_COMMIT, outputs["vocabularies/kinds.tex"].decode())
        self.assertIn(SCHEMA_COMMIT, outputs["vocabularies/bar_designations.tex"].decode())

    def test_preserve_unchanged_provenance(self):
        _, manifest = self.repo.build()
        outputs, again = gen.build(self.repo.edb, self.repo.common, self.repo.docs, "f" * 40, "e" * 40,
                                   config=SYNTHETIC_CONFIG, previous_manifest=manifest, preserve_unchanged=True)
        self.assertEqual(again["sources"]["experimental_database"]["commit"], EDB_COMMIT)
        self.assertEqual(again["sources"]["global"]["commit"], SCHEMA_COMMIT)

    def test_invalid_commit_fails(self):
        with self.assertRaisesRegex(gen.GenerationError, "40-character"):
            gen.build(self.repo.edb, self.repo.common, self.repo.docs, "abc", SCHEMA_COMMIT,
                      config=SYNTHETIC_CONFIG)


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.repo = SyntheticRepository()
        self.addCleanup(self.repo.cleanup)
        self.original = gen.DEFAULT_CONFIG
        gen.DEFAULT_CONFIG = SYNTHETIC_CONFIG
        self.addCleanup(setattr, gen, "DEFAULT_CONFIG", self.original)

    def run_main(self, *extra):
        args = ["--edb-dir", str(self.repo.edb), "--schema-dir", str(self.repo.common), "--docs-dir",
                str(self.repo.docs), "--edb-commit", EDB_COMMIT, "--schema-commit", SCHEMA_COMMIT, *extra]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gen.main(args)
        return code, out.getvalue(), err.getvalue()

    def test_check_detects_stale_output(self):
        self.assertEqual(self.run_main()[0], 0)
        self.assertEqual(self.run_main("--check")[0], 0)
        target = self.repo.docs / "vocabularies" / "kinds.tex"
        target.write_text(target.read_text() + "% edited\n")
        code, _, err = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn("vocabularies/kinds.tex is out of date", err)

    def test_manual_file_is_not_overwritten(self):
        (self.repo.docs / "vocabularies" / "kinds.tex").write_text("Manual text.\n")
        code, _, err = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("is not a generated file", err)

    def test_stale_generated_file_removed(self):
        self.run_main()
        stale = self.repo.docs / "vocabularies" / "obsolete.tex"
        stale.write_text(gen.GENERATED_MARKER + "\n")
        code, out, _ = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("removed stale vocabularies/obsolete.tex", out)
        self.assertFalse(stale.exists())


@unittest.skipUnless(EDB_DIR and SCHEMA_DIR, "CIVITA_EDB_SCHEMA_DIR and CIVITA_SCHEMA_DIR are not both set")
class AuthoritativeSourceTests(unittest.TestCase):
    LEGACY = ("test_types_library.json", "curing_conditions.json", "devices_and_supports_library.json")

    @classmethod
    def setUpClass(cls):
        cls.edb = Path(EDB_DIR).resolve()
        cls.common = Path(SCHEMA_DIR).resolve()
        cls.edb_commit = gen.git_commit(cls.edb, allow_dirty=False)
        cls.schema_commit = gen.git_commit(cls.common, allow_dirty=False)
        cls.outputs, cls.manifest = gen.build(cls.edb, cls.common, DOCS, cls.edb_commit, cls.schema_commit)
        cls.by_key = {v["key"]: v for v in cls.manifest["vocabularies"]}

    def test_every_schema_vocabulary_once(self):
        referenced = set()
        for path in sorted(self.edb.glob("*.schema.json")):
            found = []
            gen.walk_annotations(json.loads(path.read_text()), "", found)
            referenced |= {value for _, key, value in found if key == "x-civita-vocabulary"}
        documented = {v["path"] for v in self.manifest["vocabularies"] if v["scope"] == "experimental"}
        self.assertEqual(documented, referenced)
        self.assertEqual(len(self.by_key), len(self.manifest["vocabularies"]))

    def test_legacy_resources_are_not_authoritative(self):
        paths = {Path(v["path"]).name for v in self.manifest["vocabularies"]}
        for name in self.LEGACY:
            self.assertNotIn(name, paths)
        classes = {Path(o["path"]).name: o["class"] for o in self.manifest["other_resources"]}
        self.assertEqual(classes["test_types_library.json"], "superseded")
        self.assertEqual(classes["curing_conditions.json"], "superseded")
        # BI-F14 (CIVITA-ADR-EDB-0018): the three legacy interface resources are superseded and nonauthoritative.
        for name in ("devices_and_supports_library.json", "thermal_boundary_conditions.json",
                     "hygral_boundary_conditions.json"):
            self.assertEqual(classes[name], "superseded", name)
            self.assertIn("BI-F14", gen.RESOURCE_CLASSIFICATION[name]["basis"])
            self.assertIn("nonauthoritative under BI-F14", gen.RESOURCE_CLASSIFICATION[name]["note"])
            self.assertNotIn("review during the development", gen.RESOURCE_CLASSIFICATION[name]["note"])
        catalog = self.outputs["vocabularies/catalog.tex"].decode()
        self.assertNotIn("Devices and Supports Vocabularies", catalog)
        self.assertNotIn("Retained for review during the development of the Boundary Interfaces entity", catalog)

    def test_tests_vocabularies_follow_the_source(self):
        for key in ("test_types", "conditioning_types"):
            data = json.loads((self.edb / gen.EDB_VOCAB_DIR / f"{key}.json").read_text())
            self.assertEqual(self.by_key[key]["terms"], [e["term"] for e in data["entries"]])
            if not data["entries"]:
                self.assertIn("No canonical term is presently admissible",
                              self.outputs[f"vocabularies/{key}.tex"].decode())

    def test_planned_architecture_vocabularies(self):
        for item in gen.PLANNED_VOCABULARIES:
            stem = Path(item["file"]).stem
            if (self.edb / gen.EDB_VOCAB_DIR / item["file"]).is_file():
                self.assertIn(stem, self.by_key)
            else:
                self.assertNotIn(stem, self.by_key)
                self.assertIn(item["file"], [Path(p["path"]).name for p in self.manifest["planned"]])

    def test_terms_match_the_json_exactly(self):
        for entry in self.manifest["vocabularies"]:
            root = self.edb if entry["scope"] == "experimental" else self.common
            data = json.loads((root / entry["path"]).read_text(encoding="utf-8"))
            container = data.get("entries", data.get("terms"))
            expected = list(container) if isinstance(container, dict) else [e["term"] for e in container]
            self.assertEqual(entry["terms"], expected, entry["key"])
            self.assertEqual(entry["sha256"], gen.sha256((root / entry["path"]).read_bytes()))

    def test_definitions_aliases_and_numbers_rendered(self):
        for entry in self.manifest["vocabularies"]:
            data = json.loads((self.edb / entry["path"]).read_text()) if entry["scope"] == "experimental" else None
            if data is None:
                continue
            tex = self.outputs[entry["latex"]].decode()
            for item in data.get("entries", data.get("terms", [])):
                if "definition" in item:
                    self.assertIn(gen.prose(item["definition"], "test"), tex, item["term"])
                for alias in item.get("aliases", []):
                    text = alias if isinstance(alias, str) else alias["alias"]
                    self.assertIn(gen.tt(text), tex)
        bars = json.loads((self.common / self.by_key["bar_designations"]["path"]).read_text(),
                          parse_float=str, parse_int=str)
        tex = self.outputs["vocabularies/bar_designations.tex"].decode()
        for key, item in bars["entries"].items():
            self.assertIn(f"& {item['bar_nominal_diameter']} & {item['bar_nominal_area']}", tex, key)

    def test_geometry_standards_terms_labelled(self):
        data = json.loads((self.common / self.by_key["geometry_standards"]["path"]).read_text())
        tex = self.outputs["vocabularies/geometry_standards.tex"].decode()
        for term in data["entries"]:
            self.assertIn(f"\\label{{vocab:geometry_standards:{term}}}", tex)
        self.assertNotIn("\"parameters\"", tex)  # generic geometry definitions are not reproduced

    def test_appendix_c_references_appendix_b(self):
        for entry in self.manifest["vocabularies"]:
            for ref in entry["referenced_by"]:
                if ref["kind"] == "property":
                    schema_tex = (DOCS / "schemas" / f"{ref['entity']}.tex").read_text()
                    self.assertIn(f"\\ref{{{entry['label']}}}", schema_tex)
        self.assertIn("\\ref{vocab:geometry_standards}", (DOCS / "schemas" / "geometries.tex").read_text())

    def _conditioning_vocabulary(self, data):
        return gen.Vocabulary("conditioning_types", "experimental", gen.EDB_REPOSITORY, self.edb_commit,
                              gen.EDB_VOCAB_DIR + "/conditioning_types.json", data, b"")

    def test_conditioning_vocabularies_rendered_completely(self):
        # CIVITA-ADR-EDB-0016: every term, alias, parameter, admissible value, typical purpose,
        # applicable standard and standard verification record appears in Appendix C.
        data = json.loads((self.edb / gen.EDB_VOCAB_DIR / "conditioning_types.json").read_text())
        tex = self.outputs["vocabularies/conditioning_types.tex"].decode()
        self.assertEqual(self.by_key["conditioning_types"]["terms"],
                         ["air_exposure", "sealed_storage", "water_immersion", "surface_wetting", "unspecified"])
        for key in data["conventions"]:
            self.assertIn(gen.escape(gen.sentence_case(key)) + ":", tex)
        for entry in data["entries"]:
            self.assertIn(f"\\label{{vocab:conditioning_types:{entry['term']}}}", tex)
            self.assertIn(gen.prose(entry["temperature_interpretation"], "test"), tex)
            for key in ("includes", "excludes", "interpretation"):
                for item in entry[key]:
                    self.assertIn(gen.prose(item, "test"), tex)
            for alias in entry["aliases"]:
                flag = "true" if alias["ambiguous"] else "false"
                self.assertIn(gen.tt(alias["alias"]) + r" (\textit{ambiguous}: \texttt{" + flag + "})", tex)
            for purpose in entry["typical_purposes"]:
                self.assertIn(gen.tt(purpose), tex)
            for param in entry["parameters"]:
                self.assertIn(gen.tt(param["name"]), tex)
                self.assertIn(gen.prose(param["description"], "test"), tex)
                for value in param.get("values", []):
                    self.assertIn(gen.tt(value["value"]) + ": " + gen.prose(value["definition"], "test"), tex)
        for designation, standard in data["conditioning_standards"].items():
            self.assertIn(r"\subparagraph{" + gen.escape(designation) + "}", tex)
            for key in ("procedure_evidence", "verification_limitations", "notes"):
                if key in standard:
                    self.assertIn(gen.prose(standard[key], "test"), tex)
        self.assertIn("parameters} is prohibited for this type", tex)
        purposes = json.loads((self.edb / gen.EDB_VOCAB_DIR / "conditioning_purposes.json").read_text())
        self.assertEqual(self.by_key["conditioning_purposes"]["terms"], [e["term"] for e in purposes["entries"]])
        self.assertEqual(len(purposes["entries"]), 9)

    def test_conditioning_types_format_fails_closed(self):
        data = json.loads((self.edb / gen.EDB_VOCAB_DIR / "conditioning_types.json").read_text())
        labels = set()
        gen.render_conditioning_types(self._conditioning_vocabulary(copy.deepcopy(data)), labels)
        mutations = {
            "unknown top-level field": lambda d: d.update(extra="x"),
            "unknown entry field": lambda d: d["entries"][0].update(extra="x"),
            "unknown parameter field": lambda d: d["entries"][1]["parameters"][0].update(unit="x"),
            "non-string parameter": lambda d: d["entries"][1]["parameters"][0].update(type="number"),
            "values and min_length": lambda d: d["entries"][1]["parameters"][0].update(min_length=1),
            "malformed value": lambda d: d["entries"][1]["parameters"][0]["values"][0].update(note="x"),
            "unknown standard": lambda d: d["entries"][0]["applicable_standards"].append("SYNTHETIC-1"),
            "unused standard": lambda d: d["conditioning_standards"].update(
                {"SYNTHETIC-2": d["conditioning_standards"]["ASTM C511"]}),
            "unknown standard field": lambda d: d["conditioning_standards"]["ASTM C511"].update(title="x"),
            "missing standard status": lambda d: d["conditioning_standards"]["ASTM C511"].pop("status"),
            "malformed alias": lambda d: d["entries"][0]["aliases"][0].pop("ambiguous"),
            "duplicate term": lambda d: d["entries"][1].update(term=d["entries"][0]["term"]),
        }
        for name, mutate in mutations.items():
            mutated = copy.deepcopy(data)
            mutate(mutated)
            with self.subTest(name), self.assertRaises(gen.GenerationError):
                gen.render_conditioning_types(self._conditioning_vocabulary(mutated), labels)

    def test_committed_output_is_current(self):
        committed = json.loads((DOCS / gen.MANIFEST_FILE).read_text())
        if (committed["sources"]["experimental_database"]["commit"] != self.edb_commit
                or committed["sources"]["global"]["commit"] != self.schema_commit):
            outputs, _ = gen.build(self.edb, self.common, DOCS, self.edb_commit, self.schema_commit,
                                   previous_manifest=committed, preserve_unchanged=True)
        else:
            outputs = self.outputs
        for path, data in outputs.items():
            self.assertEqual((DOCS / path).read_bytes(), data, f"{path} differs from regeneration")


if __name__ == "__main__":
    unittest.main()
