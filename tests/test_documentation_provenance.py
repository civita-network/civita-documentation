"""Regression tests for scripts/documentation_provenance.py.

Most tests build a small synthetic documentation repository and two synthetic
source repositories (Git), so no network access is needed. The tests at the
end check the real repository; the source-dependent one runs when
CIVITA_SCHEMA_DIR, CIVITA_EDB_SCHEMA_DIR and CIVITA_BENCHMARKING_DIR point to
full checkouts.
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import documentation_provenance as dp  # noqa: E402

SCHEMA = "https://github.com/civita-network/civita-schema"
EDB = "https://github.com/civita-network/civita-experimental-database-schema"
BENCHMARKING = "https://github.com/civita-network/civita-benchmarking"
GIT_ENV = {**os.environ, "GIT_AUTHOR_NAME": "CIVITA test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
           "GIT_COMMITTER_NAME": "CIVITA test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}

HIERARCHY_GENERATOR = '''import hashlib
import json


def generate(raw):
    data = json.loads(raw)
    if "entities" not in data:
        raise ValueError("hierarchy entities changed; review figure layout")
    return ("% Generated from hierarchy.json; do not edit directly.\\n% JSON SHA-256: "
            + hashlib.sha256(raw).hexdigest() + "\\n" + "\\n".join(data["entities"]) + "\\n")
'''
# A stand-in appendix generator check: it expects the source file named after the script.
CHECKER = '''import sys
from pathlib import Path
args = sys.argv[1:]
directory = Path(args[args.index("--dir") + 1])
if not (directory / sys.argv[0].split("_")[-1].replace(".py", ".json")).is_file():
    sys.exit("source file missing")
print("component is up to date")
'''


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(directory, *args) -> str:
    return subprocess.run(["git", "-C", str(directory), *args], check=True, env=GIT_ENV,
                          capture_output=True, text=True).stdout.strip()


def write(root: Path, path: str, data):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, (dict, list)):
        data = json.dumps(data, indent=2) + "\n"
    target.write_bytes(data.encode() if isinstance(data, str) else data)
    return target


def commit(repo: Path, files: dict, message: str = "update") -> str:
    for path, data in files.items():
        write(repo, path, data)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def run(docs: Path, *args) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = dp.main(["--docs-dir", str(docs), *args])
    return code, out.getvalue() + err.getvalue()


class Fixture:
    """A synthetic documentation repository with two pinned source repositories."""

    LIBRARY = {"metadata": {"version": "1.0.0", "status": "draft"}}
    ITEM_PDF = b"%PDF-1.5 item figure /Producer (pdfTeX-test)"
    SYNC_PDF = b"%PDF-1.5 synchronized figure /Producer (pdfTeX-test)"
    HIERARCHY = {"entities": ["sources", "specimens"]}

    def __init__(self, base: Path):
        self.base = base
        self.schema = base / "civita-schema"
        self.edb = base / "civita-experimental-database-schema"
        self.docs = base / "civita-documentation"
        for repo, url in ((self.schema, SCHEMA), (self.edb, EDB)):
            repo.mkdir()
            git(repo, "init", "-q", "-b", "main")
            git(repo, "remote", "add", "origin", url)
        self.hierarchy_v1 = json.dumps(self.HIERARCHY).encode()
        self.s1 = commit(self.schema, {
            "lib.json": self.LIBRARY, "figs/item.pdf": self.ITEM_PDF, "figs/sync.pdf": self.SYNC_PDF,
            "library.json": {"figures": {"sync": {"pdf_path": "figs/sync.pdf"}}},
            "integrity.json": {"sync": {"pdf_sha256": sha(self.SYNC_PDF)}}})
        self.e1 = commit(self.edb, {"hierarchy.json": self.hierarchy_v1})
        self.e2 = commit(self.edb, {"README.md": "unrelated change\n"})
        self.hierarchy_v2 = json.dumps({"entities": ["sources", "specimens", "tests"]}).encode()
        self.e3 = commit(self.edb, {"hierarchy.json": self.hierarchy_v2})
        for repo in (self.schema, self.edb):
            git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.write_docs()

    def generated_hierarchy(self, raw: bytes) -> str:
        namespace = {}
        exec(HIERARCHY_GENERATOR, namespace)
        return namespace["generate"](raw)

    def write_docs(self):
        d = self.docs
        write(d, "main.tex", "\\documentclass{book}\n\\begin{document}\n"
              "\\input{provenance/scientific_provenance}\n\\input{Part-I}\n\\appendix\n"
              "\\input{Appendix-A}\n\\input{Appendix-B}\n\\end{document}\n"
              "\\includegraphics{figs/legacy.png} % after the end of the document\n")
        write(d, "Part-I.tex", "\\chapter{One}\n% \\includegraphics{figs/commented.png}\n"
              "\\begin{figure}\\includegraphics[width=1in]{./figs/manual.png}\\label{fig:manual}\\end{figure}\n"
              "\\begin{figure}\\includegraphics[width=1in]\n  {figs/hier.pdf}\\label{fig:hier}\\end{figure}\n"
              "\\begin{figure}\\includegraphics{figs/sync.pdf}\\label{fig:sync}\\end{figure}\n")
        write(d, "Appendix-A.tex", "\\chapter{Catalog}\\label{app:cat}\n\\input{cat/catalog}\n")
        write(d, "Appendix-B.tex", "\\chapter{Schemas}\\label{app:sch}\n\\input{sch/catalog}\n")
        write(d, "figs/manual.png", b"\x89PNG manual")
        write(d, "figs/sync.pdf", self.SYNC_PDF)
        write(d, "figs/cat/item.pdf", self.ITEM_PDF)
        write(d, "figs/hier.pdf", b"%PDF-1.5 hierarchy /Producer (pdfTeX-1.40.26)")
        write(d, "figs/build_hier.py", HIERARCHY_GENERATOR)
        write(d, "figs/hier.tex", self.generated_hierarchy(self.hierarchy_v1))
        write(d, "scripts/generate_lib.py", CHECKER)
        write(d, "scripts/generate_hierarchy.py", CHECKER)
        write(d, "cat/catalog.tex", "% generated\n\\input{cat/item}\n")
        write(d, "cat/item.tex", "% generated\n\\includegraphics{figs/cat/item.pdf}\n")
        write(d, "sch/catalog.tex", "% generated\nHierarchy reference.\n")
        self.write_component_manifests()
        write(d, dp.DECLARATIONS_FILE, self.declarations())

    def write_component_manifests(self, schema_commit=None, edb_commit=None):
        d = self.docs
        write(d, "cat/catalog_manifest.json", {
            "generator": {"script": "scripts/generate_lib.py", "version": "1"},
            "source": {"repository": SCHEMA, "commit": schema_commit or self.s1, "library_path": "lib.json",
                       "library_sha256": sha(json.dumps(self.LIBRARY, indent=2).encode() + b"\n"),
                       "library_version": "1.0.0", "library_status": "draft"},
            "item_count": 1,
            "catalog": "cat/catalog.tex", "catalog_sha256": sha((d / "cat/catalog.tex").read_bytes()),
            "items": [{"latex": "cat/item.tex", "latex_sha256": sha((d / "cat/item.tex").read_bytes()),
                       "figure_pdf": "figs/cat/item.pdf", "figure_pdf_sha256": sha(self.ITEM_PDF),
                       "figure_pdf_source": "figs/item.pdf"}]})
        write(d, "sch/catalog_manifest.json", {
            "generator": {"script": "scripts/generate_hierarchy.py", "version": "2"},
            "source": {"repository": EDB, "commit": edb_commit or self.e2, "hierarchy_path": "hierarchy.json",
                       "hierarchy_sha256": sha(self.hierarchy_v1), "hierarchy_version": "1.0.0",
                       "hierarchy_status": "draft"},
            "catalog": "sch/catalog.tex", "catalog_sha256": sha((d / "sch/catalog.tex").read_bytes())})

    def declarations(self) -> dict:
        return {
            "format_version": "1",
            "documentation": {
                "title": "Synthetic documentation", "repository": "https://github.com/civita-network/civita-documentation",
                "entry_point": "main.tex",
                "build": {"workflow": "compile.yml", "tool": "latexmk", "engine": "pdflatex",
                          "latexmk_arguments": "-pdf", "texlive_version": "2025"},
                "outputs": [{"path": "main.pdf", "build_record": "main.pdf.build.json"}]},
            "repositories": {"civita-schema": SCHEMA, "civita-experimental-database-schema": EDB},
            "components": [
                {"id": "appendix-a", "title": "Appendix A", "short_title": "Catalog", "appendix_source": "Appendix-A.tex",
                 "label": "app:cat", "manifest": "cat/catalog_manifest.json", "workflow": "cat.yml",
                 "check_command": "python3 scripts/generate_lib.py --dir {dir:civita-schema} --commit {commit:civita-schema}"},
                {"id": "appendix-b", "title": "Appendix B", "short_title": "Schemas", "appendix_source": "Appendix-B.tex",
                 "label": "app:sch", "manifest": "sch/catalog_manifest.json", "workflow": "sch.yml",
                 "check_command": "python3 scripts/generate_hierarchy.py --dir {dir:civita-experimental-database-schema} "
                                  "--commit {commit:civita-experimental-database-schema}"}],
            "figures": [
                {"id": "hier", "title": "Hierarchy", "path": "figs/hier.pdf", "label": "fig:hier", "category": "generated",
                 "generator": "figs/build_hier.py", "generated_source": "figs/hier.tex", "supporting_sources": [],
                 "derived_files": [], "basis": "test",
                 "source": {"repository": EDB, "commit": self.e1, "path": "hierarchy.json"}},
                {"id": "sync", "title": "Synchronized", "path": "figs/sync.pdf", "label": "fig:sync",
                 "category": "synchronized", "basis": "test",
                 "source": {"repository": SCHEMA, "commit": self.s1, "path": "figs/sync.pdf",
                            "declared_by": "library.json", "integrity_record": "integrity.json", "integrity_key": "sync"}},
                {"id": "manual", "title": "Manual", "path": "figs/manual.png", "label": "fig:manual",
                 "category": "manual", "basis": "test"}],
            "acknowledged_divergences": []}

    def edit_declarations(self, change):
        declarations = json.loads((self.docs / dp.DECLARATIONS_FILE).read_text())
        change(declarations)
        write(self.docs, dp.DECLARATIONS_FILE, declarations)

    def edit_manifest(self, path, change):
        manifest = json.loads((self.docs / path).read_text())
        change(manifest)
        write(self.docs, path, manifest)

    def generate(self):
        code, output = run(self.docs, "generate")
        assert code == 0, output
        return json.loads((self.docs / dp.MANIFEST_FILE).read_text())

    def verify(self, *extra):
        return run(self.docs, "verify", "--schema-dir", str(self.schema), "--edb-dir", str(self.edb), *extra)


class ProvenanceTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.fx = Fixture(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def assertFails(self, args, *fragments):
        code, output = run(self.fx.docs, *args) if args else self.fx.verify()
        self.assertEqual(code, 1, output)
        for fragment in fragments:
            self.assertIn(fragment, output)
        return output


class SourceCompletenessTests(ProvenanceTestCase):
    def test_all_components_and_figures_are_represented(self):
        manifest = self.fx.generate()
        self.assertEqual([c["id"] for c in manifest["components"]], ["appendix-a", "appendix-b"])
        figures = {f["path"]: f for f in manifest["figures"]}
        self.assertEqual(set(figures), {"figs/manual.png", "figs/hier.pdf", "figs/sync.pdf", "figs/cat/item.pdf"})
        self.assertEqual(figures["figs/cat/item.pdf"]["provenance_record"], "cat/catalog_manifest.json")
        self.assertEqual(figures["figs/cat/item.pdf"]["category"], "synchronized")
        self.assertEqual(figures["figs/hier.pdf"]["category"], "generated")
        self.assertEqual(figures["figs/hier.pdf"]["pdf_producer"], "pdfTeX-1.40.26")
        self.assertEqual(figures["figs/manual.png"]["category"], "manual")
        self.assertNotIn("figs/legacy.png", figures)  # after \end{document}
        self.assertNotIn("figs/commented.png", figures)
        self.assertIn("Part-I.tex", manifest["manual_content"]["tex"])
        self.assertNotIn("cat/item.tex", manifest["manual_content"]["tex"])
        self.assertEqual(run(self.fx.docs, "check")[0], 0)

    def test_bibliography_is_authored_content(self):
        main = self.fx.docs / "main.tex"
        main.write_text(main.read_text().replace("\\end{document}", "\\bibliography{references}\n\\end{document}", 1))
        self.assertFails(["generate"], "bibliography database references.bib (named in main.tex) does not exist")
        write(self.fx.docs, "references.bib", "@article{a_2000, title = {T}}\n")
        manifest = self.fx.generate()
        self.assertEqual(manifest["manual_content"]["bibliography"], ["references.bib"])
        self.assertNotIn("references.bib", manifest["manual_content"]["tex"])
        self.assertIn("references.bib", (self.fx.docs / dp.TEX_FILE).read_text())
        # Editing the authored bibliography needs no regeneration, like any narrative edit.
        write(self.fx.docs, "references.bib", "@article{a_2000, title = {Revised}}\n")
        code, output = run(self.fx.docs, "check")
        self.assertEqual(code, 0, output)

    def test_single_bibliography(self):
        write(self.fx.docs, "references.bib", "")
        main = self.fx.docs / "main.tex"
        main.write_text(main.read_text().replace(
            "\\end{document}", "\\bibliography{references}\n\\bibliography{references}\n\\end{document}", 1))
        self.assertFails(["generate"], "single \\bibliography")

    def test_missing_component_manifest(self):
        self.fx.generate()
        (self.fx.docs / "sch/catalog_manifest.json").unlink()
        self.assertFails(["check"], "missing component manifest of appendix-b")

    def test_future_generated_appendix_must_be_registered(self):
        self.fx.generate()
        write(self.fx.docs, "newcat/catalog_manifest.json", {"generator": {"script": "x", "version": "1"}})
        self.assertFails(["check"], "newcat/catalog_manifest.json is not registered")

    def test_unregistered_generator(self):
        self.fx.generate()
        write(self.fx.docs, "scripts/generate_new_appendix.py", "")
        self.assertFails(["check"], "scripts/generate_new_appendix.py has no registered component manifest")

    def test_figure_without_provenance(self):
        self.fx.generate()
        write(self.fx.docs, "figs/new.png", b"png")
        part = self.fx.docs / "Part-I.tex"
        part.write_text(part.read_text() + "\\includegraphics{figs/new.png}\n")
        self.assertFails(["check"], "figure figs/new.png (included by Part-I.tex) has no declared provenance")

    def test_missing_scientific_figure(self):
        self.fx.generate()
        (self.fx.docs / "figs/sync.pdf").unlink()
        self.assertFails(["check"], "missing scientific figure sync figs/sync.pdf")

    def test_stale_figure_declaration(self):
        self.fx.edit_declarations(lambda d: d["figures"].append(
            {"id": "old", "title": "Old", "path": "figs/old.png", "label": "fig:old", "category": "manual", "basis": "x"}))
        self.assertFails(["generate"], "declared figure figs/old.png is not included")

    def test_invalid_repository_url(self):
        self.fx.edit_manifest("cat/catalog_manifest.json",
                              lambda m: m["source"].update(repository="https://example.org/civita-schema"))
        self.assertFails(["generate"], "is not a https://github.com/civita-network/ URL")

    def test_provenance_text_is_generated_whether_or_not_it_is_printed(self):
        self.assertEqual(self.fx.generate()["documentation"]["provenance_text_printed_in"], ["main.tex"])
        main = self.fx.docs / "main.tex"
        main.write_text(main.read_text().replace("\\input{provenance/scientific_provenance}\n",
                                                 "% \\input{provenance/scientific_provenance}\n"))
        manifest = self.fx.generate()
        self.assertEqual(manifest["documentation"]["provenance_text_printed_in"], [])
        self.assertTrue((self.fx.docs / dp.TEX_FILE).is_file())
        self.assertNotIn(dp.TEX_FILE, manifest["documentation"].get("manual_tex", []))
        self.assertEqual(run(self.fx.docs, "check")[0], 0)

    def make_companion(self):
        """Move Appendix A into a separately compiled companion document."""
        d = self.fx.docs
        main = d / "main.tex"
        main.write_text(main.read_text().replace("\\input{Appendix-A}\n", ""))
        write(d, "companion.tex", "\\documentclass{article}\n\\begin{document}\n\\input{Appendix-A}\n"
              "\\end{document}\n")

        def change(declarations):
            comp = declarations["components"][0]
            del comp["appendix_source"]
            comp.update(document="companion.tex", catalog_source="Appendix-A.tex")
            declarations["documentation"]["outputs"].append(
                {"path": "companion.pdf", "entry_point": "companion.tex", "build_record": "companion.pdf.build.json"})
        self.fx.edit_declarations(change)

    def test_companion_document_component(self):
        self.make_companion()
        manifest = self.fx.generate()
        comp = next(c for c in manifest["components"] if c["id"] == "appendix-a")
        self.assertEqual((comp["document"], comp["catalog_source"]), ("companion.tex", "Appendix-A.tex"))
        self.assertNotIn("appendix_source", comp)
        self.assertEqual([o["entry_point"] for o in manifest["documentation"]["outputs"]],
                         ["main.tex", "companion.tex"])
        text = (self.fx.docs / dp.TEX_FILE).read_text()
        self.assertIn("the separately published Appendix A", text)
        code, output = self.fx.verify("--run-component-checks")
        self.assertEqual(code, 0, output)
        self.assertIn("appendix-a: component is up to date", output)

    def test_companion_component_must_be_in_its_document(self):
        self.make_companion()
        write(self.fx.docs, "companion.tex", "\\documentclass{article}\n\\begin{document}\nEmpty.\n"
              "\\end{document}\n")
        code, output = run(self.fx.docs, "generate")
        self.assertEqual(code, 1, output)
        self.assertIn("Appendix-A.tex", output)

    def test_component_needs_a_document_declaration(self):
        self.fx.edit_declarations(lambda d: d["components"][0].pop("appendix_source"))
        self.assertFails(["generate"], "must declare either appendix_source, chapter_source, or document and catalog_source")

    def test_sources_and_references_resolve(self):
        self.fx.generate()
        code, output = self.fx.verify("--run-component-checks")
        self.assertEqual(code, 0, output)
        self.assertIn("appendix-a: component is up to date", output)
        self.assertIn("appendix-b: component is up to date", output)

    def test_missing_source_checkout_is_reported(self):
        self.fx.generate()
        code, output = run(self.fx.docs, "verify", "--schema-dir", str(self.fx.schema))
        self.assertEqual(code, 1)
        self.assertIn(f"no checkout supplied for {EDB}", output)


class RevisionIntegrityTests(ProvenanceTestCase):
    def test_abbreviated_commit_rejected(self):
        self.fx.edit_manifest("cat/catalog_manifest.json", lambda m: m["source"].update(commit=self.fx.s1[:12]))
        self.assertFails(["generate"], "is not a complete 40-character lowercase Git SHA")

    def test_branch_name_rejected(self):
        self.fx.edit_declarations(lambda d: d["figures"][1]["source"].update(commit="main"))
        self.assertFails(["generate"], "commit 'main' is not a complete 40-character")

    def test_stale_generated_catalog_output(self):
        self.fx.generate()
        write(self.fx.docs, "cat/item.tex", "% generated\nedited by hand\n\\includegraphics{figs/cat/item.pdf}\n")
        self.assertFails(["check"], "cat/item.tex does not match its recorded checksum")

    def test_unrecorded_file_in_catalog_directory(self):
        self.fx.generate()
        write(self.fx.docs, "cat/extra.tex", "")
        self.assertFails(["check"], "cat/extra.tex is not recorded in the component manifest")

    def test_source_checksum_mismatch(self):
        self.fx.edit_manifest("cat/catalog_manifest.json", lambda m: m["source"].update(library_sha256="0" * 64))
        self.fx.generate()
        self.assertFails(None, "lib.json (appendix-a): checksum mismatch")

    def test_unresolvable_commit(self):
        self.fx.edit_manifest("cat/catalog_manifest.json", lambda m: m["source"].update(commit="1" * 40))
        self.fx.generate()
        self.assertFails(None, f"civita-schema commit {'1' * 40} does not exist")

    def test_commit_outside_main_history(self):
        tree = git(self.fx.schema, "rev-parse", "HEAD^{tree}")
        side = subprocess.run(["git", "-C", str(self.fx.schema), "commit-tree", tree, "-m", "side"],
                              check=True, env=GIT_ENV, capture_output=True, text=True).stdout.strip()
        self.fx.edit_manifest("cat/catalog_manifest.json", lambda m: m["source"].update(commit=side))
        self.fx.edit_declarations(lambda d: d["figures"][1]["source"].update(commit=side))
        self.fx.generate()
        self.assertFails(None, f"commit {side} is not in the history of main")

    def test_wrong_checkout_rejected(self):
        self.fx.generate()
        code, output = run(self.fx.docs, "verify", "--schema-dir", str(self.fx.edb), "--edb-dir", str(self.fx.edb))
        self.assertEqual(code, 1)
        self.assertIn("is not a checkout of https://github.com/civita-network/civita-schema", output)

    def test_conflicting_checksums_at_one_revision(self):
        self.fx.edit_declarations(lambda d: d["figures"][0]["source"].update(commit=self.fx.e2))
        write(self.fx.docs, "figs/hier.tex", self.fx.generated_hierarchy(self.fx.hierarchy_v2))
        self.assertFails(["generate"], "conflicting checksums for civita-experimental-database-schema:hierarchy.json")

    def test_divergent_revisions_are_reported(self):
        self.fx.edit_declarations(lambda d: d["figures"][0]["source"].update(commit=self.fx.e3))
        write(self.fx.docs, "figs/hier.tex", self.fx.generated_hierarchy(self.fx.hierarchy_v2))
        output = self.assertFails(["generate"], "scientific/documentation consistency issue",
                                  "figure:hier at " + self.fx.e3[:12], "appendix-b at " + self.fx.e2[:12])
        self.assertIn("Do not resolve this silently", output)

    def test_acknowledged_divergence_is_recorded(self):
        self.fx.edit_declarations(lambda d: (d["figures"][0]["source"].update(commit=self.fx.e3),
                                             d["acknowledged_divergences"].append(
                                                 {"repository": EDB, "path": "hierarchy.json",
                                                  "reason": "Figure updated ahead of Appendix B for review."})))
        write(self.fx.docs, "figs/hier.tex", self.fx.generated_hierarchy(self.fx.hierarchy_v2))
        code, output = run(self.fx.docs, "generate")
        self.assertEqual(code, 0, output)
        self.assertIn("acknowledged divergence", output)
        item = json.loads((self.fx.docs / dp.MANIFEST_FILE).read_text())["consistency"]["cross_revision_resources"][0]
        self.assertEqual(item["status"], "divergent")
        self.assertIn("differs as used", (self.fx.docs / dp.TEX_FILE).read_text())

    def test_compatible_independent_pins_remain_distinguishable(self):
        manifest = self.fx.generate()
        edb = next(r for r in manifest["source_repositories"] if r["repository"] == EDB)
        self.assertEqual([(r["commit"], r["consumers"]) for r in edb["revisions"]],
                         sorted([(self.fx.e1, ["figure:hier"]), (self.fx.e2, ["appendix-b"])]))
        item = manifest["consistency"]["cross_revision_resources"][0]
        self.assertEqual((item["path"], item["status"]), ("hierarchy.json", "identical"))
        tex = (self.fx.docs / dp.TEX_FILE).read_text()
        self.assertIn("two independently pinned revisions", tex)
        self.assertIn("its content is identical", tex)
        self.assertEqual(self.fx.verify()[0], 0)

    def test_generated_figure_must_match_its_source(self):
        tex = self.fx.generated_hierarchy(self.fx.hierarchy_v1).replace("specimens", "edited")
        write(self.fx.docs, "figs/hier.tex", tex)
        self.fx.generate()
        self.assertFails(None, "figs/hier.tex is not the output of figs/build_hier.py")

    def test_synchronized_figure_must_be_declared_by_the_library(self):
        self.fx.edit_declarations(lambda d: d["figures"][1]["source"].update(declared_by="lib.json"))
        self.fx.generate()
        self.assertFails(None, "figs/sync.pdf is not declared by lib.json")

    def test_synchronized_figure_must_match_its_source(self):
        write(self.fx.docs, "figs/sync.pdf", b"%PDF-1.5 locally edited")
        self.fx.generate()
        self.assertFails(None, "figs/sync.pdf (figure:sync): checksum mismatch",
                         "the checksum is not the one recorded in integrity.json")


class DeterminismTests(ProvenanceTestCase):
    def test_identical_inputs_generate_identical_content(self):
        self.fx.generate()
        first = {p: (self.fx.docs / p).read_bytes() for p in (dp.MANIFEST_FILE, dp.TEX_FILE)}
        copy = Path(self.tmp.name) / "copy"
        shutil.copytree(self.fx.docs, copy)
        (copy / dp.MANIFEST_FILE).unlink()
        self.assertEqual(run(copy, "generate")[0], 0)
        for path, data in first.items():
            self.assertEqual((copy / path).read_bytes(), data, path)

    def test_key_order_does_not_affect_output(self):
        self.fx.generate()
        before = (self.fx.docs / dp.MANIFEST_FILE).read_bytes()
        for path in ("cat/catalog_manifest.json", dp.DECLARATIONS_FILE):
            data = json.loads((self.fx.docs / path).read_text())
            reordered = json.loads(json.dumps(data), object_pairs_hook=lambda pairs: dict(reversed(pairs)))
            write(self.fx.docs, path, reordered)
        self.assertEqual(run(self.fx.docs, "check")[0], 0)
        self.fx.generate()
        self.assertEqual((self.fx.docs / dp.MANIFEST_FILE).read_bytes(), before)

    def test_no_rewrite_when_inputs_are_unchanged(self):
        self.fx.generate()
        stamps = {p: (self.fx.docs / p).stat().st_mtime_ns for p in (dp.MANIFEST_FILE, dp.TEX_FILE)}
        code, output = run(self.fx.docs, "generate")
        self.assertEqual(code, 0)
        self.assertNotIn("wrote", output)
        for path, stamp in stamps.items():
            self.assertEqual((self.fx.docs / path).stat().st_mtime_ns, stamp)

    def test_narrative_edit_does_not_require_regeneration(self):
        self.fx.generate()
        part = self.fx.docs / "Part-I.tex"
        part.write_text(part.read_text() + "Additional narrative paragraph.\n")
        self.assertEqual(run(self.fx.docs, "check")[0], 0)

    def test_scientific_input_change_requires_regeneration(self):
        self.fx.generate()
        self.fx.edit_manifest("sch/catalog_manifest.json", lambda m: m["source"].update(commit=self.fx.e1))
        self.assertFails(["check"], "documentation_provenance.json is out of date")


class BuildIntegrityTests(ProvenanceTestCase):
    def setUp(self):
        super().setUp()
        self.fx.generate()
        docs = self.fx.docs
        git(docs, "init", "-q", "-b", "main")
        write(docs, ".gitignore", "provenance/build_identity.tex\n*.fls\n*.log\n")
        self.source = commit(docs, {}, "source")

    def fake_build(self, extra_reads=()):
        docs = self.fx.docs
        inventory = dp.latex_inventory(docs, "main.tex")
        reads = inventory["tex"] + list(inventory["graphics"]) + [dp.IDENTITY_FILE, "main.aux", *extra_reads]
        write(docs, "main.fls", f"PWD {docs}\n" + "".join(f"INPUT {docs}/{p}\n" for p in reads)
              + "INPUT /usr/share/texmf/tex/latex/base/book.cls\nOUTPUT main.pdf\n")
        write(docs, "main.log", "This is pdfTeX, Version 3.141592653-2.6-1.40.27 (TeX Live 2025)\n")
        write(docs, "main.aux", "")
        write(docs, "main.pdf", b"%PDF-1.5 compiled /Producer (pdfTeX-1.40.27)")

    def test_identity_names_the_source_commit_and_tree(self):
        code, output = run(self.fx.docs, "build-identity", "--source-commit", self.source)
        self.assertEqual(code, 0, output)
        identity = dp.read_identity(self.fx.docs)
        self.assertEqual(identity["commit"], self.source)
        self.assertTrue(identity["clean"])
        self.assertEqual(identity["tree_digest"], dp.commit_tree_digest(self.fx.docs, self.source))

    def test_identity_rejects_another_commit_and_modified_tree(self):
        self.assertEqual(run(self.fx.docs, "build-identity", "--source-commit", "2" * 40)[0], 1)
        part = self.fx.docs / "Part-I.tex"
        part.write_text(part.read_text() + "uncommitted\n")
        code, output = run(self.fx.docs, "build-identity")
        self.assertEqual(code, 1)
        self.assertIn("working tree differs from the source commit in Part-I.tex", output)

    def test_publication_outputs_do_not_change_the_source_identity(self):
        digest = dp.worktree_identity(self.fx.docs)["tree_digest"]
        write(self.fx.docs, "main.pdf", b"%PDF any")
        write(self.fx.docs, "main.pdf.build.json", "{}")
        self.assertEqual(dp.worktree_identity(self.fx.docs)["tree_digest"], digest)

    def test_record_and_publication_commit(self):
        run(self.fx.docs, "build-identity", "--source-commit", self.source)
        self.fake_build()
        code, output = run(self.fx.docs, "build-record", "--run-url", "https://example.invalid/run/1")
        self.assertEqual(code, 0, output)
        record = json.loads((self.fx.docs / "main.pdf.build.json").read_text())
        self.assertEqual(record["documentation"]["source_commit"], self.source)
        self.assertEqual(record["outputs"][0]["sha256"], sha((self.fx.docs / "main.pdf").read_bytes()))
        self.assertIn("figs/hier.pdf", record["build"]["latex_inputs"])
        self.assertIsNone(record["publication"]["commit"])
        # The manifest and the provenance text never contain the documentation commit or the PDF checksum.
        for path in (dp.MANIFEST_FILE, dp.TEX_FILE):
            text = (self.fx.docs / path).read_text()
            self.assertNotIn(self.source, text)
            self.assertNotIn(record["outputs"][0]["sha256"], text)
        git(self.fx.docs, "add", "-f", "main.pdf", "main.pdf.build.json")
        git(self.fx.docs, "commit", "-q", "-m", "docs: regenerate main.pdf [skip ci]")
        code, output = run(self.fx.docs, "check")
        self.assertEqual(code, 0, output)
        code, output = self.fx.verify()
        self.assertEqual(code, 0, output)
        self.assertNotIn("build record", output)

    def test_altered_pdf_is_detected(self):
        run(self.fx.docs, "build-identity")
        self.fake_build()
        self.assertEqual(run(self.fx.docs, "build-record")[0], 0)
        write(self.fx.docs, "main.pdf", b"%PDF-1.5 replaced")
        self.assertFails(None, "main.pdf does not match the checksum in main.pdf.build.json")

    def test_publication_commit_with_other_changes_is_detected(self):
        run(self.fx.docs, "build-identity")
        self.fake_build()
        run(self.fx.docs, "build-record")
        part = self.fx.docs / "Part-I.tex"
        part.write_text(part.read_text() + "changed with the PDF\n")
        git(self.fx.docs, "add", "-f", "main.pdf", "main.pdf.build.json", "Part-I.tex")
        git(self.fx.docs, "commit", "-q", "-m", "mixed")
        self.assertFails(None, "also changes Part-I.tex")

    def test_build_reading_unaccounted_files_is_rejected(self):
        run(self.fx.docs, "build-identity")
        write(self.fx.docs, "notes.tex", "untracked")
        self.fake_build(extra_reads=["notes.tex"])
        code, output = run(self.fx.docs, "build-record")
        self.assertEqual(code, 1)
        self.assertIn("not tracked in Git: notes.tex", output)
        commit(self.fx.docs, {}, "track notes")
        run(self.fx.docs, "build-identity")
        self.fake_build(extra_reads=["notes.tex"])
        code, output = run(self.fx.docs, "build-record")
        self.assertEqual(code, 1)
        self.assertIn("does not account for: notes.tex", output)

    def test_build_missing_a_recorded_input_is_rejected(self):
        run(self.fx.docs, "build-identity")
        self.fake_build()
        fls = self.fx.docs / "main.fls"
        fls.write_text("\n".join(line for line in fls.read_text().splitlines() if "figs/sync.pdf" not in line))
        code, output = run(self.fx.docs, "build-record")
        self.assertEqual(code, 1)
        self.assertIn("did not read: figs/sync.pdf", output)

    def test_build_record_requires_bibtex_to_read_the_bibliography(self):
        main = self.fx.docs / "main.tex"
        main.write_text(main.read_text().replace("\\end{document}", "\\bibliography{references}\n\\end{document}", 1))
        write(self.fx.docs, "references.bib", "@article{a_2000, title = {T}}\n")
        self.fx.generate()
        commit(self.fx.docs, {}, "add bibliography")
        run(self.fx.docs, "build-identity")
        self.fake_build()
        code, output = run(self.fx.docs, "build-record")
        self.assertEqual(code, 1)
        self.assertIn("BibTeX log main.blg is missing", output)
        write(self.fx.docs, "main.blg", "Database file #1: other.bib\n")
        code, output = run(self.fx.docs, "build-record")
        self.assertEqual(code, 1)
        self.assertIn("BibTeX did not read the bibliography database references.bib", output)
        write(self.fx.docs, "main.blg", "The style file: unsrtnat.bst\nDatabase file #1: references.bib\n")
        code, output = run(self.fx.docs, "build-record")
        self.assertEqual(code, 0, output)
        record = json.loads((self.fx.docs / "main.pdf.build.json").read_text())
        self.assertEqual(record["build"]["bibtex_databases"], ["references.bib"])
        self.assertNotIn("references.bib", record["build"]["latex_inputs"])

    def test_record_for_a_companion_output(self):
        docs = self.fx.docs
        write(docs, "companion.tex", "\\documentclass{article}\n\\begin{document}\nCompanion.\n\\end{document}\n")
        self.fx.edit_declarations(lambda d: d["documentation"]["outputs"].append(
            {"path": "companion.pdf", "entry_point": "companion.tex", "build_record": "companion.pdf.build.json"}))
        self.fx.generate()
        commit(docs, {}, "add companion")
        run(docs, "build-identity")
        write(docs, "companion.fls", f"PWD {docs}\nINPUT {docs}/companion.tex\nINPUT {docs}/{dp.IDENTITY_FILE}\n"
              "OUTPUT companion.pdf\n")
        write(docs, "companion.log", "This is pdfTeX, Version 3.141592653-2.6-1.40.27 (TeX Live 2025)\n")
        write(docs, "companion.pdf", b"%PDF-1.5 companion /Producer (pdfTeX-1.40.27)")
        self.assertEqual(run(docs, "build-record", "--output", "nothing.pdf")[0], 1)
        code, output = run(docs, "build-record", "--output", "companion.pdf")
        self.assertEqual(code, 0, output)
        record = json.loads((docs / "companion.pdf.build.json").read_text())
        self.assertEqual(record["build"]["entry_point"], "companion.tex")
        self.assertEqual(record["outputs"][0]["path"], "companion.pdf")
        self.assertEqual(record["outputs"][0]["sha256"], sha((docs / "companion.pdf").read_bytes()))
        self.assertFalse((docs / "main.pdf.build.json").exists())

    def test_missing_build_record_is_a_warning_not_an_assertion(self):
        code, output = run(self.fx.docs, "verify")
        self.assertEqual(code, 0, output)
        self.assertIn("has no build record", output)
        self.assertIn("source commits and checksums were not verified", output)


class RepositoryTests(unittest.TestCase):
    """The committed consolidated provenance of this repository."""

    def test_repository_provenance_is_current(self):
        code, output = run(ROOT, "check")
        self.assertEqual(code, 0, output)

    def test_repository_registers_every_appendix(self):
        manifest = json.loads((ROOT / dp.MANIFEST_FILE).read_text())
        self.assertEqual({c["manifest"] for c in manifest["components"]},
                         {"geometries/catalog_manifest.json", "vocabularies/catalog_manifest.json",
                          "schemas/catalog_manifest.json", "reinforcements/catalog_manifest.json",
                          "test-type-specifications/catalog_manifest.json",
                          "benchmark-specifications/catalog_manifest.json",
                          "boundary-interface-specifications/catalog_manifest.json"})
        # CIVITA-ADR-DOC-0001: entity references in Chapter 8, Appendices A to G (G: CIVITA-ADR-EDB-0018, BI-T07).
        sources = {c["id"]: c.get("appendix_source") or c.get("chapter_source") for c in manifest["components"]}
        self.assertEqual(sources, {"chapter-8": "Part-III.tex", "appendix-a": "Appendix-A.tex",
                                   "appendix-b": "Appendix-B.tex", "appendix-c": "Appendix-C.tex",
                                   "appendix-d": "Appendix-D.tex", "appendix-e": "Appendix-E.tex",
                                   "appendix-f": "Appendix-F.tex", "appendix-g": "Appendix-G.tex"})
        reinforcement = next(c for c in manifest["components"] if c["id"] == "appendix-b")
        self.assertEqual(reinforcement["manifest"], "reinforcements/catalog_manifest.json")
        self.assertNotIn("document", reinforcement)
        self.assertEqual(manifest["documentation"]["provenance_text_printed_in"], [])
        self.assertEqual([o["path"] for o in manifest["documentation"]["outputs"]],
                         ["main.pdf", "reinforcement_catalog.pdf"])
        self.assertIn("figs/database_hierarchy.pdf", {f["path"] for f in manifest["figures"]})

    @unittest.skipUnless(os.environ.get("CIVITA_SCHEMA_DIR") and os.environ.get("CIVITA_EDB_SCHEMA_DIR")
                         and os.environ.get("CIVITA_BENCHMARKING_DIR"),
                         "CIVITA_SCHEMA_DIR, CIVITA_EDB_SCHEMA_DIR and CIVITA_BENCHMARKING_DIR are not set")
    def test_repository_sources(self):
        schema, edb = os.environ["CIVITA_SCHEMA_DIR"], os.environ["CIVITA_EDB_SCHEMA_DIR"]
        benchmarking = os.environ["CIVITA_BENCHMARKING_DIR"]
        if any(git(d, "rev-parse", "--is-shallow-repository") == "true" for d in (schema, edb, benchmarking)):
            self.skipTest("source checkouts are shallow")
        out, err = io.StringIO(), io.StringIO()
        report = dp.Report()
        manifest = json.loads((ROOT / dp.MANIFEST_FILE).read_text())
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            dp.verify_sources(ROOT, manifest, {SCHEMA: Path(schema), EDB: Path(edb),
                                               BENCHMARKING: Path(benchmarking)}, report, False)
        self.assertEqual(report.errors, [])


if __name__ == "__main__":
    unittest.main()
