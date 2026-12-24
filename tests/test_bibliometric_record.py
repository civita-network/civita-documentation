"""Integrity and consistency checks of the archived OpenAlex search record.

The record in bibliometrics/ is author-supplied and preserved byte for byte
(A-06, R-4 and R-5). These tests check that it is unchanged, internally
consistent, and that the figure and counts used in Part I, Section 1.1 come
from it. They do not assess search precision or recall.
"""
import csv
import hashlib
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "bibliometrics"
PACKAGE = RECORD / "concrete_modeling_search_record"
ARCHIVE = RECORD / "concrete_modeling_search_record.zip"
ARCHIVE_SHA256 = "3d98868c1b768373b1a311269858c12e98ecadf879deb48ad9707d7510d1f3ec"
FIGURE = "bibliometrics/concrete_modeling_search_record/plots/concrete_modeling_publications_per_year.png"
LABEL = "fig:openalex-concrete-modeling"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_counts():
    with open(PACKAGE / "concrete_modeling_counts.csv", newline="", encoding="ascii") as handle:
        rows = list(csv.DictReader(handle))
    return {int(r["year"]): (int(r["modeling_papers"]), int(r["all_concrete_papers"]), float(r["share_pct"]))
            for r in rows}, rows


class ArchivedRecordIntegrity(unittest.TestCase):
    def test_archive_checksum(self):
        self.assertEqual(sha256(ARCHIVE.read_bytes()), ARCHIVE_SHA256)

    def test_package_checksums(self):
        lines = (PACKAGE / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
        listed = {}
        for line in filter(None, lines):
            digest, name = line.split(None, 1)
            listed[name.strip()] = digest
        self.assertEqual(len(listed), 9)
        for name, digest in listed.items():
            with self.subTest(file=name):
                self.assertEqual(sha256((PACKAGE / name).read_bytes()), digest)
        on_disk = {p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*") if p.is_file()}
        self.assertEqual(on_disk, set(listed) | {"SHA256SUMS.txt"})

    def test_extracted_files_match_archive(self):
        with zipfile.ZipFile(ARCHIVE) as archive:
            members = {i.filename: archive.read(i) for i in archive.infolist() if not i.is_dir()}
        prefix = "concrete_modeling_search_record/"
        self.assertTrue(all(name.startswith(prefix) for name in members))
        on_disk = {p.relative_to(PACKAGE).as_posix(): p.read_bytes() for p in PACKAGE.rglob("*") if p.is_file()}
        self.assertEqual({name[len(prefix):]: data for name, data in members.items()}, on_disk)


class ArchivedCountsConsistency(unittest.TestCase):
    def setUp(self):
        self.counts, self.rows = read_counts()

    def test_years_are_complete(self):
        self.assertEqual([int(r["year"]) for r in self.rows], list(range(1990, 2026)))

    def test_share_is_recomputed_from_raw_counts(self):
        for year, (modeling, total, share) in self.counts.items():
            with self.subTest(year=year):
                self.assertAlmostEqual(share, 100 * modeling / total, places=9)

    def test_totals_reported_in_the_package_readme(self):
        modeling = {y: v[0] for y, v in self.counts.items()}
        self.assertEqual(sum(modeling.values()), 65568)
        self.assertEqual(sum(v[1] for v in self.counts.values()), 763029)
        self.assertEqual((modeling[1990], modeling[2025]), (164, 6759))
        self.assertEqual(sum(v for y, v in modeling.items() if y >= 2016), 39245)
        increments = {y: modeling[y] - modeling[y - 1] for y in range(1991, 2026)}
        self.assertEqual(sum(increments.values()), modeling[2025] - modeling[1990])
        self.assertEqual(sorted(increments.items(), key=lambda kv: -kv[1])[:3],
                         [(2025, 1167), (2024, 861), (2021, 673)])
        self.assertEqual({y: d for y, d in increments.items() if d < 0},
                         {2009: -9, 2012: -46, 2014: -91, 2015: -302, 2016: -56})


class ManuscriptUsesTheRecord(unittest.TestCase):
    def setUp(self):
        self.part_i = (ROOT / "Part-I.tex").read_text(encoding="utf-8")
        self.counts, _ = read_counts()

    def test_figure_is_the_archived_absolute_count_figure(self):
        self.assertIn(r"\includegraphics[width=\linewidth]{./" + FIGURE + "}", self.part_i)
        self.assertIn(r"\label{" + LABEL + "}", self.part_i)
        self.assertIn(r"\ref{" + LABEL + "}", self.part_i)
        self.assertNotIn("scopus", self.part_i.lower())

    def test_caption_states_the_provenance(self):
        caption = re.search(r"\\caption\{(Annual publications on computational[^}]*)\}", self.part_i)
        self.assertIsNotNone(caption)
        for phrase in ("OpenAlex", "title-and-abstract keyword search", "articles and reviews",
                       "conference papers", "December 10, 2026"):
            self.assertIn(phrase, caption.group(1))

    def test_quoted_counts_match_the_csv(self):
        modeling = {y: v[0] for y, v in self.counts.items()}
        share_2016_2025 = 100 * sum(v for y, v in modeling.items() if y >= 2016) / sum(modeling.values())
        quoted = [
            f"{modeling[1990]:,} in 1990",
            f"{modeling[2000]:,} in 2000",
            f"{modeling[2010]:,} in 2010",
            f"{modeling[2025]:,} in 2025",
            f"total of {sum(modeling.values()):,} publications between 1990 and 2025",
            f"about {round(share_2016_2025, -1):.0f}\\% of which appeared between 2016 and 2025",
        ]
        for phrase in quoted:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.part_i)


if __name__ == "__main__":
    unittest.main()
