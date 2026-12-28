"""Regression tests of the Boundary Interface Types Catalog (BI-T06 infrastructure, BI-T07 activation;
CIVITA-ADR-EDB-0018).

The tests need a clean checkout of civita-network/civita-experimental-database-schema named by
CIVITA_EDB_SCHEMA_DIR; the vocabulary tests also need civita-network/civita-schema named by
CIVITA_SCHEMA_DIR. Without them the tests are skipped.

Every populated scenario is built in temporary copies of the documentation repository and of the
source repository. Its boundary interface types come from the synthetic fixture of the source
repository (tests/fixtures/synthetic_boundary_interfaces_resources.json) and from the synthetic
extension tests/fixtures/synthetic_boundary_interface_catalog.json of this repository. They are
clearly synthetic (terms starting with synthetic_), are admitted only with the test-only
allow_synthetic options, and are never written to an authoritative repository or to the manuscript.

Since BI-T07 the catalog is active (Appendix G) and the platen is adopted. The synthetic scenarios start
from a reconstructed pre-activation baseline of both copies (no approved type, no active catalog, the platen
illustration registered as candidate_pending_adoption), so that the generic infrastructure keeps being
exercised exactly as under BI-T06; the platen illustration then serves only to show that a candidate cannot
be published. ProductionCatalogTests verify the real, activated catalog. The verification identifiers BI-CV01
to BI-CV15 refer to the BI-T06 assignment; BI-F13 is the companion-reference convention of BI-T07.
"""

from __future__ import annotations

import copy
import hashlib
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


def load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, DOCS / "scripts" / file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


sr = load("generate_schema_reference", "generate_schema_reference.py")
vc = load("generate_vocabulary_catalog", "generate_vocabulary_catalog.py")
prov = load("documentation_provenance", "documentation_provenance.py")

EDB_DIR = os.environ.get("CIVITA_EDB_SCHEMA_DIR")
SCHEMA_DIR = os.environ.get("CIVITA_SCHEMA_DIR")
EDB_COMMIT = "0123456789abcdef0123456789abcdef01234567"
SCHEMA_COMMIT = "89abcdef0123456789abcdef0123456789abcdef"
REPOSITORY = sr.DEFAULT_REPOSITORY
EXTENSION = json.loads((DOCS / "tests" / "fixtures" / "synthetic_boundary_interface_catalog.json").read_text())
APPENDIX = "Appendix-SYNTHETIC-BI.tex"  # test-only name: the real catalog is Appendix-G.tex (BI-T07)
PRODUCTION_APPENDIX = "Appendix-G.tex"
PRODUCTION_TYPES = ("platen",)
ALL_TYPES = ("synthetic_alpha", "synthetic_beta", "synthetic_gamma", "synthetic_delta")
VOCAB_CONFIG = {**vc.DEFAULT_CONFIG, "allow_synthetic_boundary_interface_types": True}
IGNORE = shutil.ignore_patterns(".git", "node_modules", "*.aux", "*.log", "*.fls", "*.fdb_latexmk", "*.out",
                                "*.toc", "*.bbl", "*.blg", ".documentation_identity.json")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


@unittest.skipUnless(EDB_DIR, "CIVITA_EDB_SCHEMA_DIR is not set")
class Workspace(unittest.TestCase):
    """Temporary copies of the documentation and source repositories."""

    @classmethod
    def setUpClass(cls):
        cls.base = Path(tempfile.mkdtemp(prefix="civita-bi-base-"))
        shutil.copytree(DOCS, cls.base / "docs", ignore=IGNORE)
        shutil.copytree(Path(EDB_DIR), cls.base / "edb", ignore=IGNORE)
        cls.fixture = read_json(Path(EDB_DIR) / "tests" / "fixtures" / "synthetic_boundary_interfaces_resources.json")
        deactivate(cls.base / "docs", cls.base / "edb")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base, ignore_errors=True)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="civita-bi-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.docs = self.tmp / "docs"
        self.edb = self.tmp / "edb"
        shutil.copytree(self.base / "docs", self.docs)
        shutil.copytree(self.base / "edb", self.edb)
        for directory in sr.OUTPUT_DIRS:  # start from the committed generated state
            assert (self.docs / directory).is_dir() or directory == sr.BI_TYPE_DIR

    # -- source preparation ------------------------------------------------------------------------------------

    def inject(self, types=ALL_TYPES, illustrations=True, adopted=False):
        """Add synthetic types to the copied authoritative resources (never to the real repository)."""
        schema_path = self.edb / sr.BI_SCHEMA_FILE
        schema = read_json(schema_path)
        definitions = {**self.fixture["boundary_interface_type_definitions"], **EXTENSION["additional_definitions"]}
        schema["$defs"]["boundary_interface_types"]["$defs"] = {t: copy.deepcopy(definitions[t]) for t in types}
        if "synthetic_gamma" in types:
            schema["$defs"]["shared"] = {"$defs": copy.deepcopy(self.fixture["shared_definitions"])}
        write_json(schema_path, schema)
        vocab_path = self.edb / sr.BI_TYPES_VOCABULARY
        vocab = read_json(vocab_path)
        entries = {e["term"]: copy.deepcopy(e) for e in
                   self.fixture["boundary_interface_types"]["entries"] + EXTENSION["additional_entries"]}
        selected = [entries[t] for t in types]
        names = set(types)
        for entry in selected:  # aliases of absent types are dropped, keeping shared aliases ambiguous
            entry["aliases"] = [a for a in entry["aliases"]
                                if a["alias"] != "synthetic_shared_term" or {"synthetic_alpha", "synthetic_beta"} <= names]
            if not illustrations:
                entry.pop("illustrations", None)
        vocab["entries"] = selected
        write_json(vocab_path, vocab)
        referenced = {p for e in selected for p in e.get("documentation", []) + [i["file"] for i in e.get("illustrations", [])]}
        for path, text in self.fixture["companion_files"].items():  # BI-F13 repository-root-relative paths
            if path in referenced:
                self.write_source(path, text)
        if adopted:
            self.adopt("synthetic_alpha")

    def write_source(self, path, text):
        target = self.edb / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def adopt(self, term, status="adopted", copy_to_docs=True):
        """Register the synthetic illustration files and integrity record of the source fixture for term."""
        record = copy.deepcopy(self.fixture["figure_integrity"]["illustrations"]["synthetic_alpha"])
        for key in ("source", "pdf", "svg"):
            text = self.fixture["companion_files"][record[key]]
            record[key] = record[key].replace("synthetic_alpha", term)
            self.write_source(record[key], text)
        record["status"] = status
        pdf = self.edb / record["pdf"]
        integrity_path = self.edb / sr.BI_FIGURE_INTEGRITY
        integrity = read_json(integrity_path)
        integrity["illustrations"][term] = record
        write_json(integrity_path, integrity)
        if copy_to_docs:
            target = self.docs / sr.BI_FIGURE_DIR / f"{term}.pdf"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(pdf.read_bytes())

    def activate(self, types=ALL_TYPES, figures=(), entries=True, vocabulary_section=True):
        """Write a synthetic appendix that activates the catalog, and one entry per type."""
        lines = [r"\chapter{Boundary Interface Types Catalog}", r"\label{" + sr.BI_APPENDIX_LABEL + "}", "",
                 r"\section{Boundary Interface Types Vocabulary}", ""]
        if vocabulary_section:
            lines.append(r"\input{" + sr.BI_VOCABULARY_SECTION + "}")
        lines.append(r"\input{" + sr.BI_CATALOG_FILE[:-4] + "}")
        for term in sorted(types):
            lines.append(r"\input{" + f"{sr.BI_ENTRY_DIR}/{term}" + "}")
            if entries:
                self.write_entry(term, illustration=term in figures)
        (self.docs / APPENDIX).write_text("\n".join(lines) + "\n", encoding="utf-8")
        main = self.docs / "main.tex"
        text = main.read_text(encoding="utf-8")
        main.write_text(text.replace("\\input{Appendix-F}\n", "\\input{Appendix-F}\n\\input{" + APPENDIX[:-4] + "}\n"),
                        encoding="utf-8")

    def write_entry(self, term, illustration=False, extra=""):
        folder = self.docs / sr.BI_ENTRY_DIR
        folder.mkdir(exist_ok=True)
        body = [r"\section{" + term.replace("_", r"\_") + "}", r"\label{" + sr.BI_LABEL_PREFIX + term + "}",
                "Synthetic authored entry (test only).", r"\input{" + f"{sr.BI_TYPE_DIR}/{term}_parameters" + "}"]
        if illustration:
            body.append(r"\input{" + f"{sr.BI_TYPE_DIR}/{term}_illustration" + "}")
        (folder / f"{term}.tex").write_text("\n".join(body) + extra + "\n", encoding="utf-8")

    # -- generator runs ----------------------------------------------------------------------------------------

    def schema_build(self, allow_synthetic=True):
        return sr.build(self.edb, self.docs, EDB_COMMIT, REPOSITORY, allow_synthetic=allow_synthetic)

    def vocab_build(self, config=None):
        return vc.build(self.edb, Path(SCHEMA_DIR), self.docs, EDB_COMMIT, SCHEMA_COMMIT,
                        config=config or VOCAB_CONFIG)

    def write(self, outputs):
        for path, data in outputs.items():
            target = self.docs / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

    def assertFails(self, pattern, function, *args, **kwargs):
        with self.assertRaises((sr.GenerationError, vc.GenerationError)) as context:
            function(*args, **kwargs)
        self.assertRegex(str(context.exception), pattern)
        return str(context.exception)

    def bi_outputs(self, outputs):
        return {k: v for k, v in outputs.items() if k.startswith(sr.BI_TYPE_DIR + "/")}


class InactiveCatalogTests(Workspace):
    """BI-CV01, BI-CV02, BI-CV09 (inactive), BI-CV11, BI-CV15."""

    def test_empty_production_vocabulary_generates_nothing(self):
        # BI-CV01, BI-CV02: no catalog file, no manifest, no appendix reference.
        outputs, _ = self.schema_build(allow_synthetic=False)
        self.assertEqual(self.bi_outputs(outputs), {})
        entity = outputs["schemas/boundary_interfaces.tex"].decode()
        self.assertIn("It contains no definitions at this revision.", entity)
        self.assertNotIn(sr.BI_APPENDIX_LABEL, entity)

    @unittest.skipUnless(SCHEMA_DIR, "CIVITA_SCHEMA_DIR is not set")
    def test_empty_vocabulary_stays_in_appendix_c_unchanged(self):
        # BI-CV01, BI-CV14: an empty vocabulary stays documented, without terms, in Appendix C (the state
        # before BI-T07, reconstructed in the baseline copies).
        outputs, manifest = self.vocab_build(vc.DEFAULT_CONFIG)
        rendered = outputs["vocabularies/boundary_interface_types.tex"]
        self.assertIn(b"None at this revision", rendered)
        entry = next(v for v in manifest["vocabularies"] if v["key"] == "boundary_interface_types")
        self.assertEqual(entry["documented_in"], vc.APPENDIX_LABEL)
        self.assertEqual(entry["term_count"], 0)
        self.assertIn(rb"\input{vocabularies/boundary_interface_types}", outputs[vc.CATALOG_FILE])

    def test_empty_appendix_is_refused(self):
        # BI-CV02: an activated catalog without approved types is an error in both generators.
        self.activate(types=())
        self.assertFails("empty appendix is not published", self.schema_build)
        if SCHEMA_DIR:
            self.assertFails("empty dedicated appendix is not published", self.vocab_build)

    def test_inactive_catalog_references_are_refused(self):
        # BI-CV02: no unresolved reference, entry or input before activation.
        part = self.docs / "Part-III.tex"
        original = part.read_text(encoding="utf-8")
        part.write_text(original + "\n\\input{boundary-interface-types/synthetic_alpha}\n", encoding="utf-8")
        self.assertFails("refers to Boundary Interface Types Catalog resources", self.schema_build)
        part.write_text(original, encoding="utf-8")
        self.write_entry("synthetic_alpha")
        self.assertFails(r"boundary-interface-types/synthetic_alpha\.tex (exist|refers)", self.schema_build)
        (self.docs / sr.BI_ENTRY_DIR / "synthetic_alpha.tex").write_text("\\section{x}\n", encoding="utf-8")
        self.assertFails(r"boundary-interface-types/synthetic_alpha\.tex exist", self.schema_build)

    def test_candidate_figure_copy_is_refused_while_inactive(self):
        # BI-CV09: the authoritative platen candidate cannot be copied into the manual.
        record = read_json(self.edb / sr.BI_FIGURE_INTEGRITY)["illustrations"]["platen"]
        self.assertEqual(record["status"], sr.BI_CANDIDATE)
        target = self.docs / sr.BI_FIGURE_DIR / "platen.pdf"
        target.parent.mkdir(parents=True)
        shutil.copyfile(self.edb / record["pdf"], target)
        self.assertFails(r"figs/boundary_interface_types/platen\.pdf is the illustration platen "
                         r"\(candidate_pending_adoption\)", self.schema_build)
        target.write_bytes(b"%PDF-1.4 synthetic placeholder, not a candidate\n")  # path-based guard as well
        self.assertFails(r"figs/boundary_interface_types/platen\.pdf exist", self.schema_build)

    def test_populated_vocabulary_without_active_catalog_fails_closed(self):
        # BI-T06.1 routing: populated entries are neither omitted nor duplicated in Appendix C.
        self.inject(illustrations=False)
        self.assertFails(r"Catalog \(app:boundary-interface-types\) is not active", self.schema_build)
        if SCHEMA_DIR:
            message = self.assertFails("not active in the manuscript", self.vocab_build)
            self.assertIn("neither omitted nor duplicated", message)

    def test_production_sources_unchanged_and_fail_closed(self):
        # BI-CV15 after BI-T07: the authoritative schema admits exactly the approved platen through its
        # generated validation schema; the source property stays fail closed and no shared subschema exists.
        schema = read_json(Path(EDB_DIR) / sr.BI_SCHEMA_FILE)
        vocab = read_json(Path(EDB_DIR) / sr.BI_TYPES_VOCABULARY)
        self.assertEqual([e["term"] for e in vocab["entries"]], list(PRODUCTION_TYPES))
        self.assertEqual(list(schema["$defs"]["boundary_interface_types"]["$defs"]), list(PRODUCTION_TYPES))
        self.assertEqual(schema["properties"]["boundary_interface_type"]["not"], {})
        self.assertNotIn("shared", schema["$defs"])


class ActiveCatalogTests(Workspace):
    """BI-CV03 to BI-CV10 on synthetic, activated copies."""

    def generate(self, types=ALL_TYPES, figures=(), **inject):
        self.inject(types=types, **inject)
        self.activate(types=types, figures=figures)
        outputs, manifest = self.schema_build()
        return outputs, manifest

    def test_parameterized_definition(self):
        # BI-CV03: mandatory, optional and conditional parameters, units, ranges, enumerations, prohibitions.
        outputs, _ = self.generate(illustrations=False)
        tex = outputs[f"{sr.BI_TYPE_DIR}/synthetic_alpha_parameters.tex"].decode()
        self.assertIn("is required, because the definition has mandatory parameters", tex)
        self.assertIn("closed: no other parameter is admissible", tex)
        for name in ("width", "offset", "shape", "radius"):
            self.assertIn(f"\\texttt{{synthetic\\_\\allowbreak{{}}{name}", tex)
        self.assertRegex(tex, r"synthetic\\_\\allowbreak\{\}width\\_\\allowbreak\{\}mm\}.*Required")
        self.assertIn(r"$(0,\ 1000]$", tex)
        self.assertIn(r"\textit{Units:} \texttt{mm}", tex)
        self.assertIn("shape\\_\\allowbreak{}a", tex)
        radius = r"\texttt{synthetic\_\allowbreak{}radius\_\allowbreak{}mm}"
        shape = r"\texttt{synthetic\_\allowbreak{}shape} is \texttt{shape\_\allowbreak{}b}"
        self.assertIn(rf"\item[C1] When {shape}, {radius} is required.", tex)
        self.assertIn(rf"\item[C2] Unless {shape}, {radius} is prohibited.", tex)
        self.assertIn(radius + " & number & Conditional (C1, C2)", tex)
        self.assertNotIn("default", tex.lower().replace("\\textit{default:}", ""))  # no inferred defaults

    def test_zero_parameter_definition(self):
        # BI-CV04: no table and no empty parameters object.
        outputs, manifest = self.generate(illustrations=False)
        tex = outputs[f"{sr.BI_TYPE_DIR}/synthetic_beta_parameters.tex"].decode()
        self.assertIn("Zero-parameter definition", tex)
        self.assertIn("records of this type omit \\texttt{parameters}", tex)
        self.assertNotIn("longtable", tex)
        bi = read_json_bytes(outputs[sr.BI_MANIFEST_FILE])
        beta = next(t for t in bi["boundary_interface_types"] if t["term"] == "synthetic_beta")
        self.assertTrue(beta["zero_parameter"])
        self.assertEqual(beta["required_parameters"], [])
        catalog = outputs[sr.BI_CATALOG_FILE].decode()
        self.assertIn("none (zero-parameter definition)", catalog)

    def test_optional_nested_shared_and_conditional_definitions(self):
        # BI-CV05: optional-only, shared $ref, nested object, array of objects, dependentRequired, oneOf.
        outputs, _ = self.generate(illustrations=False)
        gamma = outputs[f"{sr.BI_TYPE_DIR}/synthetic_gamma_parameters.tex"].decode()
        self.assertIn("is optional, because the definition has no mandatory parameter", gamma)
        self.assertIn("Defined by \\texttt{\\char35{}/\\allowbreak{}\\char36{}defs/\\allowbreak{}shared", gamma)
        self.assertIn("Synthetic shared positive thickness.", gamma)
        self.assertNotIn("Required", gamma.split("\\endlastfoot", 1)[1])
        delta = outputs[f"{sr.BI_TYPE_DIR}/synthetic_delta_parameters.tex"].decode()
        self.assertIn(r"\textit{Nested structure} \texttt{parameters.\allowbreak{}synthetic\_\allowbreak{}center}", delta)
        self.assertIn(r"\textit{Nested structure} \texttt{parameters.\allowbreak{}synthetic\_\allowbreak{}layers[\allowbreak{}]}", delta)
        self.assertIn("Minimum number of items: 1.", delta)
        self.assertIn(r"\item[C2] If \texttt{synthetic\_\allowbreak{}gap\_\allowbreak{}mm} is present, "
                      r"\texttt{synthetic\_\allowbreak{}gap\_\allowbreak{}basis} is required.", delta)
        self.assertIn(r"\item[C1] Exactly one of the branches requiring \texttt{synthetic\_\allowbreak{}width\_\allowbreak{}mm} "
                      r"or \texttt{synthetic\_\allowbreak{}diameter\_\allowbreak{}mm} must be satisfied.", delta)
        self.assertIn(r"Admissible values: \texttt{+x}, \texttt{-{}\allowbreak{}x}", delta)
        self.assertIn(r"\texttt{synthetic\_\allowbreak{}count} & integer & Optional", delta)
        catalog = outputs[sr.BI_CATALOG_FILE].decode()
        self.assertIn("Shared technical subschemas", catalog)
        self.assertRegex(catalog, r"synthetic\\_\\allowbreak\{\}positive.*\(\\texttt\{synthetic\\_\\allowbreak\{\}gamma\}\)")
        entity = outputs["schemas/boundary_interfaces.tex"].decode()
        self.assertIn("Boundary Interface Types Catalog", entity)
        self.assertIn(r"\ref{sec:boundary-interface-type-synthetic_delta}", entity)

    def test_definitions_with_and_without_illustrations(self):
        # BI-CV06: an adopted illustration produces a figure fragment; other types have none.
        outputs, _ = self.generate(figures=("synthetic_alpha",), adopted=True)
        figure = outputs[f"{sr.BI_TYPE_DIR}/synthetic_alpha_illustration.tex"].decode()
        self.assertIn(r"\includegraphics[width=\linewidth,height=0.8\textheight,keepaspectratio]"
                      r"{figs/boundary_interface_types/synthetic_alpha.pdf}", figure)
        self.assertIn("Synthetic reference illustration.", figure)  # caption from the vocabulary entry
        self.assertIn(r"\label{fig:boundary-interface-type-synthetic_alpha}", figure)
        for term in ("synthetic_beta", "synthetic_gamma", "synthetic_delta"):
            self.assertNotIn(f"{sr.BI_TYPE_DIR}/{term}_illustration.tex", outputs)
        bi = read_json_bytes(outputs[sr.BI_MANIFEST_FILE])
        alpha = next(t for t in bi["boundary_interface_types"] if t["term"] == "synthetic_alpha")
        self.assertEqual(alpha["figure_status"], "adopted")
        self.assertEqual(alpha["figure_pdf_sha256"], sha((self.docs / alpha["figure_pdf"]).read_bytes()))
        self.assertEqual(bi["illustration_count"], 1)

    def test_identifiers_aliases_and_pointers_consistent(self):
        # BI-CV07
        outputs, _ = self.generate(illustrations=False)
        bi = read_json_bytes(outputs[sr.BI_MANIFEST_FILE])
        self.assertEqual([t["term"] for t in bi["boundary_interface_types"]], list(ALL_TYPES))
        for item in bi["boundary_interface_types"]:
            self.assertEqual(item["definition_pointer"],
                             f"boundary_interfaces.schema.json#/$defs/boundary_interface_types/$defs/{item['term']}")
            self.assertEqual(item["entry"], f"boundary-interface-types/{item['term']}.tex")
            self.assertEqual(item["label"], f"sec:boundary-interface-type-{item['term']}")
        vocab = read_json(self.edb / sr.BI_TYPES_VOCABULARY)
        vocab["entries"][0]["schema"] = vocab["entries"][0]["schema"].replace("synthetic_alpha", "synthetic_beta")
        write_json(self.edb / sr.BI_TYPES_VOCABULARY, vocab)
        self.assertFails("schema must be", self.schema_build)

    @unittest.skipUnless(SCHEMA_DIR, "CIVITA_SCHEMA_DIR is not set")
    def test_vocabulary_routed_to_dedicated_catalog_without_duplication(self):
        # BI-T06.1 and BI-CV07: every field documented once, in the dedicated catalog only.
        self.inject(adopted=True)
        self.activate(figures=("synthetic_alpha",))
        outputs, manifest = self.vocab_build()
        tex = outputs["vocabularies/boundary_interface_types.tex"].decode()
        for text in ("Synthetic scope statement.", "Synthetic limitations statement.",
                     "Synthetic reference illustration.", "boundary\\_\\allowbreak{}interface\\_\\allowbreak{}types/\\allowbreak{}synthetic\\_\\allowbreak{}alpha/", "(\\textit{ambiguous}: \\texttt{true})",
                     "(\\textit{ambiguous}: \\texttt{false})", r"\ref{sec:boundary-interface-type-synthetic_alpha}",
                     r"\textit{Definition in schema:} \texttt{boundary\_\allowbreak{}interfaces.\allowbreak{}schema.\allowbreak{}json\char35{}/"):
            self.assertIn(text, tex)
        catalog = outputs[vc.CATALOG_FILE].decode()
        self.assertNotIn(r"\input{vocabularies/boundary_interface_types}", catalog)
        self.assertIn(r"Appendix~\ref{app:boundary-interface-types}", catalog)
        entry = next(v for v in manifest["vocabularies"] if v["key"] == "boundary_interface_types")
        self.assertEqual(entry["documented_in"], sr.BI_APPENDIX_LABEL)
        self.assertEqual(entry["terms"], list(ALL_TYPES))
        self.assertEqual(entry["companion_files"], [
            "concrete-experimental-database-vocab/boundary_interface_types/synthetic_alpha/synthetic_alpha.md",
            "boundary-interface-figures/generated/synthetic_alpha.svg"])
        for path in entry["companion_files"]:
            self.assertEqual(manifest["sources"]["experimental_database"]["inputs"][path],
                             sha((self.edb / path).read_bytes()))

    @unittest.skipUnless(SCHEMA_DIR, "CIVITA_SCHEMA_DIR is not set")
    def test_vocabulary_inconsistencies_detected(self):
        # BI-CV08 (vocabulary): unknown field, missing field, unshared ambiguity, missing companion file.
        self.inject(illustrations=False)
        self.activate()
        path = self.edb / sr.BI_TYPES_VOCABULARY
        good = read_json(path)
        cases = [
            (lambda v: v["entries"][0].__setitem__("status", "approved"), "unsupported entry fields"),
            (lambda v: v["entries"][0].pop("scope"), "missing required fields"),
            (lambda v: v["entries"][2]["aliases"].append({"alias": "synthetic_shared_term", "ambiguous": False}),
             "must be ambiguous in every occurrence"),
            (lambda v: v["entries"][0]["aliases"].append({"alias": "Synthetic Term", "ambiguous": False}),
             "not a canonical identifier"),
            (lambda v: v["entries"][0]["documentation"].append(DOC_DIR + "/synthetic_alpha/absent.md"),
             "companion file .*absent.md does not exist"),
            (lambda v: v["entries"][0].__setitem__("documentation", ["../escape.md"]),
             "must not traverse to a parent directory"),
            (lambda v: v["entries"][0].__setitem__("definition", ""), "nonempty string"),
        ]
        for mutate, pattern in cases:
            value = copy.deepcopy(good)
            mutate(value)
            write_json(path, value)
            self.assertFails(pattern, self.vocab_build)
        write_json(path, good)
        self.vocab_build()

    def test_catalog_inconsistencies_detected(self):
        # BI-CV08 (catalog): missing or orphan entries, inputs, labels, definitions and fragments.
        self.inject(illustrations=False)
        self.activate()
        self.schema_build()
        entry = self.docs / sr.BI_ENTRY_DIR / "synthetic_beta.tex"
        good = entry.read_text(encoding="utf-8")
        entry.unlink()
        self.assertFails("(has no catalog entry|catalog entry sec:boundary-interface-type-synthetic_beta .*does not exist)",
                         self.schema_build)
        entry.write_text(good.replace(r"\label{sec:boundary-interface-type-synthetic_beta}", ""), encoding="utf-8")
        self.assertFails("(must define the label|does not exist in the manuscript)", self.schema_build)
        entry.write_text(good.replace(r"\input{boundary-interface-specifications/synthetic_beta_parameters}", ""),
                         encoding="utf-8")
        self.assertFails("must input boundary-interface-specifications/synthetic_beta_parameters.tex exactly once",
                         self.schema_build)
        entry.write_text(good, encoding="utf-8")
        (self.docs / sr.BI_ENTRY_DIR / "synthetic_omega.tex").write_text("orphan\n", encoding="utf-8")
        self.assertFails("have no approved boundary interface type definition", self.schema_build)
        (self.docs / sr.BI_ENTRY_DIR / "synthetic_omega.tex").unlink()
        appendix = self.docs / APPENDIX
        text = appendix.read_text(encoding="utf-8")
        appendix.write_text(text.replace(r"\input{boundary-interface-types/synthetic_gamma}", ""), encoding="utf-8")
        self.assertFails("must input the catalog entry", self.schema_build)
        appendix.write_text(text.replace(r"\input{vocabularies/boundary_interface_types}", ""), encoding="utf-8")
        self.assertFails("generated vocabulary section", self.schema_build)
        appendix.write_text(text, encoding="utf-8")
        schema = read_json(self.edb / sr.BI_SCHEMA_FILE)
        extra = copy.deepcopy(schema)
        extra["$defs"]["boundary_interface_types"]["$defs"]["synthetic_epsilon"] = {"type": "object", "properties": {"parameters": False}}
        write_json(self.edb / sr.BI_SCHEMA_FILE, extra)
        self.assertFails("(differ from the approved boundary interface type definitions|synthetic_epsilon.*does not exist)",
                         self.schema_build)
        unsupported = copy.deepcopy(schema)
        unsupported["$defs"]["boundary_interface_types"]["$defs"]["synthetic_alpha"]["properties"]["parameters"]["not"] = {"required": ["synthetic_offset_mm"]}
        write_json(self.edb / sr.BI_SCHEMA_FILE, unsupported)
        self.assertFails(r"unsupported keywords \['not'\] on the parameters object", self.schema_build)
        incomplete = copy.deepcopy(schema)
        del incomplete["$defs"]["boundary_interface_types"]["$defs"]["synthetic_beta"]["properties"]
        write_json(self.edb / sr.BI_SCHEMA_FILE, incomplete)
        self.assertFails("must define exactly parameters", self.schema_build)
        inconsistent = copy.deepcopy(schema)
        inconsistent["$defs"]["boundary_interface_types"]["$defs"]["synthetic_gamma"]["required"] = ["parameters"]
        write_json(self.edb / sr.BI_SCHEMA_FILE, inconsistent)
        self.assertFails("inconsistent with the mandatory parameters", self.schema_build)

    def test_illustration_inconsistencies_detected(self):
        # BI-CV08 (figures): missing copy, altered copy, unregistered declared illustration.
        self.inject(adopted=True)
        self.activate(figures=("synthetic_alpha",))
        self.schema_build()
        copy_path = self.docs / sr.BI_FIGURE_DIR / "synthetic_alpha.pdf"
        good = copy_path.read_bytes()
        copy_path.write_bytes(good + b"\n")
        self.assertFails("differs from the authoritative", self.schema_build)
        copy_path.unlink()
        self.assertFails("is not synchronized", self.schema_build)
        copy_path.write_bytes(good)
        entry = self.docs / sr.BI_ENTRY_DIR / "synthetic_alpha.tex"
        entry.write_text(entry.read_text().replace(r"\input{boundary-interface-specifications/synthetic_alpha_illustration}", ""))
        self.assertFails("synthetic_alpha_illustration.tex exactly once", self.schema_build)
        integrity = read_json(self.edb / sr.BI_FIGURE_INTEGRITY)
        del integrity["illustrations"]["synthetic_alpha"]
        write_json(self.edb / sr.BI_FIGURE_INTEGRITY, integrity)
        self.assertFails("not registered as adopted", self.schema_build)

    def test_candidate_illustrations_cannot_be_published(self):
        # BI-CV09: a candidate is never published, whether declared, copied or included.
        self.inject()
        self.adopt("synthetic_alpha", status=sr.BI_CANDIDATE)
        self.activate(figures=("synthetic_alpha",))
        self.assertFails(r"synthetic_alpha\.pdf is the illustration synthetic_alpha \(candidate_pending_adoption\)",
                         self.schema_build)
        (self.docs / sr.BI_FIGURE_DIR / "synthetic_alpha.pdf").unlink()
        self.assertFails("candidate pending adoption", self.schema_build)  # declared in the vocabulary
        self.inject(illustrations=False)
        self.activate()
        self.schema_build()
        platen = read_json(self.edb / sr.BI_FIGURE_INTEGRITY)["illustrations"]["platen"]
        shutil.copyfile(self.edb / platen["pdf"], self.docs / sr.BI_FIGURE_DIR / "platen.pdf")
        self.assertFails(r"platen\.pdf is the illustration platen \(candidate_pending_adoption\)", self.schema_build)

    def test_synthetic_resources_never_reach_the_manual(self):
        # BI-T06.4 negative test: without the test-only option, synthetic content is refused.
        self.inject(illustrations=False)
        self.activate()
        self.assertFails("synthetic term", self.schema_build, allow_synthetic=False)
        if SCHEMA_DIR:
            self.assertFails("synthetic term", self.vocab_build, vc.DEFAULT_CONFIG)
        vocab = read_json(self.edb / sr.BI_TYPES_VOCABULARY)
        vocab["metadata"]["synthetic"] = True
        write_json(self.edb / sr.BI_TYPES_VOCABULARY, vocab)
        self.assertFails("regression fixture", self.schema_build, allow_synthetic=False)
        if SCHEMA_DIR:
            self.assertFails("metadata has unsupported fields", self.vocab_build)

    def test_deterministic_and_traceable(self):
        # BI-CV10: identical inputs give identical bytes; revisions and checksums are recorded.
        first, _ = self.generate(figures=("synthetic_alpha",), adopted=True)
        second, _ = self.schema_build()
        self.assertEqual(first, second)
        bi = read_json_bytes(first[sr.BI_MANIFEST_FILE])
        self.assertEqual(bi["source"]["commit"], EDB_COMMIT)
        self.assertEqual(bi["source"]["schema_sha256"], sha((self.edb / sr.BI_SCHEMA_FILE).read_bytes()))
        self.assertEqual(bi["source"]["vocabulary_sha256"], sha((self.edb / sr.BI_TYPES_VOCABULARY).read_bytes()))
        self.assertEqual(bi["source"]["figure_integrity_sha256"], sha((self.edb / sr.BI_FIGURE_INTEGRITY).read_bytes()))
        self.assertEqual(bi["appendix"], APPENDIX)
        self.assertEqual(bi["catalog_sha256"], sha(first[sr.BI_CATALOG_FILE]))
        for item in bi["boundary_interface_types"]:
            self.assertEqual(item["parameters_latex_sha256"], sha(first[item["parameters_latex"]]))
        for path, data in first.items():
            if path.endswith(".tex"):
                self.assertTrue(data.startswith(sr.GENERATED_MARKER.encode()), path)

    @unittest.skipUnless(SCHEMA_DIR, "CIVITA_SCHEMA_DIR is not set")
    def test_consolidated_provenance_of_an_activated_catalog(self):
        # BI-CV12 on an activated synthetic catalog: the manifest is registered and the figure is governed.
        self.inject(adopted=True)
        self.activate(figures=("synthetic_alpha",))
        self.write(self.vocab_build()[0])
        self.write(self.schema_build()[0])
        declarations = read_json(self.docs / prov.DECLARATIONS_FILE)
        declarations["components"].append({
            "id": "appendix-synthetic-bi", "title": "Synthetic Boundary Interface Types Catalog (test)",
            "short_title": "Synthetic boundary interface types", "appendix_source": APPENDIX,
            "label": sr.BI_APPENDIX_LABEL, "manifest": sr.BI_MANIFEST_FILE,
            "workflow": ".github/workflows/schema-reference.yml",
            "check_command": "python3 scripts/generate_schema_reference.py --schema-dir "
                             "{dir:civita-experimental-database-schema} --source-commit "
                             "{commit:civita-experimental-database-schema} --check"})
        write_json(self.docs / prov.DECLARATIONS_FILE, declarations)
        manifest = prov.build_manifest(self.docs)
        component = next(c for c in manifest["components"] if c["id"] == "appendix-synthetic-bi")
        self.assertIn(f"{sr.BI_TYPE_DIR}/synthetic_alpha_parameters.tex", component["outputs"])
        figure = next(f for f in manifest["figures"] if f["path"] == "figs/boundary_interface_types/synthetic_alpha.pdf")
        self.assertEqual(figure["component"], "appendix-synthetic-bi")
        self.assertEqual(figure["category"], "synchronized")
        # A manual declaration of the same illustration is refused (BI-CV09).
        declarations["figures"].append({"id": "x", "title": "x", "category": "synchronized",
                                        "path": "figs/boundary_interface_types/synthetic_alpha.pdf",
                                        "label": "fig:boundary-interface-type-synthetic_alpha", "basis": "x",
                                        "source": {}})
        write_json(self.docs / prov.DECLARATIONS_FILE, declarations)
        with self.assertRaises(prov.ProvenanceError):
            prov.build_manifest(self.docs)


@unittest.skipUnless(EDB_DIR, "CIVITA_EDB_SCHEMA_DIR is not set")
class IndependentReviewFindingTests(Workspace):
    """Regression tests for the findings of the independent BI-T06 verification (fail closed, no silent omission)."""

    def definition(self, schema, term):
        return schema["$defs"]["boundary_interface_types"]["$defs"][term]

    def test_unrenderable_keywords_on_the_parameters_object_are_refused(self):
        self.inject(illustrations=False)
        self.activate()
        schema = read_json(self.edb / sr.BI_SCHEMA_FILE)
        for keyword, value in (("minProperties", 2), ("maxProperties", 3), ("title", "x"),
                               ("$comment", "x"), ("examples", [{}]), ("default", {})):
            changed = copy.deepcopy(schema)
            self.definition(changed, "synthetic_alpha")["properties"]["parameters"][keyword] = value
            write_json(self.edb / sr.BI_SCHEMA_FILE, changed)
            self.assertFails(rf"unsupported keywords \['{re.escape(keyword)}'\] on the parameters object",
                             self.schema_build)
        changed = copy.deepcopy(schema)
        del self.definition(changed, "synthetic_alpha")["properties"]["parameters"]["properties"]
        self.definition(changed, "synthetic_alpha")["properties"]["parameters"].pop("required", None)
        self.definition(changed, "synthetic_alpha").pop("required", None)
        self.definition(changed, "synthetic_alpha")["properties"]["parameters"].pop("if", None)
        self.definition(changed, "synthetic_alpha")["properties"]["parameters"].pop("then", None)
        self.definition(changed, "synthetic_alpha")["properties"]["parameters"].pop("else", None)
        write_json(self.edb / sr.BI_SCHEMA_FILE, changed)
        self.assertFails("must define its parameters", self.schema_build)
        # BI-T07: a description of the parameters object is rendered with the parameters statement.
        changed = copy.deepcopy(schema)
        self.definition(changed, "synthetic_alpha")["properties"]["parameters"]["description"] = "Synthetic note."
        write_json(self.edb / sr.BI_SCHEMA_FILE, changed)
        outputs, _ = self.schema_build()
        self.assertIn("no other parameter is admissible. Synthetic note.",
                      outputs[f"{sr.BI_TYPE_DIR}/synthetic_alpha_parameters.tex"].decode())

    @unittest.skipUnless(SCHEMA_DIR, "CIVITA_SCHEMA_DIR is not set")
    def test_vocabulary_generator_requires_a_real_activation(self):
        self.inject(illustrations=False)
        self.activate()
        self.write(self.vocab_build()[0])
        main = self.docs / "main.tex"
        activated = main.read_text(encoding="utf-8")
        main.write_text(activated.replace("\\input{" + APPENDIX[:-4] + "}\n", ""), encoding="utf-8")
        self.assertFails("is not input by main.tex", self.vocab_build)
        self.assertFails("is not input by main.tex", self.schema_build)
        main.write_text(activated, encoding="utf-8")
        appendix = self.docs / APPENDIX
        text = appendix.read_text(encoding="utf-8")
        appendix.write_text(text.replace("\\input{" + sr.BI_VOCABULARY_SECTION + "}", ""), encoding="utf-8")
        self.assertFails("does not input vocabularies/boundary_interface_types.tex exactly once", self.vocab_build)
        appendix.unlink()
        main.write_text(activated.replace("\\input{" + APPENDIX[:-4] + "}\n", ""), encoding="utf-8")
        part = self.docs / "Part-III.tex"
        part.write_text(part.read_text(encoding="utf-8") + "\n\\iffalse\n\\label{" + sr.BI_APPENDIX_LABEL
                        + "}\n\\fi\n", encoding="utf-8")
        self.assertFails("not active in the manuscript", self.vocab_build)
        self.assertFails("(not active|defined outside)", self.schema_build)
        for name in (sr.BI_TYPES_VOCABULARY, sr.BI_SCHEMA_FILE):  # the same with the empty production sources
            shutil.copyfile(self.base / "edb" / name, self.edb / name)
        shutil.rmtree(self.edb / DOC_DIR, ignore_errors=True)
        self.assertFails("not by a top-level appendix", self.vocab_build)
        self.assertFails("defined outside a LaTeX source", self.schema_build)

    def test_candidate_bytes_are_refused_anywhere_in_the_documentation(self):
        platen = read_json(self.edb / sr.BI_FIGURE_INTEGRITY)["illustrations"]["platen"]
        for target in ("figs/platen_plate.pdf", "figs/boundary_interface_types/sub/platen.pdf", "archive/plate.pdf",
                       "node_modules/plate.pdf"):
            path = self.docs / target
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.edb / platen["pdf"], path)
            self.assertFails(re.escape(target) + r" is the illustration platen", self.schema_build)
            path.unlink()
        svg = self.docs / "figs" / "copy.svg"
        shutil.copyfile(self.edb / platen["svg"], svg)
        self.assertFails(r"figs/copy\.svg is the illustration platen", self.schema_build)
        svg.unlink()
        nested = self.docs / sr.BI_FIGURE_DIR / "sub" / "other.pdf"
        nested.parent.mkdir(parents=True, exist_ok=True)
        nested.write_bytes(b"%PDF-1.4 placeholder\n")
        self.assertFails(r"figs/boundary_interface_types/sub/other\.pdf exist", self.schema_build)
        shutil.rmtree(self.docs / sr.BI_FIGURE_DIR)
        variant = self.docs / "figs" / "Boundary_Interface_Types" / "x.pdf"
        variant.parent.mkdir(parents=True)
        variant.write_bytes(b"%PDF-1.4 placeholder\n")
        self.assertFails("only by letter case", self.schema_build)

    def test_reference_spellings_and_encodings_are_checked(self):
        part = self.docs / "Part-III.tex"
        original = part.read_text(encoding="utf-8")
        for spelling in ("figs/./boundary_interface_types/platen.pdf", "figs//boundary_interface_types/x",
                         "Boundary-Interface-Types/platen"):
            part.write_text(original + "\n\\input{" + spelling + "}\n", encoding="utf-8")
            self.assertFails("refers to Boundary Interface Types Catalog resources", self.schema_build)
        part.write_text(original, encoding="utf-8")
        (self.docs / "latin.tex").write_bytes("% caf\u00e9\n".encode("latin-1"))
        self.assertFails(r"latin\.tex is not UTF-8", self.schema_build)

    def test_schema_generator_checks_the_closed_vocabulary_format_itself(self):
        self.inject(illustrations=False)
        self.activate()
        vocab = read_json(self.edb / sr.BI_TYPES_VOCABULARY)
        changed = copy.deepcopy(vocab)
        changed["entries"][0]["note"] = "x"
        write_json(self.edb / sr.BI_TYPES_VOCABULARY, changed)
        self.assertFails("unsupported entry fields", self.schema_build)
        changed = copy.deepcopy(vocab)
        changed["entries"][0]["aliases"].append({"alias": "synthetic_beta", "ambiguous": False})
        write_json(self.edb / sr.BI_TYPES_VOCABULARY, changed)
        self.assertFails("synthetic_beta", self.schema_build)

    def test_integrity_records_are_always_checked(self):
        integrity_path = self.edb / sr.BI_FIGURE_INTEGRITY
        original = read_json(integrity_path)
        for status, pattern in (("bogus", "unsupported status 'bogus'"),
                                (sr.BI_ADOPTED, "platen is adopted, but platen is not an approved")):
            changed = copy.deepcopy(original)
            changed["illustrations"]["platen"]["status"] = status
            write_json(integrity_path, changed)
            self.assertFails(pattern, self.schema_build)  # while inactive, with an empty vocabulary


class ProvenanceGuardTests(unittest.TestCase):
    """BI-CV09 at the level of the consolidated provenance."""

    def test_uncatalogued_boundary_interface_figure_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp) / "docs"
            shutil.copytree(DOCS, docs, ignore=IGNORE)
            declarations = read_json(docs / prov.DECLARATIONS_FILE)
            original = copy.deepcopy(declarations)
            declarations["figures"].append({"id": "roller", "title": "Roller", "category": "synchronized",
                                            "path": "figs/boundary_interface_types/synthetic_roller.pdf",
                                            "label": "fig:roller", "basis": "candidate", "source": {}})
            write_json(docs / prov.DECLARATIONS_FILE, declarations)
            with self.assertRaisesRegex(prov.ProvenanceError, "governed only by the Boundary Interface Types"):
                prov.build_manifest(docs)
            # The adopted platen (BI-T07) is governed by the catalog manifest and cannot be declared again.
            original["figures"].append({"id": "platen", "title": "Platen", "category": "synchronized",
                                        "path": "figs/boundary_interface_types/platen.pdf",
                                        "label": "fig:platen", "basis": "x", "source": {}})
            write_json(docs / prov.DECLARATIONS_FILE, original)
            with self.assertRaisesRegex(prov.ProvenanceError, "already governed by boundary-interface-specifications"):
                prov.build_manifest(docs)

    def test_integrity_status_must_be_adopted(self):
        # The source verification refuses a synchronized copy whose integrity record is not adopted.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "source"
            repo.mkdir()
            pdf = b"%PDF-1.4 synthetic\n"
            (repo / "figure.pdf").write_bytes(pdf)
            for status, expected in (("candidate_pending_adoption", True), ("adopted", False)):
                write_json(repo / "integrity.json", {"illustrations": {"synthetic_alpha": {
                    "status": status, "pdf": "figure.pdf", "pdf_sha256": sha(pdf)}}})
                env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
                for command in (["init", "-q", "-b", "main"], ["add", "."], ["commit", "-q", "-m", status]):
                    if command[0] == "init" and (repo / ".git").exists():
                        continue
                    subprocess.run(["git", "-C", str(repo), *command], check=True, env=env)
                commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                                        capture_output=True, text=True).stdout.strip()
                manifest = {"source_repositories": [], "figures": [{
                    "id": "synthetic", "category": "synchronized", "sha256": sha(pdf),
                    "source": {"repository": "https://example.invalid/source", "commit": commit,
                               "path": "figure.pdf", "declared_by": "integrity.json",
                               "integrity_record": "integrity.json",
                               "integrity_key": "illustrations/synthetic_alpha"}}]}
                report = prov.Report()
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    prov.verify_sources(DOCS, manifest, {"https://example.invalid/source": repo}, report, False)
                messages = " ".join(report.errors)
                self.assertEqual("only adopted illustrations may be synchronized" in messages, expected, messages)


@unittest.skipUnless(EDB_DIR and shutil.which("node"), "the source checkout or Node.js is not available")
class SourceAdmissibilityTests(Workspace):
    """The synthetic extension is admissible to the source repository's own resource checks, so the
    generator is exercised on content the authoritative infrastructure would accept (BI-CV05)."""

    def test_extension_passes_the_source_resource_check(self):
        if not (Path(EDB_DIR) / "node_modules" / "ajv").is_dir():
            self.skipTest("ajv is not installed in the source checkout")
        shutil.copytree(Path(EDB_DIR) / "node_modules", self.edb / "node_modules")
        self.inject(adopted=True)
        script = (
            "import { readFileSync } from 'node:fs';"
            "import { checkBoundaryInterfacesResources } from './tools/validation/boundary_interfaces.mjs';"
            "const schema = JSON.parse(readFileSync('boundary_interfaces.schema.json', 'utf8'));"
            "const vocabulary = JSON.parse(readFileSync('concrete-experimental-database-vocab/boundary_interface_types.json', 'utf8'));"
            "vocabulary.metadata.synthetic = true;"
            "const issues = checkBoundaryInterfacesResources({ schema, boundaryInterfaceTypes: vocabulary },"
            " { syntheticTestFixture: true });"
            "console.log(JSON.stringify(issues)); process.exit(issues.length ? 1 : 0);")
        result = subprocess.run(["node", "--input-type=module", "-e", script], cwd=self.edb,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


DOC_DIR = "concrete-experimental-database-vocab/boundary_interface_types"


def deactivate(docs: Path, edb: Path):
    """Reconstruct the pre-activation state of BI-T06 in temporary copies: no approved type, no active
    catalog, the platen illustration a candidate pending adoption. Generic infrastructure tests start
    here; the real repositories are never modified."""
    schema = read_json(edb / sr.BI_SCHEMA_FILE)
    schema["$defs"]["boundary_interface_types"]["$defs"] = {}
    write_json(edb / sr.BI_SCHEMA_FILE, schema)
    vocab = read_json(edb / sr.BI_TYPES_VOCABULARY)
    vocab["entries"] = []
    write_json(edb / sr.BI_TYPES_VOCABULARY, vocab)
    integrity = read_json(edb / sr.BI_FIGURE_INTEGRITY)
    integrity["illustrations"]["platen"]["status"] = sr.BI_CANDIDATE
    write_json(edb / sr.BI_FIGURE_INTEGRITY, integrity)
    shutil.rmtree(edb / DOC_DIR, ignore_errors=True)
    main = docs / "main.tex"
    main.write_text(main.read_text(encoding="utf-8").replace("\\input{Appendix-G}\n", ""), encoding="utf-8")
    (docs / PRODUCTION_APPENDIX).unlink()
    for term in PRODUCTION_TYPES:
        (docs / sr.BI_ENTRY_DIR / f"{term}.tex").unlink()
    for folder in (sr.BI_FIGURE_DIR, sr.BI_TYPE_DIR):
        shutil.rmtree(docs / folder, ignore_errors=True)
    declarations = read_json(docs / prov.DECLARATIONS_FILE)
    declarations["components"] = [c for c in declarations["components"] if c["id"] != "appendix-g"]
    write_json(docs / prov.DECLARATIONS_FILE, declarations)


@unittest.skipUnless(EDB_DIR, "CIVITA_EDB_SCHEMA_DIR is not set")
class ProductionCatalogTests(unittest.TestCase):
    """BI-T07: the real Boundary Interface Types Catalog, Appendix G, with the adopted platen."""

    def test_committed_catalog_matches_the_pinned_sources(self):
        manifest = read_json(DOCS / sr.BI_MANIFEST_FILE)
        self.assertEqual(manifest["appendix"], PRODUCTION_APPENDIX)
        self.assertEqual([t["term"] for t in manifest["boundary_interface_types"]], list(PRODUCTION_TYPES))
        platen = manifest["boundary_interface_types"][0]
        self.assertEqual(platen["figure_status"], sr.BI_ADOPTED)
        self.assertEqual(platen["figure_pdf"], "figs/boundary_interface_types/platen.pdf")
        self.assertEqual(platen["required_parameters"], ["normal_direction"])
        self.assertEqual(manifest["illustration_count"], 1)

    def test_published_pdf_is_the_accepted_illustration(self):
        # The accepted platen PDF (BI-T02 closure; BI-T07 instructions), copied byte for byte.
        accepted = "0af202d20e2226543385958d63249b6e3e65dd927059632c208f12be26e0f136"
        self.assertEqual(sha((DOCS / sr.BI_FIGURE_DIR / "platen.pdf").read_bytes()), accepted)
        record = read_json(Path(EDB_DIR) / sr.BI_FIGURE_INTEGRITY)["illustrations"]["platen"]
        self.assertEqual(record["status"], sr.BI_ADOPTED)
        self.assertEqual(record["pdf_sha256"], accepted)
        self.assertEqual(sorted(p.name for p in (DOCS / sr.BI_FIGURE_DIR).iterdir()), ["platen.pdf"])

    def test_appendix_g_structure(self):
        appendix = (DOCS / PRODUCTION_APPENDIX).read_text(encoding="utf-8")
        general = (DOCS / "Appendix-C.tex").read_text(encoding="utf-8")
        # Appendix C refers to Appendix G and carries no stale empty-vocabulary statement (BI-T07.5 NB1).
        self.assertIn(r"Boundary Interface Types Catalog, Appendix~\ref{" + sr.BI_APPENDIX_LABEL + "}", general)
        self.assertNotIn("contains no approved term", general)
        self.assertIn(r"\label{" + sr.BI_APPENDIX_LABEL + "}", appendix)
        for target in (sr.BI_CATALOG_FILE[:-4], sr.BI_VOCABULARY_SECTION, f"{sr.BI_ENTRY_DIR}/platen"):
            self.assertEqual(appendix.count(r"\input{" + target + "}"), 1, target)
        main = (DOCS / "main.tex").read_text(encoding="utf-8")
        self.assertIn("\\input{Appendix-F}\n\\input{Appendix-G}\n", main)  # no appendix is relettered
        entry = (DOCS / sr.BI_ENTRY_DIR / "platen.tex").read_text(encoding="utf-8")
        for target in ("platen_parameters", "platen_illustration"):
            self.assertEqual(entry.count(r"\input{" + f"{sr.BI_TYPE_DIR}/{target}" + "}"), 1)

    def test_caption_is_the_accepted_caption_with_rendered_markup(self):
        vocab = read_json(Path(EDB_DIR) / sr.BI_TYPES_VOCABULARY)
        caption = vocab["entries"][0]["illustrations"][0]["caption"]
        self.assertEqual(sha(caption.encode()), "d60eb419e7d4749b1d4295751d61bdbf99b030260de6bcca0807000ad1c489a8")
        figure = (DOCS / sr.BI_TYPE_DIR / "platen_illustration.tex").read_text(encoding="utf-8")
        self.assertIn(r"\textbf{c} = (c\textsubscript{x}, c\textsubscript{y}, c\textsubscript{z})", figure)
        self.assertIn(r"Boundary Interface Type \texttt{platen}.", figure)
        for raw in ("`", "**", "<sub>"):
            self.assertNotIn(raw, figure.split(r"\caption{", 1)[1])

    def test_appendix_c_points_to_the_catalog_without_duplication(self):
        catalog = (DOCS / vc.CATALOG_FILE).read_text(encoding="utf-8")
        self.assertNotIn(r"\input{vocabularies/boundary_interface_types}", catalog)
        self.assertIn(r"Appendix~\ref{app:boundary-interface-types}", catalog)

    def test_caption_markup_is_restricted(self):
        self.assertEqual(sr.bi_caption("A `x_y` **c** c<sub>z</sub>.", "t"),
                         r"A \texttt{x\_\allowbreak{}y} \textbf{c} c\textsubscript{z}.")
        self.assertEqual(vc.caption_text("A `x` **c** c<sub>z</sub>.", "t"),
                         r"A \texttt{x} \textbf{c} c\textsubscript{z}.")
        for bad in ("a <b>x</b>", "a *x*", "a `x", "a > b"):
            with self.assertRaises(sr.GenerationError):
                sr.bi_caption(bad, "t")
            with self.assertRaises(vc.GenerationError):
                vc.caption_text(bad, "t")


class CompanionReferenceTests(unittest.TestCase):
    """BI-F13 in the documentation generators: the syntactic rule mirrors the source validator."""

    def test_reference_rule(self):
        doc = DOC_DIR + "/platen/platen.md"
        svg = "boundary-interface-figures/generated/platen.svg"
        self.assertIsNone(vc.companion_reference_issue("documentation", "platen", doc))
        self.assertIsNone(vc.companion_reference_issue("illustrations", "platen", svg))
        cases = [
            ("documentation", "/" + doc, "absolute"), ("documentation", "https://example.org/x.md", "URL"),
            ("documentation", "file:" + doc, "URL"), ("documentation", "//host/x.md", "URL"),
            ("documentation", DOC_DIR + "\\platen\\platen.md", "separator"),
            ("documentation", DOC_DIR + "/platen/../platen/platen.md", "parent"),
            ("documentation", DOC_DIR + "/platen//platen.md", "empty"), ("documentation", DOC_DIR + "/./platen/platen.md", "empty"),
            ("documentation", DOC_DIR + "/platen/plat en.md", "ASCII"), ("documentation", DOC_DIR + "/platen/plat\u00e9n.md", "ASCII"),
            ("documentation", "concrete-experimental-database-vocab/platen.md", "authorized directory"),
            ("documentation", DOC_DIR + "/roller/platen.md", "companion directory"),
            ("documentation", DOC_DIR + "/platen/platen.txt", "Markdown"),
            ("documentation", DOC_DIR + "/platen/sub/platen.md", "Markdown"),
            ("illustrations", "boundary-interface-figures/generated/platen.pdf", "SVG"),
            ("illustrations", "boundary-interface-figures/generated/roller.svg", "canonical identifier"),
            ("illustrations", "boundary-interface-figures/tikz/platen.svg", "authorized directory"),
            ("illustrations", "", "nonempty"), ("illustrations", None, "nonempty"),
        ]
        for kind, path, reason in cases:
            issue = vc.companion_reference_issue(kind, "platen", path)
            self.assertIsNotNone(issue, path)
            self.assertIn(reason.lower(), issue.lower(), (path, issue))

    def test_contained_reading_refuses_symlinks_and_escapes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            folder = root / DOC_DIR / "platen"
            folder.mkdir(parents=True)
            (folder / "platen.md").write_text("ok\n")
            (Path(tmp) / "outside.md").write_text("outside\n")
            self.assertEqual(vc.read_contained(root, DOC_DIR + "/platen/platen.md", DOC_DIR), b"ok\n")
            (folder / "link.md").symlink_to(Path(tmp) / "outside.md")
            for reader, error in ((vc.read_contained, vc.GenerationError), (sr.bi_read_contained, sr.GenerationError)):
                with self.assertRaisesRegex(error, "symbolic link"):
                    reader(root, DOC_DIR + "/platen/link.md", DOC_DIR)
                with self.assertRaisesRegex(error, "(does not exist|not a regular file)"):
                    reader(root, DOC_DIR + "/platen/absent.md", DOC_DIR)
                with self.assertRaises(error):
                    reader(root, "outside.md", DOC_DIR)
            (folder / "dir.md").mkdir()
            with self.assertRaisesRegex(vc.GenerationError, "not a regular file"):
                vc.read_contained(root, DOC_DIR + "/platen/dir.md", DOC_DIR)
            linked = root / "boundary-interface-figures"
            linked.symlink_to(Path(tmp))
            with self.assertRaisesRegex(sr.GenerationError, "symbolic link"):
                sr.bi_read_contained(root, "boundary-interface-figures/generated/x.svg",
                                     "boundary-interface-figures/generated")

    def test_symlinked_figure_integrity_register_is_refused(self):
        # BI-T07.5 observation O3: the integrity register is read through the contained reader.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            (root / "boundary-interface-figures").mkdir(parents=True)
            outside = Path(tmp) / "integrity.json"
            outside.write_text('{"illustrations": {}}\n')
            (root / sr.BI_FIGURE_INTEGRITY).symlink_to(outside)
            with self.assertRaisesRegex(sr.GenerationError, "symbolic link"):
                sr.bi_figures(root, DOCS, [])


def read_json_bytes(data: bytes):
    return json.loads(data.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
