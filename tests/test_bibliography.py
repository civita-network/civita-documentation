"""Regression tests for scripts/validate_bibliography.py.

Most tests run the validator on a small synthetic documentation tree. The last
class checks the repository itself. No network access is needed.
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import documentation_provenance as dp  # noqa: E402
import validate_bibliography as vb  # noqa: E402

GOOD_ENTRY = """@article{smith_jones_2001,
  author       = {Smith, A. and Jones, B.},
  title        = {Fracture of {LDPM} specimens},
  journal      = {Journal of Tests},
  year         = {2001},
  volume       = {1},
  number       = {2},
  pages        = {10--20},
  doi          = {10.1234/test.2001.1},
  verification = {crossref:2026-12-24},
}
"""
OTHER_ENTRY = """@article{doe_2010,
  author       = {Doe, C.},
  title        = {Another study},
  journal      = {Journal of Tests},
  year         = {2010},
  volume       = {3},
  pages        = {1--9},
  doi          = {10.1234/test.2010.7},
  verification = {crossref:2026-12-24},
}
"""


def run(docs: Path, *args) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = vb.main(["--docs-dir", str(docs), *args])
    return code, out.getvalue() + err.getvalue()


class SyntheticDocs:
    """main.tex with a narrative part, a generated appendix and a bibliography."""

    def __init__(self, base: Path):
        self.root = base
        self.write("main.tex", "\\documentclass{book}\n\\begin{document}\n"
                   "\\input{provenance/scientific_provenance}\n\\input{Part-I}\n\\appendix\n"
                   "\\input{Appendix-A}\n\\bibliographystyle{unsrtnat}\n\\bibliography{references}\n"
                   "\\end{document}\nLegacy text \\cite{legacy_1990} after the end of the document.\n")
        self.write("Part-I.tex", "\\chapter{One}\nA claim~\\cite{smith_jones_2001}. "
                   "Another~\\citep[p.~3]{doe_2010}.\n% \\cite{commented_2000}\n")
        self.write("Appendix-A.tex", "\\chapter{Catalog}\\label{app:cat}\n\\input{cat/catalog}\n")
        self.write("cat/catalog.tex", "% generated\nEntry.\n")
        self.write("scripts/generate_lib.py", "print('ok')\n")
        self.write("references.bib", GOOD_ENTRY + "\n" + OTHER_ENTRY)
        self.write_manifest()
        self.write(dp.DECLARATIONS_FILE, json.dumps({
            "format_version": "1",
            "documentation": {"title": "T", "repository": "https://github.com/civita-network/civita-documentation",
                              "entry_point": "main.tex", "build": {},
                              "outputs": [{"path": "main.pdf", "build_record": "main.pdf.build.json"}]},
            "repositories": {"civita-schema": "https://github.com/civita-network/civita-schema"},
            "components": [{"id": "appendix-a", "title": "A", "short_title": "Catalog",
                            "appendix_source": "Appendix-A.tex", "label": "app:cat",
                            "manifest": "cat/catalog_manifest.json", "workflow": "w.yml", "check_command": "true"}],
            "figures": [], "acknowledged_divergences": []}))

    def write(self, path: str, text: str):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def write_manifest(self):
        self.write("cat/catalog_manifest.json", json.dumps({
            "generator": {"script": "scripts/generate_lib.py", "version": "1"},
            "source": {"repository": "https://github.com/civita-network/civita-schema", "commit": "a" * 40},
            "catalog": "cat/catalog.tex",
            "catalog_sha256": dp.sha256((self.root / "cat/catalog.tex").read_bytes())}))

    def bib(self, text: str):
        self.write("references.bib", text)


class BibliographyTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.docs = SyntheticDocs(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def assertValid(self, *args):
        code, output = run(self.docs.root, *args)
        self.assertEqual(code, 0, output)
        return output

    def assertInvalid(self, *fragments, args=()):
        code, output = run(self.docs.root, *args)
        self.assertEqual(code, 1, output)
        for fragment in fragments:
            self.assertIn(fragment, output)
        return output


class SourceChecks(BibliographyTestCase):
    def test_consistent_bibliography(self):
        output = self.assertValid()
        self.assertIn("2 entries in references.bib", output)
        self.assertIn("does not establish the scientific relevance", output)

    def test_legacy_and_commented_citations_are_ignored(self):
        cited = vb.active_citations(self.docs.root)
        self.assertEqual(set(cited), {"smith_jones_2001", "doe_2010"})

    def test_missing_bibliography_file(self):
        (self.docs.root / "references.bib").unlink()
        self.assertInvalid("bibliography database references.bib", "does not exist")

    def test_missing_bibliography_command(self):
        main = self.docs.root / "main.tex"
        main.write_text(main.read_text().replace("\\bibliography{references}\n", ""))
        self.assertInvalid("exactly one BibTeX database")

    def test_missing_citation_key(self):
        self.docs.write("Part-I.tex", "A claim~\\cite{smith_jones_2001,doe_2010,ghost_1999}.\n")
        self.assertInvalid("citation key ghost_1999 (cited in Part-I.tex) is not defined")

    def test_unused_entry(self):
        self.docs.write("Part-I.tex", "A claim~\\cite{smith_jones_2001}.\n")
        self.assertInvalid("entry doe_2010 is never cited")

    def test_duplicate_key(self):
        self.docs.bib(GOOD_ENTRY + OTHER_ENTRY + GOOD_ENTRY.replace("10.1234/test.2001.1", "10.1234/x"))
        self.assertInvalid("duplicate citation key")

    def test_duplicate_doi_under_another_key(self):
        twin = GOOD_ENTRY.replace("smith_jones_2001", "smith_2001").replace("Fracture of", "Cracking of")
        self.docs.bib(GOOD_ENTRY + OTHER_ENTRY + twin.replace("10.1234/test.2001.1", "10.1234/TEST.2001.1"))
        self.docs.write("Part-I.tex", "\\cite{smith_jones_2001,doe_2010,smith_2001}\n")
        self.assertInvalid("DOI 10.1234/TEST.2001.1 is also recorded by smith_jones_2001")

    def test_duplicate_publication_without_doi_match(self):
        twin = GOOD_ENTRY.replace("smith_jones_2001", "smith_2001").replace("10.1234/test.2001.1", "10.9999/z")
        self.docs.bib(GOOD_ENTRY + OTHER_ENTRY + twin)
        self.docs.write("Part-I.tex", "\\cite{smith_jones_2001,doe_2010,smith_2001}\n")
        self.assertInvalid("same title and year as smith_jones_2001")

    def test_missing_required_fields(self):
        self.docs.bib(GOOD_ENTRY.replace("  volume       = {1},\n", "").replace(
            "  verification = {crossref:2026-12-24},\n", "") + OTHER_ENTRY)
        self.assertInvalid("missing required field(s) volume, verification")

    def test_invalid_doi(self):
        self.docs.bib(GOOD_ENTRY.replace("10.1234/test.2001.1", "https://doi.org/10.1234/test.2001.1")
                      + OTHER_ENTRY)
        self.assertInvalid("invalid DOI")

    def test_key_convention_and_year(self):
        self.docs.bib(GOOD_ENTRY.replace("smith_jones_2001", "SmithJones2001") + OTHER_ENTRY)
        self.docs.write("Part-I.tex", "\\cite{SmithJones2001,doe_2010}\n")
        self.assertInvalid("key does not follow the convention")
        self.docs.bib(GOOD_ENTRY.replace("smith_jones_2001", "smith_jones_2002") + OTHER_ENTRY)
        self.docs.write("Part-I.tex", "\\cite{smith_jones_2002,doe_2010}\n")
        self.assertInvalid("key year does not match the year field 2001")

    def test_non_ascii_and_unprotected_acronyms(self):
        self.docs.bib(GOOD_ENTRY.replace("Smith, A.", "Sm\u00eeth, A.").replace("{LDPM}", "LDPM") + OTHER_ENTRY)
        self.assertInvalid("non-ASCII characters on lines [2]", "protect acronyms in the title with braces: LDPM")

    def test_digit_acronym_must_be_protected(self):
        self.docs.bib(GOOD_ENTRY.replace("Fracture of {LDPM} specimens", "3D printed specimens") + OTHER_ENTRY)
        self.assertInvalid("protect acronyms in the title with braces: 3D")

    def test_page_range_requires_en_dash(self):
        self.docs.bib(GOOD_ENTRY.replace("10--20", "10-20") + OTHER_ENTRY)
        self.assertInvalid("use an en dash")

    def test_malformed_entry(self):
        self.docs.bib(GOOD_ENTRY.replace("Smith, A. and Jones, B.},", "Smith, A. and Jones, B.,"))
        self.assertInvalid("references.bib")

    def test_generated_appendix_must_not_cite(self):
        self.docs.write("cat/catalog.tex", "% generated\nEntry~\\cite{doe_2010}.\n")
        self.docs.write_manifest()
        self.assertInvalid("generated file cat/catalog.tex contains citations")

    def test_edited_generated_appendix_is_detected(self):
        self.docs.write("cat/catalog.tex", "% generated\nEdited by hand.\n")
        self.assertInvalid("does not match its recorded checksum")


class BuildChecks(BibliographyTestCase):
    def write_build(self, log="", blg="Database file #1: references.bib\n", bbl=None):
        if bbl is None:
            bbl = ("\\begin{thebibliography}{2}\n\\bibitem[Smith and Jones(2001)]{smith_jones_2001}\nA.\n"
                   "\\bibitem[Doe(2010)]{doe_2010}\nB.\n\\end{thebibliography}\n")
        for name, text in (("main.log", log), ("main.blg", blg), ("main.bbl", bbl)):
            self.docs.write(name, text)
        return ("--log", str(self.docs.root / "main.log"), "--blg", str(self.docs.root / "main.blg"),
                "--bbl", str(self.docs.root / "main.bbl"))

    def test_clean_build(self):
        self.assertValid(*self.write_build())

    def test_natbib_labels_with_braces(self):
        bbl = ("\\bibitem[Mod{\\'e}er et~al.(2001)Smith, Mod{\\'e}er, and\n  Jones]{smith_jones_2001}\nA.\n"
               "\\bibitem[Doe(2010)]{doe_2010}\n")
        self.assertEqual(vb.bibitem_keys(bbl), {"smith_jones_2001", "doe_2010"})

    def test_undefined_citation_in_log(self):
        args = self.write_build(log="LaTeX Warning: Citation `doe_2010' on page 3 undefined on input line 5.\n")
        self.assertInvalid("undefined citation doe_2010", args=args)

    def test_bibtex_warning(self):
        args = self.write_build(blg="Database file #1: references.bib\nWarning--empty journal in doe_2010\n")
        self.assertInvalid("Warning--empty journal in doe_2010", args=args)

    def test_bibtex_did_not_read_database(self):
        args = self.write_build(blg="The style file: unsrtnat.bst\n")
        self.assertInvalid("BibTeX did not read references.bib", args=args)

    def test_stale_compiled_bibliography(self):
        args = self.write_build(bbl="\\bibitem[Doe(2010)]{doe_2010}\n")
        self.assertInvalid("cited key smith_jones_2001 is not in the compiled bibliography", args=args)

    def test_missing_build_files(self):
        root = self.docs.root
        code, output = run(root, "--log", str(root / "absent.log"), "--blg", str(root / "absent.blg"))
        self.assertEqual(code, 1)
        self.assertIn("LaTeX log", output)
        self.assertIn("BibTeX log", output)


class RepositoryBibliography(unittest.TestCase):
    """The committed bibliography of this repository."""

    def test_repository_bibliography_is_consistent(self):
        code, output = run(ROOT)
        self.assertEqual(code, 0, output)

    def test_every_entry_has_a_doi_and_verification(self):
        entries = vb.parse_bib((ROOT / "references.bib").read_text(encoding="ascii"))
        self.assertTrue(entries)
        for entry in entries:
            self.assertIn("doi", entry["fields"], entry["key"])
            self.assertRegex(entry["fields"]["verification"], vb.VERIFICATION_RE)

    def test_bibliography_is_registered_as_authored_content(self):
        manifest = json.loads((ROOT / dp.MANIFEST_FILE).read_text())
        self.assertEqual(manifest["manual_content"]["bibliography"], ["references.bib"])
        sources = {r["path"] for repo in manifest["source_repositories"] for rev in repo["revisions"]
                   for r in rev["resources"]}
        self.assertNotIn("references.bib", sources)


if __name__ == "__main__":
    unittest.main()
