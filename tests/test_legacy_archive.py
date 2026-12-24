"""Regression tests for the A-10 archival of the inactive legacy material of main.tex.

The material that followed the first (active) \\end{document} of main.tex is
preserved byte for byte in archive/legacy-main-tex-inactive-material/. These
tests check that main.tex ends at its single \\end{document}, that the archived
file matches its extraction record, and, when the source commit is available
in the local Git history, that the retained and archived parts reproduce the
original main.tex exactly. They also check the figures that were referenced
only by the archived text and were moved into the archive (decisions D-5 and
D-5.1), and the historical parametrization assets moved from the legacy
subfolders of parametrization-libraries/ (decision D-5.2), including their
byte-identical copies of the D-5 and D-5.1 figures, and the historical
PowerPoint source of the database hierarchy figure moved from the repository
root (decision D-8), while the active, programmatically generated hierarchy
figure and its generation infrastructure remain in place.
"""

import hashlib
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "archive" / "legacy-main-tex-inactive-material"
RECORD = ARCHIVE / "archive_record.json"
END_DOCUMENT = rb"\end{document}"
THIS_TEST = Path(__file__).resolve().relative_to(ROOT).as_posix()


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


D5_FIGURES = [
    "figs/reinforcements/external_reinforcement.png",
    "figs/supports/pad_support.png",
    "figs/tests/3pbt.png",
    "figs/tests/4pbt.png",
    "figs/tests/axial_test.png",
]
D5_1_FIGURES = [
    "figs/reinforcements/longitudinal.png",
    "figs/reinforcements/stirrups.png",
    "figs/supports/roller_support.png",
]
D5_2_ASSETS = ["parametrization-libraries/" + path for path in [
    "devices_and_supports_parametrization/devices_and_supports_parametrization_library.pptx",
    "devices_and_supports_parametrization/pad_support.png",
    "devices_and_supports_parametrization/roller_support.png",
    "geometry_parametrization/cube.png",
    "geometry_parametrization/cylinder.png",
    "geometry_parametrization/dogbone.png",
    "geometry_parametrization/ell_shape.png",
    "geometry_parametrization/notched_cylinder.png",
    "geometry_parametrization/notched_prism.png",
    "geometry_parametrization/prism.png",
    "reinforcement_parametrization/external_reinforcement.png",
    "reinforcement_parametrization/longitudinal.png",
    "reinforcement_parametrization/stirrups.png",
    "reinforcement_parametrization/reinforcement_parametrization_library.pptx",
    "tests_parametrization/3pbt.png",
    "tests_parametrization/4pbt.png",
    "tests_parametrization/axial_test.png",
    "tests_parametrization/tests_parametrization_library.pptx",
]]
# D-5.2 copies that are byte-identical to a figure archived under D-5 or D-5.1.
D5_2_DUPLICATES = {
    "parametrization-libraries/devices_and_supports_parametrization/pad_support.png": "figs/supports/pad_support.png",
    "parametrization-libraries/devices_and_supports_parametrization/roller_support.png": "figs/supports/roller_support.png",
    "parametrization-libraries/reinforcement_parametrization/external_reinforcement.png":
        "figs/reinforcements/external_reinforcement.png",
    "parametrization-libraries/reinforcement_parametrization/longitudinal.png": "figs/reinforcements/longitudinal.png",
    "parametrization-libraries/reinforcement_parametrization/stirrups.png": "figs/reinforcements/stirrups.png",
    "parametrization-libraries/tests_parametrization/3pbt.png": "figs/tests/3pbt.png",
    "parametrization-libraries/tests_parametrization/4pbt.png": "figs/tests/4pbt.png",
    "parametrization-libraries/tests_parametrization/axial_test.png": "figs/tests/axial_test.png",
}
D8_ASSETS = ["database_hierarchy.pptx"]
D8_SOURCE_COMMIT = "9e73990d481218fc8a5b2a302b2e49ad4eabf36e"
ACTIVE_LIBRARIES = ROOT / "parametrization-libraries"
# Canonical SHA-256 (sorted keys, compact separators) of the records that
# preceded D-8: the 26 D-5, D-5.1 and D-5.2 file entries and their two
# extensions, and of the archived LaTeX. D-8 only appends to the record.
PRE_D8_FILES_DIGEST = "5713293aecbc8bff6d579f75f9f10a088d642003b0c54e5f88907e27bd1788b9"
PRE_D8_EXTENSIONS_DIGEST = "338f24f281aaf051e9d7a5e0dec6bdfc16f91e0bd279611bb600cd5f853bd901"
ARCHIVED_LATEX_SHA256 = "d85377530a5d256ddddccde556d6385f77aa7f1771226c42426ed9fc6824982a"


def canonical_digest(value) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode())


class ArchivedLegacyFigureTests(unittest.TestCase):
    """A-10 decisions D-5, D-5.1 and D-5.2: legacy figures and figure sources are archived byte for byte."""

    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))
        cls.figures = cls.record["archived_figures"]
        cls.files = cls.figures["files"]
        cls.extensions = {extension["decision"].split(",")[0]: extension
                          for extension in cls.figures.get("extensions", [])}

    def expected_source_commit(self, entry):
        decision = entry.get("decision", "A-10 D-5")
        if decision == "A-10 D-5":
            return self.figures["source_commit"]
        return self.extensions[decision]["source_commit"]

    def test_record_lists_the_approved_figures(self):
        self.assertEqual(sorted(entry["original_path"] for entry in self.files),
                         sorted(D5_FIGURES + D5_1_FIGURES + D5_2_ASSETS + D8_ASSETS))
        self.assertEqual(len(self.files), 27, "five figures under D-5, three under D-5.1, 18 assets under D-5.2 "
                                              "and one under D-8")
        for entry in self.files:
            self.assertEqual(entry["archived_path"],
                             ARCHIVE.relative_to(ROOT).as_posix() + "/" + entry["original_path"],
                             "the original relative directory hierarchy is preserved")
            self.assertEqual(entry["source_commit"], self.expected_source_commit(entry))
            self.assertTrue(entry["dependency_verification"].startswith("No active dependency"))

    def test_d5_1_extension_is_recorded(self):
        extension = self.extensions["A-10 D-5.1"]
        self.assertEqual(extension["original_paths"], D5_1_FIGURES)
        self.assertRegex(extension["source_commit"], r"^[0-9a-f]{40}$")
        d5_1 = [entry for entry in self.files if entry.get("decision") == "A-10 D-5.1"]
        self.assertEqual(sorted(entry["original_path"] for entry in d5_1), D5_1_FIGURES)
        for entry in d5_1:
            self.assertEqual(entry["archival_date"], extension["archival_date"])
        # The five D-5 entries keep their original record.
        d5 = [entry for entry in self.files if "decision" not in entry]
        self.assertEqual(sorted(entry["original_path"] for entry in d5), D5_FIGURES)

    def test_d5_2_extension_is_recorded(self):
        extension = self.extensions["A-10 D-5.2"]
        self.assertEqual(extension["original_paths"], D5_2_ASSETS)
        self.assertRegex(extension["source_commit"], r"^[0-9a-f]{40}$")
        d5_2 = [entry for entry in self.files if entry.get("decision") == "A-10 D-5.2"]
        self.assertEqual([entry["original_path"] for entry in d5_2], D5_2_ASSETS)
        self.assertEqual(sum(entry["original_path"].endswith(".png") for entry in d5_2), 15)
        self.assertEqual(sum(entry["original_path"].endswith(".pptx") for entry in d5_2), 3)
        for entry in d5_2:
            self.assertEqual(entry["archival_date"], extension["archival_date"])
            self.assertEqual(entry["asset_type"], "PowerPoint figure source"
                             if entry["original_path"].endswith(".pptx") else "PNG figure")
        # The eight D-5 and D-5.1 entries keep their original record.
        earlier = [entry for entry in self.files if entry.get("decision", "A-10 D-5") in ("A-10 D-5", "A-10 D-5.1")]
        self.assertEqual(sorted(entry["original_path"] for entry in earlier), sorted(D5_FIGURES + D5_1_FIGURES))
        for entry in earlier:
            self.assertNotIn("duplicate_of", entry)
            self.assertNotIn("asset_type", entry)

    def test_d8_extension_is_recorded(self):
        extension = self.extensions["A-10 D-8"]
        self.assertEqual(extension["original_paths"], D8_ASSETS)
        self.assertEqual(extension["source_commit"], D8_SOURCE_COMMIT)
        self.assertEqual(extension["archival_date"], "2026-12-24")
        d8 = [entry for entry in self.files if entry.get("decision") == "A-10 D-8"]
        self.assertEqual([entry["original_path"] for entry in d8], D8_ASSETS)
        entry = d8[0]
        self.assertEqual(entry["archived_path"], "archive/legacy-main-tex-inactive-material/database_hierarchy.pptx")
        self.assertEqual(entry["asset_type"], "PowerPoint figure source")
        self.assertEqual(entry["source_commit"], D8_SOURCE_COMMIT)
        self.assertEqual(entry["added_in_commit"], "be1a9f308d43ef897f13663892b2c70b0f1e3815")
        self.assertEqual(entry["git_blob"], "5b5bc5c39da1cb08f0d1792ae3257cd80edf08d8")
        self.assertEqual(entry["bytes"], 814332)
        self.assertEqual(entry["sha256"], "765e09df48460459d54fbf0ffb8f2760fe374b7381ff1755ccd315f58ca0e812")
        self.assertEqual(entry["archival_date"], extension["archival_date"])
        self.assertNotIn("duplicate_of", entry)
        self.assertIn("figs/build_database_hierarchy.py", entry["historical_purpose"])
        self.assertIn("non-authoritative", entry["historical_purpose"])
        # D-8 is appended last; the archived file keeps its original name.
        self.assertIs(self.files[-1], entry)
        self.assertEqual(self.figures["extensions"][-1], extension)
        self.assertEqual(Path(entry["archived_path"]).name, Path(entry["original_path"]).name)

    def test_earlier_archival_records_are_unchanged_by_d8(self):
        self.assertEqual(canonical_digest(self.files[:26]), PRE_D8_FILES_DIGEST)
        self.assertEqual(canonical_digest(self.figures["extensions"][:2]), PRE_D8_EXTENSIONS_DIGEST)
        self.assertEqual([entry["original_path"] for entry in self.files[:26]],
                         D5_FIGURES + D5_1_FIGURES + D5_2_ASSETS)
        archived_latex = ROOT / self.record["archived"]["path"]
        self.assertEqual(sha256(archived_latex.read_bytes()), ARCHIVED_LATEX_SHA256)
        self.assertEqual(self.record["archived"]["sha256"], ARCHIVED_LATEX_SHA256)

    def test_d8_original_location_is_no_longer_tracked(self):
        self.assertFalse((ROOT / "database_hierarchy.pptx").exists())
        result = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--", "*.pptx"],
                                capture_output=True, check=False, text=True)
        if result.returncode != 0:
            self.skipTest("git not available")
        tracked = sorted(result.stdout.split())
        self.assertEqual(tracked, sorted(entry["archived_path"] for entry in self.files
                                         if entry["original_path"].endswith(".pptx")),
                         "every tracked PowerPoint file is an archived historical asset")

    def test_duplicate_relationships_are_consistent(self):
        by_original = {entry["original_path"]: entry for entry in self.files}
        recorded = {entry["original_path"]: entry["duplicate_of"] for entry in self.files if "duplicate_of" in entry}
        prefix = ARCHIVE.relative_to(ROOT).as_posix() + "/"
        self.assertEqual(recorded, {copy: prefix + original for copy, original in D5_2_DUPLICATES.items()})
        for copy, original in D5_2_DUPLICATES.items():
            copy_entry, original_entry = by_original[copy], by_original[original]
            for field in ("git_blob", "bytes", "sha256"):
                self.assertEqual(copy_entry[field], original_entry[field], f"{copy}: {field}")
            self.assertEqual((ROOT / copy_entry["archived_path"]).read_bytes(),
                             (ROOT / original_entry["archived_path"]).read_bytes(), copy)
            self.assertIn(original_entry["archived_path"], copy_entry["dependency_verification"])
        # No other two archived assets share content.
        unique = {entry["sha256"] for entry in self.files}
        self.assertEqual(len(unique), len(self.files) - len(D5_2_DUPLICATES))

    def test_archive_holds_exactly_the_recorded_assets(self):
        assets = sorted(path.relative_to(ROOT).as_posix() for path in ARCHIVE.rglob("*")
                        if path.is_file() and path.suffix in (".png", ".pptx"))
        self.assertEqual(assets, sorted(entry["archived_path"] for entry in self.files))
        self.assertEqual(len(assets), 27, "27 visual and figure-source assets")
        self.assertEqual(sum(path.endswith(".png") for path in assets), 23)
        self.assertEqual(sum(path.endswith(".pptx") for path in assets), 4)

    def test_active_parametrization_libraries_hold_only_the_navigation_readme(self):
        self.assertEqual(sorted(path.relative_to(ACTIVE_LIBRARIES).as_posix()
                                for path in ACTIVE_LIBRARIES.rglob("*") if path.is_file()), ["README.md"])
        result = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--", "parametrization-libraries"],
                                capture_output=True, check=False, text=True)
        if result.returncode == 0:
            self.assertEqual(result.stdout.split(), ["parametrization-libraries/README.md"])
        readme = (ACTIVE_LIBRARIES / "README.md").read_text(encoding="utf-8")
        self.assertIn("This folder is a navigation page.", readme)
        for library in ("libraries/geometry/geometry_library.json", "libraries/reinforcements/reinforcement_library.json"):
            self.assertIn(f"https://github.com/civita-network/civita-schema/blob/main/{library}", readme)
        links = re.findall(r"\]\((?!https?://)([^)#]+)\)", readme)
        self.assertTrue(links)
        for link in links:
            self.assertTrue((ACTIVE_LIBRARIES / link).resolve().exists(), f"broken navigation link {link}")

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

    def test_no_active_file_references_an_archived_figure_path(self):
        result = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=False)
        if result.returncode != 0:
            self.skipTest("git not available")
        paths = [entry["original_path"] for entry in self.files]
        archived_paths = sorted((entry["archived_path"] for entry in self.files), key=len, reverse=True)
        for relative in result.stdout.decode("utf-8").split("\0"):
            # The archive, the audit records and this test name the original paths by design.
            if not relative or relative.startswith(("archive/", "audits/")) or relative == THIS_TEST:
                continue
            path = ROOT / relative
            if not path.is_file():
                continue
            data = path.read_bytes()
            if b"\0" in data:
                continue  # binary file
            text = data.decode("utf-8", errors="replace")
            # A link to the archived location is not a reference to the original path.
            for archived in archived_paths:
                text = text.replace(archived, "")
            for original in paths:
                self.assertNotIn(original, text, f"{relative} references the archived figure {original}")

    def test_readme_records_each_archived_figure(self):
        readme = (ARCHIVE / "README.md").read_text(encoding="utf-8")
        for entry in self.files:
            self.assertIn(entry["original_path"], readme)
            self.assertIn(entry["sha256"], readme)


HIERARCHY_FIGURE_ID = "database-hierarchy"


class ActiveHierarchyFigureTests(unittest.TestCase):
    """D-8 archived only the historical PowerPoint source; the generated hierarchy figure stays active."""

    @classmethod
    def setUpClass(cls):
        declarations = json.loads((ROOT / "provenance" / "declarations.json").read_text(encoding="utf-8"))
        manifest = json.loads((ROOT / "documentation_provenance.json").read_text(encoding="utf-8"))
        cls.declared = next(f for f in declarations["figures"] if f["id"] == HIERARCHY_FIGURE_ID)
        cls.recorded = next(f for f in manifest["figures"] if f["id"] == HIERARCHY_FIGURE_ID)

    def recorded_files(self):
        record = self.recorded
        files = [(record["path"], record["sha256"]), (record["generator"]["path"], record["generator"]["sha256"]),
                 (record["generated_source"]["path"], record["generated_source"]["sha256"])]
        files += [(item["path"], item["sha256"]) for item in record["supporting_sources"] + record["derived_files"]]
        return files

    def test_figure_is_generated_from_the_authoritative_json(self):
        declared = self.declared
        self.assertEqual(declared["path"], "figs/database_hierarchy.pdf")
        self.assertEqual(declared["generator"], "figs/build_database_hierarchy.py")
        self.assertEqual(declared["generated_source"], "figs/database_hierarchy.tex")
        self.assertEqual(declared["source"]["path"], "database_hierarchy.json")
        self.assertEqual(self.recorded["category"], "generated")
        self.assertEqual(self.recorded["source"]["repository"],
                         "https://github.com/civita-network/civita-experimental-database-schema")

    def test_generation_infrastructure_is_present_and_matches_the_provenance_record(self):
        paths = [path for path, _ in self.recorded_files()]
        self.assertEqual(sorted(paths), sorted(["figs/database_hierarchy.pdf", "figs/build_database_hierarchy.py",
                                                "figs/database_hierarchy.tex", "figs/database_hierarchy_icons.tex",
                                                "figs/database_hierarchy.png", "figs/database_hierarchy.svg"]))
        result = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--", *paths],
                                capture_output=True, check=False, text=True)
        if result.returncode == 0:
            self.assertEqual(sorted(result.stdout.split()), sorted(paths))
        for path, checksum in self.recorded_files():
            data = (ROOT / path).read_bytes()
            self.assertEqual(sha256(data), checksum, path)
            self.assertNotIn(b".pptx", data, f"{path} must not depend on the archived PowerPoint source")

    def test_manual_includes_the_generated_figure(self):
        for document in self.recorded["used_in"]:
            text = (ROOT / document).read_text(encoding="utf-8")
            self.assertIn("figs/database_hierarchy", text, document)
            self.assertNotIn(".pptx", text, document)


if __name__ == "__main__":
    unittest.main()
