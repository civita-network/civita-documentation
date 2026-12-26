"""Regression tests for the Appendix C generator (scripts/generate_schema_reference.py).

The authoritative-source tests need a clean checkout of
civita-network/civita-experimental-database-schema named by the environment
variable CIVITA_EDB_SCHEMA_DIR. Without it they are skipped. The synthetic tests
build isolated schema repositories in temporary directories; their entities
(alpha_sources, beta_items, gamma_records, ...) are clearly synthetic and are
never written to the authoritative database.
"""

from __future__ import annotations

import copy
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("generate_schema_reference",
                                              DOCS / "scripts" / "generate_schema_reference.py")
gen = importlib.util.module_from_spec(SPEC)
sys.modules["generate_schema_reference"] = gen
SPEC.loader.exec_module(gen)

EDB_DIR = os.environ.get("CIVITA_EDB_SCHEMA_DIR")
FAKE_COMMIT = "0123456789abcdef0123456789abcdef01234567"
DRAFT = "https://json-schema.org/draft/2020-12/schema"


def reverse_keys(value):
    """Return a deep copy with every object's keys in reverse order."""
    if isinstance(value, dict):
        return {key: reverse_keys(value[key]) for key in reversed(list(value))}
    if isinstance(value, list):
        return [reverse_keys(item) for item in value]
    return value


def synthetic_hierarchy(extra_entities=None):
    hierarchy = {
        "metadata": {"id": "synthetic.hierarchy", "title": "Synthetic hierarchy", "description": "Synthetic.",
                     "type": "database_hierarchy", "version": "0.0.1", "status": "draft"},
        "source_association": {
            "field": "source_id", "source_entity": "alpha_sources", "applies_to": "all_entities",
            "description": "Synthetic source association.", "submission_scope": "single_source",
            "validation_rules": ["Synthetic dataset rule."]},
        "database_hierarchy": {
            "alpha_sources": {"identifier": "source_id", "format": "SRC0001",
                              "description": "Synthetic top-level entity.",
                              "children": ["beta_items", "gamma_records", "delta_pending"]},
            "beta_items": {"identifier": "beta_id", "format": "BET0001", "parent": "source",
                           "relationship": "many_to_one", "description": "Synthetic reusable item.",
                           "children": ["gamma_records"]},
            "gamma_records": {"identifier": "gamma_id", "format": "GAM0001",
                              "parents": ["source", "beta_items"],
                              "relationship": {"source": "many_to_one", "beta_items": "many_to_one_optional"},
                              "description": "Synthetic record with an optional parent.",
                              "validation_rules": ["Synthetic cross-record rule."]},
            "delta_pending": {"identifier": "delta_id", "format": "DLT0001", "parent": "source",
                              "relationship": "many_to_one", "description": "Synthetic entity without a schema."},
        },
    }
    if extra_entities:
        hierarchy["database_hierarchy"].update(extra_entities)
    return hierarchy


def schema_header(key, title):
    return {
        "$schema": DRAFT,
        "$id": f"https://civita.network/schemas/experimental/{key}.schema.json",
        "title": title, "description": f"Synthetic {title}.",
        "metadata": {"id": f"civita.experimental.{key}", "title": title, "description": f"Synthetic {title}.",
                     "type": "record_schema", "version": "1.0.0", "status": "draft"},
    }


def alpha_schema():
    schema = schema_header("alpha_sources", "Alpha schema")
    schema.update({"type": "object", "additionalProperties": False, "required": ["source_id", "title"],
                   "properties": {
                       "source_id": {"type": "string", "description": "Synthetic source identifier.",
                                     "pattern": "^SRC[0-9]{4}$"},
                       "title": {"type": "string", "description": "Synthetic title.", "minLength": 1},
                       "year": {"type": "integer", "description": "Synthetic year.", "minimum": 1800,
                                "maximum": 2100},
                       "kind": {"type": "string", "description": "Synthetic vocabulary-controlled kind.",
                                "x-civita-vocabulary": "vocab/kinds.json"},
                   }})
    return schema


def beta_schema():
    schema = schema_header("beta_items", "Beta schema")
    schema.update({
        "$comment": "Synthetic validation note.",
        "type": "object", "additionalProperties": False,
        "required": ["beta_id", "source_id", "mode"],
        "properties": {
            "beta_id": {"type": "string", "description": "Synthetic item identifier.", "pattern": "^BET[0-9]{4}$"},
            "source_id": {"type": "string", "description": "Synthetic source.", "pattern": "^SRC[0-9]{4}$"},
            "mode": {"type": "string", "description": "Synthetic mode.", "enum": ["first", "second"]},
            "first_value": {"type": "number", "description": "Synthetic value required in first mode.",
                            "exclusiveMinimum": 0, "x-civita-unit": "mm"},
            "second_value": {"type": "number"},
            "ratio": {"type": "number", "description": "Synthetic ratio.", "minimum": 0, "maximum": 1,
                      "default": 0.5},
            "tags": {"type": "array", "description": "Synthetic distinct tags.", "minItems": 1, "maxItems": 4,
                     "uniqueItems": True, "items": {"type": "string", "minLength": 1}},
            "curve": {"$ref": "#/$defs/curve"},
            "stages": {"type": "array", "description": "Synthetic stages.", "minItems": 1,
                       "items": {"type": "object", "additionalProperties": False, "required": ["stage_type"],
                                 "properties": {
                                     "stage_type": {"type": "string", "description": "Synthetic stage type.",
                                                    "enum": ["wet", "dry"]},
                                     "duration": {"type": "number", "description": "Synthetic duration.",
                                                  "minimum": 0, "x-civita-unit": "days"}}}},
        },
        "allOf": [
            {"if": {"required": ["mode"], "properties": {"mode": {"const": "first"}}},
             "then": {"required": ["first_value"]}},
            {"if": {"required": ["mode"], "properties": {"mode": {"const": "second"}}},
             "then": {"properties": {"first_value": False}}},
        ],
        "oneOf": [{"required": ["second_value"]}, {"required": ["ratio"]}],
        "$defs": {"curve": {"type": "object", "description": "Synthetic nested curve.",
                            "additionalProperties": False, "required": ["x", "y"],
                            "properties": {"x": {"type": "array", "description": "Synthetic abscissa.",
                                                 "minItems": 2, "items": {"type": "number"}},
                                           "y": {"type": "array", "description": "Synthetic ordinate.",
                                                 "minItems": 2, "items": {"type": "number"}}}}},
    })
    return schema


def gamma_schema():
    schema = schema_header("gamma_records", "Gamma schema")
    schema.update({"type": "object", "additionalProperties": False, "required": ["gamma_id", "source_id"],
                   "properties": {
                       "gamma_id": {"type": "string", "description": "Synthetic record identifier.",
                                    "pattern": "^GAM[0-9]{4}$"},
                       "source_id": {"type": "string", "description": "Synthetic source.",
                                     "pattern": "^SRC[0-9]{4}$"},
                       "beta_id": {"type": "string", "description": "Optional synthetic item.",
                                   "pattern": "^BET[0-9]{4}$"},
                       "flag": {"type": "string", "description": "Synthetic flag.", "enum": ["yes", "no"]},
                       "note": {"type": "string", "description": "Synthetic note; requires flag."},
                   },
                   "dependentRequired": {"note": ["flag"]}})
    return schema


def delta_schema():
    schema = schema_header("delta_pending", "Delta schema")
    schema.update({"type": "object", "additionalProperties": False, "required": ["delta_id", "source_id"],
                   "properties": {
                       "delta_id": {"type": "string", "description": "Synthetic delta identifier.",
                                    "pattern": "^DLT[0-9]{4}$"},
                       "source_id": {"type": "string", "description": "Synthetic source.",
                                     "pattern": "^SRC[0-9]{4}$"},
                       "size": {"type": "number", "description": "Synthetic size."}}})
    return schema


class SyntheticRepository:
    """A temporary schema repository and documentation tree."""

    def __init__(self, hierarchy=None, schemas=None, transform=None):
        self.root = Path(tempfile.mkdtemp(prefix="civita-appc-"))
        self.schema_dir = self.root / "edb"
        self.docs_dir = self.root / "docs"
        (self.schema_dir / "vocab").mkdir(parents=True)
        (self.docs_dir / OUTPUT).mkdir(parents=True)
        (self.docs_dir / "Appendix-B.tex").write_text("\\chapter{B}\\label{app:experimental-vocabularies}\n")
        transform = transform or (lambda value: value)
        self.write("database_hierarchy.json", transform(hierarchy or synthetic_hierarchy()))
        self.write("vocab/kinds.json", transform({"metadata": {"version": "1.0.0", "status": "draft"},
                                                  "entries": [{"term": "synthetic_a"}, {"term": "synthetic_b"}]}))
        for key, schema in (schemas if schemas is not None else
                            {"alpha_sources": alpha_schema(), "beta_items": beta_schema(),
                             "gamma_records": gamma_schema()}).items():
            self.write(f"{key}.schema.json", transform(schema))

    def write(self, relative, value):
        path = self.schema_dir / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, indent=2) + "\n")

    def build(self):
        return gen.build(self.schema_dir, self.docs_dir, FAKE_COMMIT, gen.DEFAULT_REPOSITORY)

    def run(self, *extra):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gen.main(["--schema-dir", str(self.schema_dir), "--docs-dir", str(self.docs_dir),
                             "--source-commit", FAKE_COMMIT, *extra])
        return code, out.getvalue(), err.getvalue()

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)


OUTPUT = gen.OUTPUT_DIR


def field_rows(tex: str) -> dict[str, str]:
    """Map rendered field names in field tables to their requirement cell."""
    rows = {}
    for line in tex.splitlines():
        match = re.match(r"\\texttt\{(.+?)\} & (.+?) & (Required|Optional|Conditional \([^)]*\)) & ", line)
        if match:
            name = match.group(1).replace(r"\_\allowbreak{}", "_").replace(r"\allowbreak{}", "")
            rows[name] = match.group(3)
    return rows


class SyntheticTests(unittest.TestCase):
    def setUp(self):
        self.repo = SyntheticRepository()

    def tearDown(self):
        self.repo.cleanup()

    def test_completeness_and_order(self):
        outputs, manifest = self.repo.build()
        catalog = outputs[gen.CATALOG_FILE].decode()
        inputs = re.findall(r"\\input\{schemas/([a-z_]+)\}", catalog)
        self.assertEqual(inputs, ["alpha_sources", "beta_items", "gamma_records", "delta_pending"])
        self.assertEqual(manifest["entity_count"], 4)
        self.assertEqual(manifest["implemented_schema_count"], 3)
        self.assertEqual(sorted(outputs), sorted([gen.CATALOG_FILE, gen.MANIFEST_FILE] +
                                                 [f"schemas/{k}.tex" for k in inputs]))

    def test_parents_precede_children(self):
        hierarchy = synthetic_hierarchy()
        children = hierarchy["database_hierarchy"]["alpha_sources"]["children"]
        children.reverse()  # gamma_records would come first without dependency ordering
        repo = SyntheticRepository(hierarchy=hierarchy)
        try:
            _, manifest = repo.build()
            order = [entry["entity"] for entry in manifest["entities"]]
            self.assertLess(order.index("beta_items"), order.index("gamma_records"))
            self.assertEqual(order[0], "alpha_sources")
        finally:
            repo.cleanup()

    def test_requirement_classification(self):
        outputs, _ = self.repo.build()
        beta = field_rows(outputs["schemas/beta_items.tex"].decode())
        self.assertEqual(beta["beta_id"], "Required")
        self.assertEqual(beta["mode"], "Required")
        self.assertTrue(beta["first_value"].startswith("Conditional"))
        self.assertTrue(beta["second_value"].startswith("Conditional"))
        self.assertTrue(beta["ratio"].startswith("Conditional"))
        self.assertEqual(beta["tags"], "Optional")
        self.assertEqual(beta["stage_type"], "Required")
        self.assertEqual(beta["duration"], "Optional")
        gamma = field_rows(outputs["schemas/gamma_records.tex"].decode())
        self.assertTrue(gamma["flag"].startswith("Conditional"))
        self.assertEqual(gamma["note"], "Optional")  # the trigger of dependentRequired is not conditional

    def test_conditional_rules_text(self):
        tex = self.repo.build()[0]["schemas/beta_items.tex"].decode()
        self.assertIn(r"When \texttt{mode} is \texttt{first}, \texttt{first\_\allowbreak{}value} is required.", tex)
        self.assertIn(r"When \texttt{mode} is \texttt{second}, \texttt{first\_\allowbreak{}value} is prohibited.", tex)
        self.assertIn("Exactly one of the branches requiring", tex)
        self.assertIn(r"/\allowbreak{}allOf/\allowbreak{}0/\allowbreak{}if", tex)
        gamma = self.repo.build()[0]["schemas/gamma_records.tex"].decode()
        self.assertIn(r"If \texttt{note} is present, \texttt{flag} is required.", gamma)

    def test_constraints_units_defaults(self):
        tex = self.repo.build()[0]["schemas/beta_items.tex"].decode()
        self.assertIn(r"\textit{Units:} \texttt{mm}", tex)
        self.assertIn(r"Range: $(0,\ \infty)$", tex)
        self.assertIn(r"Range: $[0,\ 1]$", tex)
        self.assertIn(r"\textit{Default:} $0.5$", tex)
        self.assertIn(r"Admissible values: \texttt{first}, \texttt{second}", tex)
        self.assertIn("Items must be distinct.", tex)
        self.assertIn("Maximum number of items: 4.", tex)
        self.assertIn(r"\textit{No description is provided in the schema.}", tex)
        self.assertIn(r"\textit{Units:} \texttt{days}", tex)
        alpha = self.repo.build()[0]["schemas/alpha_sources.tex"].decode()
        self.assertIn("It contains two terms at this revision.", alpha)
        self.assertIn(r"Range: $[1800,\ 2100]$", alpha)

    def test_units_not_invented(self):
        tex = self.repo.build()[0]["schemas/beta_items.tex"].decode()
        row = next(line for line in tex.splitlines() if line.startswith(r"\texttt{second\_\allowbreak{}value}"))
        self.assertNotIn("Units", row)
        self.assertNotIn("Default", row)

    def test_nested_ref_and_arrays(self):
        tex = self.repo.build()[0]["schemas/beta_items.tex"].decode()
        self.assertIn(r"\subsection{Nested Structures}", tex)
        self.assertIn(r"\paragraph{\texttt{curve}}", tex)
        self.assertIn(r"\paragraph{\texttt{stages[\allowbreak{}]}}", tex)
        self.assertIn(r"Defined by \texttt{\char35{}/\allowbreak{}\char36{}defs/\allowbreak{}curve}", tex)
        self.assertIn("array of number", tex)

    def test_relationships(self):
        outputs, _ = self.repo.build()
        gamma = outputs["schemas/gamma_records.tex"].decode()
        self.assertIn(r"\texttt{many\_\allowbreak{}to\_\allowbreak{}one\_\allowbreak{}optional} (many-to-one, optional)"
                      r" & \texttt{beta\_\allowbreak{}id} (Optional)", gamma)
        beta = outputs["schemas/beta_items.tex"].decode()
        self.assertIn(r"\texttt{beta\_\allowbreak{}id} in the child schema (Optional)", beta)
        delta = outputs["schemas/delta_pending.tex"].decode()
        self.assertIn("Entity schema not implemented.", delta)

    def test_hierarchy_only_entry(self):
        tex = self.repo.build()[0]["schemas/delta_pending.tex"].decode()
        self.assertIn("Hierarchy only.", tex)
        self.assertIn(r"\textit{Detailed field-level documentation will be generated when the corresponding "
                      r"authoritative entity schema becomes available.}", tex)
        self.assertNotIn(r"\begin{longtable}{" + gen.TABLE_SPEC, tex)
        self.assertIn(r"\texttt{DLT0001}", tex)

    def test_new_schema_upgrades_entity(self):
        self.repo.write("delta_pending.schema.json", delta_schema())
        outputs, manifest = self.repo.build()
        tex = outputs["schemas/delta_pending.tex"].decode()
        self.assertNotIn("Hierarchy only.", tex)
        self.assertIn("Implemented entity schema", tex)
        self.assertIn("size", field_rows(tex))
        entry = next(e for e in manifest["entities"] if e["entity"] == "delta_pending")
        self.assertEqual(entry["implementation"], "schema")

    def test_new_entity_appears(self):
        hierarchy = synthetic_hierarchy({"epsilon_new": {
            "identifier": "epsilon_id", "format": "EPS0001", "parent": "gamma_records",
            "relationship": "many_to_one", "description": "Synthetic newly added entity."}})
        repo = SyntheticRepository(hierarchy=hierarchy)
        try:
            outputs, manifest = repo.build()
            self.assertEqual(manifest["entity_count"], 5)
            self.assertIn("schemas/epsilon_new.tex", outputs)
            self.assertEqual(manifest["entities"][-1]["entity"], "epsilon_new")
            gamma = outputs["schemas/gamma_records.tex"].decode()
            self.assertIn("Epsilon New", gamma)  # derived child relationship
            self.assertIn("not listed among the children of this entity", gamma)
        finally:
            repo.cleanup()

    def test_legacy_files_do_not_replace_schemas(self):
        legacy = delta_schema()
        self.repo.write("delta_pending_schema.json", legacy)  # legacy naming is ignored
        _, manifest = self.repo.build()
        entry = next(e for e in manifest["entities"] if e["entity"] == "delta_pending")
        self.assertEqual(entry["implementation"], "hierarchy_only")
        legacy["$schema"] = "http://json-schema.org/draft-07/schema#"
        self.repo.write("delta_pending.schema.json", legacy)
        with self.assertRaisesRegex(gen.GenerationError, "legacy schemas are not rendered"):
            self.repo.build()
        legacy = delta_schema()
        legacy["metadata"]["type"] = "legacy_registry"
        self.repo.write("delta_pending.schema.json", legacy)
        with self.assertRaisesRegex(gen.GenerationError, "not a modern entity schema"):
            self.repo.build()

    def test_unknown_schema_file_fails(self):
        self.repo.write("zeta_unknown.schema.json", delta_schema())
        with self.assertRaisesRegex(gen.GenerationError, "do not correspond to hierarchy entities"):
            self.repo.build()

    def test_unsupported_construct_fails(self):
        schema = beta_schema()
        schema["properties"]["tags"]["contains"] = {"const": "x"}
        self.repo.write("beta_items.schema.json", schema)
        with self.assertRaisesRegex(gen.GenerationError, "unsupported keyword 'contains'"):
            self.repo.build()

    def test_unsupported_condition_fails(self):
        schema = beta_schema()
        schema["allOf"][0]["if"] = {"properties": {"mode": {"const": "first"}}}  # true when mode is absent
        self.repo.write("beta_items.schema.json", schema)
        with self.assertRaises(gen.GenerationError):
            self.repo.build()

    def test_identifier_mismatch_fails(self):
        schema = beta_schema()
        schema["properties"]["beta_id"]["pattern"] = "^BTA[0-9]{4}$"
        self.repo.write("beta_items.schema.json", schema)
        with self.assertRaisesRegex(gen.GenerationError, "does not match the hierarchy format"):
            self.repo.build()

    def test_missing_vocabulary_fails(self):
        (self.repo.schema_dir / "vocab" / "kinds.json").unlink()
        with self.assertRaisesRegex(gen.GenerationError, "does not exist"):
            self.repo.build()

    def test_missing_cross_reference_label_fails(self):
        (self.repo.docs_dir / "Appendix-B.tex").write_text("\\chapter{B}\n")
        with self.assertRaisesRegex(gen.GenerationError, "app:experimental-vocabularies"):
            self.repo.build()

    def test_duplicate_json_keys_fail(self):
        path = self.repo.schema_dir / "gamma_records.schema.json"
        text = path.read_text().replace('"required": [', '"title": "Duplicate", "required": [', 1)
        path.write_text(text.replace('"title": "Gamma schema",', '"title": "Gamma schema", "title": "Again",', 1))
        with self.assertRaisesRegex(gen.GenerationError, "duplicate JSON key"):
            self.repo.build()

    def test_deterministic_and_key_order_independent(self):
        first, manifest_a = self.repo.build()
        second, _ = self.repo.build()
        self.assertEqual(first, second)
        shuffled = SyntheticRepository(transform=reverse_keys)
        try:
            third, manifest_b = shuffled.build()
            for path in first:
                if path.endswith(".tex"):
                    self.assertEqual(first[path], third[path], path)
            self.assertNotEqual(manifest_a["source"]["hierarchy_sha256"], manifest_b["source"]["hierarchy_sha256"])
        finally:
            shuffled.cleanup()

    def test_provenance(self):
        outputs, manifest = self.repo.build()
        self.assertEqual(manifest["source"]["commit"], FAKE_COMMIT)
        hierarchy_bytes = (self.repo.schema_dir / "database_hierarchy.json").read_bytes()
        self.assertEqual(manifest["source"]["hierarchy_sha256"], gen.sha256(hierarchy_bytes))
        for entry in manifest["entities"]:
            self.assertEqual(entry["latex_sha256"], gen.sha256(outputs[entry["latex"]]))
            if entry["implementation"] == "schema":
                raw = (self.repo.schema_dir / entry["schema_path"]).read_bytes()
                self.assertEqual(entry["schema_sha256"], gen.sha256(raw))
        self.assertEqual(manifest["catalog_sha256"], gen.sha256(outputs[gen.CATALOG_FILE]))
        self.assertIn(f"blob/{FAKE_COMMIT}/beta_items.schema.json", outputs["schemas/beta_items.tex"].decode())

    def test_check_detects_stale_output(self):
        code, _, _ = self.repo.run()
        self.assertEqual(code, 0)
        code, out, _ = self.repo.run("--check")
        self.assertEqual(code, 0, out)
        target = self.repo.docs_dir / "schemas" / "beta_items.tex"
        target.write_text(target.read_text() + "% stale\n")
        code, _, err = self.repo.run("--check")
        self.assertEqual(code, 1)
        self.assertIn("out of date", err)

    def test_manual_file_is_not_overwritten(self):
        (self.repo.docs_dir / "schemas" / "beta_items.tex").write_text("Manual text.\n")
        code, _, err = self.repo.run()
        self.assertEqual(code, 1)
        self.assertIn("not a generated file", err)

    def test_preserve_unchanged_provenance(self):
        outputs, manifest = self.repo.build()
        previous = copy.deepcopy(manifest)
        previous["source"]["commit"] = "f" * 40
        _, kept = gen.build(self.repo.schema_dir, self.repo.docs_dir, FAKE_COMMIT, gen.DEFAULT_REPOSITORY,
                            previous, True)
        self.assertEqual(kept["source"]["commit"], "f" * 40)


@unittest.skipUnless(EDB_DIR, "CIVITA_EDB_SCHEMA_DIR is not set")
class AuthoritativeSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema_dir = Path(EDB_DIR).resolve()
        cls.commit = subprocess.run(["git", "-C", str(cls.schema_dir), "rev-parse", "HEAD"], check=True,
                                    capture_output=True, text=True).stdout.strip()
        cls.outputs, cls.manifest = gen.build(cls.schema_dir, DOCS, cls.commit, gen.DEFAULT_REPOSITORY)
        cls.hierarchy = json.loads((cls.schema_dir / "database_hierarchy.json").read_text())

    def test_every_hierarchy_entity_once(self):
        keys = set(self.hierarchy["database_hierarchy"])
        catalog = self.outputs[gen.CATALOG_FILE].decode()
        inputs = re.findall(r"\\input\{schemas/([a-z_]+)\}", catalog)
        self.assertEqual(sorted(inputs), sorted(keys))
        self.assertEqual(len(inputs), len(set(inputs)))
        self.assertEqual(self.manifest["entity_count"], len(keys))

    def test_implementation_status_matches_files(self):
        for entry in self.manifest["entities"]:
            exists = (self.schema_dir / f"{entry['entity']}.schema.json").is_file()
            self.assertEqual(entry["implementation"], "schema" if exists else "hierarchy_only", entry["entity"])
            tex = self.outputs[entry["latex"]].decode()
            if exists:
                self.assertIn("Implemented entity schema", tex)
            else:
                self.assertIn("Detailed field-level documentation will be generated", tex)

    def test_identifiers_and_metadata(self):
        for entry in self.manifest["entities"]:
            spec = self.hierarchy["database_hierarchy"][entry["entity"]]
            self.assertEqual(entry["identifier"], spec["identifier"])
            self.assertEqual(entry["format"], spec.get("format"))
            tex = self.outputs[entry["latex"]].decode()
            if spec.get("format"):
                self.assertIn(r"\texttt{" + spec["format"] + "}", tex)
            if entry["implementation"] == "schema":
                schema = json.loads((self.schema_dir / entry["schema_path"]).read_text())
                self.assertEqual(entry["schema_version"], schema["metadata"]["version"])
                self.assertEqual(entry["schema_status"], schema["metadata"]["status"])
                self.assertEqual(entry["metadata_id"], schema["metadata"]["id"])
                self.assertEqual(entry["schema_id"], schema["$id"])

    def test_top_level_fields_and_requirements(self):
        for entry in self.manifest["entities"]:
            if entry["implementation"] != "schema":
                continue
            schema = json.loads((self.schema_dir / entry["schema_path"]).read_text())
            record = schema["items"] if schema.get("type") == "array" else schema
            rows = field_rows(self.outputs[entry["latex"]].decode())
            for name in record["properties"]:
                self.assertIn(name, rows, f"{entry['entity']}.{name}")
                if name in record.get("required", []):
                    self.assertEqual(rows[name], "Required", f"{entry['entity']}.{name}")
                else:
                    self.assertNotEqual(rows[name], "Required", f"{entry['entity']}.{name}")
            self.assertEqual(sorted(entry["top_level_fields"]), sorted(record["properties"]))

    def test_known_conditional_fields(self):
        expected = {"specimens": ["printing_id"], "reinforcement_materials": ["yield_strength_mpa",
                                                                               "ultimate_strength_mpa"],
                    "tests": ["test_standard", "test_standard_compliance"]}
        for key, names in expected.items():
            path = f"schemas/{key}.tex"
            if path not in self.outputs or not (self.schema_dir / f"{key}.schema.json").is_file():
                continue
            rows = field_rows(self.outputs[path].decode())
            for name in names:
                if name in rows:
                    self.assertTrue(rows[name].startswith("Conditional"), f"{key}.{name}: {rows[name]}")

    def test_test_type_definitions(self):
        """Every approved test type is documented with its parameters and standards and their status."""
        tests_schema = self.schema_dir / "tests.schema.json"
        if not tests_schema.is_file():
            self.skipTest("tests.schema.json is not in the checkout")
        schema = json.loads(tests_schema.read_text())
        definitions = schema["$defs"]["test_types"].get("$defs", {})
        tex = self.outputs["schemas/tests.tex"].decode()
        if not definitions:
            self.assertNotIn(r"\subsection{Test Type Definitions}", tex)
            return
        self.assertIn(r"\subsection{Test Type Definitions}", tex)
        catalogue = schema.get("x-civita-test-standards", {})
        for name, definition in definitions.items():
            heading = r"\subsubsection*{Test type " + gen.tt(name) + "}"
            self.assertIn(heading, tex)
            section = tex.split(heading, 1)[1]
            section = re.split(r"\\subsubsection\*\{|\\subsection\{", section, maxsplit=1)[0]
            parameters = definition["properties"]["parameters"]
            rows = field_rows(section)
            for parameter in parameters["properties"]:
                self.assertIn(parameter, rows, f"{name}.{parameter}")
                expected = "Required" if parameter in parameters.get("required", []) else None
                if expected:
                    self.assertEqual(rows[parameter], expected, f"{name}.{parameter}")
            for designation in definition["properties"].get("test_standard", {}).get("enum", []):
                status = catalogue[designation]["status"]
                self.assertIn(f"\\item {designation} (\\texttt{{{status}}})", section, f"{name}: {designation}")

    def test_committed_output_is_current(self):
        manifest = json.loads((DOCS / gen.MANIFEST_FILE).read_text())
        if manifest["source"]["commit"] != self.commit:
            self.skipTest("the checkout is not at the recorded source revision")
        for path, data in self.outputs.items():
            self.assertEqual((DOCS / path).read_bytes(), data, path)


if __name__ == "__main__":
    unittest.main()
