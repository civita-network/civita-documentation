"""Regression tests for the A-10 archival of the inactive legacy material of main.tex.

The material that followed the first (active) \\end{document} of main.tex is
preserved byte for byte in archive/legacy-main-tex-inactive-material/. These
tests check that main.tex ends at its single \\end{document}, that the archived
file matches its extraction record, and, when the source commit is available
in the local Git history, that the retained and archived parts reproduce the
original main.tex exactly. They also check the figures that were referenced
only by the archived text and were moved into the archive (decision D-5).
"""

import hashlib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "archive" / "legacy-main-tex-inactive-material"
RECORD = ARCHIVE / "archive_record.json"
END_DOCUMENT = rb"\end{document}"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_main_tex(commit: str):
    """main.tex at the source commit, or None when the commit is not available."""
    try:
        result = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:main.tex"],
                                capture_output=True, check=False)
    except FileNotFoundError:
        return None
    return result.stdout if result.returncode == 0 else None


class LegacyArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))
        cls.archived = (ROOT / cls.record["archived"]["path"]).read_bytes()
        cls.main = (ROOT / "main.tex").read_bytes()

    def test_main_tex_ends_at_its_only_end_document(self):
        self.assertEqual(self.main.count(END_DOCUMENT), 1)
        self.assertTrue(self.main.endswith(END_DOCUMENT + b"\n"),
                        "main.tex must end with \\end{document} and a newline")

    def test_archived_file_matches_its_record(self):
        archived = self.record["archived"]
        self.assertEqual(len(self.archived), archived["bytes"])
        self.assertEqual(self.archived.count(b"\n"), archived["line_count"])
        self.assertEqual(archived["line_count"], archived["lines"][1] - archived["lines"][0] + 1)
        self.assertEqual(sha256(self.archived), archived["sha256"])

    def test_record_is_consistent(self):
        record = self.record
        self.assertEqual(record["retained"]["bytes"] + record["archived"]["bytes"], record["source_bytes"])
        self.assertEqual(record["boundary"]["byte_offset"], record["retained"]["bytes"])
        self.assertEqual(record["retained"]["lines"], [1, record["boundary"]["end_document_line"]])
        self.assertEqual(record["archived"]["lines"], [record["boundary"]["end_document_line"] + 1,
                                                       record["source_lines"]])

    def test_archive_reproduces_the_original_main_tex(self):
        original = source_main_tex(self.record["source_commit"])
        if original is None:
            self.skipTest("source commit not available in this checkout (shallow clone)")
        offset = self.record["boundary"]["byte_offset"]
        self.assertEqual(sha256(original), self.record["source_sha256"])
        self.assertEqual(len(original), self.record["source_bytes"])
        self.assertEqual(original.count(b"\n"), self.record["source_lines"])
        retained, archived = original[:offset], original[offset:]
        self.assertTrue(retained.endswith(END_DOCUMENT + b"\n"))
        self.assertEqual(retained.count(END_DOCUMENT), 1, "the boundary is the first \\end{document}")
        self.assertEqual(sha256(retained), self.record["retained"]["sha256"])
        self.assertEqual(archived, self.archived)

    def test_archive_is_marked_non_authoritative_and_not_included(self):
        readme = (ARCHIVE / "README.md").read_text(encoding="utf-8")
        self.assertIn("Obsolete, inactive historical source. Not authoritative.", readme)
        self.assertIn(self.record["archived"]["sha256"], readme)
        self.assertIn(self.record["source_commit"], readme)
        for path in [ROOT / "main.tex", ROOT / "reinforcement_catalog.tex", *ROOT.glob("Part-*.tex"),
                     *ROOT.glob("Appendix-*.tex")]:
            self.assertNotIn("legacy-main-tex-inactive-material", path.read_text(encoding="utf-8"), path.name)


class ArchivedLegacyFigureTests(unittest.TestCase):
    """A-10 decision D-5: figures used only by the archived text are archived byte for byte."""

    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))
        cls.figures = cls.record["archived_figures"]
        cls.files = cls.figures["files"]

    def test_record_lists_the_approved_figures(self):
        self.assertEqual(sorted(entry["original_path"] for entry in self.files), [
            "figs/reinforcements/external_reinforcement.png",
            "figs/supports/pad_support.png",
            "figs/tests/3pbt.png",
            "figs/tests/4pbt.png",
            "figs/tests/axial_test.png",
        ])
        for entry in self.files:
            self.assertEqual(entry["archived_path"],
                             ARCHIVE.relative_to(ROOT).as_posix() + "/" + entry["original_path"],
                             "the original relative directory hierarchy is preserved")
            self.assertEqual(entry["source_commit"], self.figures["source_commit"])
            self.assertTrue(entry["dependency_verification"].startswith("No active dependency"))

    def test_archived_figures_exist_and_match_their_checksums(self):
        for entry in self.files:
            path = ROOT / entry["archived_path"]
            self.assertTrue(path.is_file(), entry["archived_path"])
            data = path.read_bytes()
            self.assertEqual(len(data), entry["bytes"], entry["archived_path"])
            self.assertEqual(sha256(data), entry["sha256"], entry["archived_path"])
            self.assertFalse((ROOT / entry["original_path"]).exists(),
                             f"{entry['original_path']} must exist only in the archive")

    def test_archived_figures_reproduce_the_original_files(self):
        for entry in self.files:
            try:
                result = subprocess.run(
                    ["git", "-C", str(ROOT), "show", f"{entry['source_commit']}:{entry['original_path']}"],
                    capture_output=True, check=False)
            except FileNotFoundError:
                self.skipTest("git not available")
            if result.returncode != 0:
                self.skipTest("source commit not available in this checkout (shallow clone)")
            self.assertEqual(result.stdout, (ROOT / entry["archived_path"]).read_bytes(), entry["original_path"])
            blob = subprocess.run(["git", "-C", str(ROOT), "hash-object", str(ROOT / entry["archived_path"])],
                                  capture_output=True, check=True, text=True).stdout.strip()
            self.assertEqual(blob, entry["git_blob"], entry["original_path"])

    def test_no_active_source_references_an_archived_figure(self):
        names = [Path(entry["original_path"]).name for entry in self.files]
        for path in sorted(ROOT.rglob("*.tex")):
            relative = path.relative_to(ROOT).as_posix()
            if relative.startswith("archive/"):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for name in names:
                self.assertNotIn(name, text, f"{relative} references the archived figure {name}")

    def test_readme_records_each_archived_figure(self):
        readme = (ARCHIVE / "README.md").read_text(encoding="utf-8")
        for entry in self.files:
            self.assertIn(entry["original_path"], readme)
            self.assertIn(entry["sha256"], readme)


if __name__ == "__main__":
    unittest.main()
