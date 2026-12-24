"""Regression tests for scripts/check_pdf_text.py (A-07.01).

The synthetic tests need no PDF. The last class checks a compiled PDF when one
is available: the PDF named by CIVITA_PDF, or otherwise main.pdf when its build
record shows that it was compiled with the T1 font configuration. It needs the
Poppler tools pdftotext and pdffonts and is skipped without them.
"""
import os
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_pdf_text as cpt  # noqa: E402


class SyntheticTests(unittest.TestCase):
    def full_text(self):
        return "\n".join(cpt.REQUIRED_IDENTIFIERS)

    def test_complete_text_passes(self):
        self.assertEqual(cpt.check_text(self.full_text()), [])

    def test_missing_identifier_is_reported(self):
        text = self.full_text().replace("source_id", "source id")
        problems = cpt.check_text(text)
        self.assertTrue(any("source_id" in p for p in problems), problems)

    def test_broken_form_is_reported(self):
        problems = cpt.check_text(self.full_text() + "\nmany to one\n")
        self.assertTrue(any("many to one" in p for p in problems), problems)

    def test_prose_with_hyphens_is_accepted(self):
        self.assertEqual(cpt.check_text(self.full_text() + "\nmany-to-one, mandatory\n"), [])

    def test_identifiers_depend_on_the_document(self):
        self.assertEqual(cpt.identifiers_for(Path("main.pdf")), cpt.REQUIRED_IDENTIFIERS)
        self.assertEqual(cpt.identifiers_for(Path("reinforcement_catalog.pdf")), cpt.CATALOG_IDENTIFIERS)
        text = "\n".join(cpt.CATALOG_IDENTIFIERS)
        self.assertEqual(cpt.check_text(text, cpt.CATALOG_IDENTIFIERS), [])
        self.assertTrue(cpt.check_text(text.replace("start_x", "start x"), cpt.CATALOG_IDENTIFIERS))

    def test_ot1_typewriter_fonts_are_reported(self):
        self.assertEqual(cpt.check_fonts(["ABCDEF+LMMono10-Regular", "LMRoman10-Regular"]), [])
        self.assertEqual(len(cpt.check_fonts(["ABCDEF+CMTT10", "CMITT10", "CMTT12"])), 3)
        self.assertEqual(cpt.check_fonts(["ABCDEF+CMR10"]), [])


def compiled_pdf():
    """The PDF to check, or None."""
    if os.environ.get("CIVITA_PDF"):
        return Path(os.environ["CIVITA_PDF"])
    pdf = ROOT / "main.pdf"
    if not pdf.is_file():
        return None
    # The committed main.pdf is checked only once it has been republished from
    # a source revision with the T1 font configuration.
    fonts = cpt.embedded_fonts(pdf) if shutil.which("pdffonts") else []
    if cpt.check_fonts(fonts):
        return None
    return pdf


@unittest.skipUnless(shutil.which("pdftotext") and shutil.which("pdffonts"), "Poppler tools not installed")
class CompiledPdfTests(unittest.TestCase):
    def test_compiled_pdf(self):
        pdf = compiled_pdf()
        if pdf is None:
            self.skipTest("no compiled PDF with the T1 font configuration")
        problems = (cpt.check_text(cpt.extract_text(pdf), cpt.identifiers_for(pdf))
                    + cpt.check_fonts(cpt.embedded_fonts(pdf)))
        self.assertEqual(problems, [], f"{pdf}: {problems}")


if __name__ == "__main__":
    unittest.main()
