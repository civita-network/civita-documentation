#!/usr/bin/env python3
"""Check the extractable text of the compiled CIVITA documentation (A-07.01).

Machine-readable identifiers printed in the PDF, such as field names, file
names and vocabulary terms, must be recoverable by copying or searching the
text. With the former OT1 typewriter fonts, underscores were extracted as
spaces and identifiers such as source_id could not be found. This check
extracts the text of the compiled PDF with pdftotext (Poppler) and requires:

* every identifier of REQUIRED_IDENTIFIERS to occur at least once, intact;
* no identifier of FORBIDDEN_FORMS to occur in its broken form, with spaces
  in place of underscores (the forms listed are not used in the prose);
* no Computer Modern typewriter font (CMTT, OT1 encoding) to be embedded.

The required identifiers depend on the document: REQUIRED_IDENTIFIERS for the
manual (main.pdf) and CATALOG_IDENTIFIERS for the separately compiled
Reinforcement Library Catalog (reinforcement_catalog.pdf).

Usage: python3 scripts/check_pdf_text.py [main.pdf | reinforcement_catalog.pdf]
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Identifiers that the documentation prints in typewriter type. Each must be
# found intact in the extracted text.
REQUIRED_IDENTIFIERS = (
    "source_id",
    "literature_sources",
    "longitudinal_bar_layer",
    "GLOB-REINF0001",
    "database_hierarchy.json",
    "geometry_library.json",
    "bs_4449_2005_a2_2009",
    "many_to_one",
    "bar_nominal_diameter",
    "geometry_type_version",
    "x-civita-vocabulary",
    "additionalProperties",
    "GLOB-GEO0001",
    "^SRC[0-9]{4}$",
    "BCK0001-1",
    "benchmarks/BCK0001/BCK0001-1.json",
    "volume_based_strain",
    "mean_normal_strain",
)

# Identifiers that the Reinforcement Library Catalog prints in typewriter type.
CATALOG_IDENTIFIERS = (
    "longitudinal_bar_layer",
    "stirrup_set",
    "crosstie_set",
    "GLOB-REINF0001",
    "GLOB-REINF0003",
    "start_x",
    "bar_nominal_diameter",
    "unbonded_segments",
    "hook_tail_length",
    "closed_rectangular",
    "reinforcement_nominal_volume",
    "reinforcement_library.schema.json",
    "libraries/reinforcements/bar_designations.json",
    "validateReinforcementInstance",
)

IDENTIFIERS_BY_DOCUMENT = {"reinforcement_catalog.pdf": CATALOG_IDENTIFIERS}


def identifiers_for(pdf: Path) -> tuple[str, ...]:
    return IDENTIFIERS_BY_DOCUMENT.get(Path(pdf).name, REQUIRED_IDENTIFIERS)


# Broken forms that occur only when underscores are not extracted.
FORBIDDEN_FORMS = (
    "many to one",
    "start x",
    "database hierarchy.json",
    "geometry library.json",
    "bs 4449 2005 a2 2009",
    "volume based strain",
)

# Embedded font names of the Computer Modern typewriter fonts in OT1 encoding.
FORBIDDEN_FONT = re.compile(r"(?:^|\+)CMI?TT\d+\b")


def _run(tool: str, *args: str) -> str:
    executable = shutil.which(tool)
    if executable is None:
        raise RuntimeError(f"{tool} (Poppler) is required but was not found")
    result = subprocess.run([executable, *args], check=True, capture_output=True, text=True)
    return result.stdout


def extract_text(pdf: Path) -> str:
    return _run("pdftotext", "-enc", "UTF-8", str(pdf), "-")


def embedded_fonts(pdf: Path) -> list[str]:
    lines = _run("pdffonts", str(pdf)).splitlines()[2:]
    return [line.split()[0] for line in lines if line.strip()]


def check_text(text: str, identifiers: tuple[str, ...] = REQUIRED_IDENTIFIERS) -> list[str]:
    """Return the problems found in the extracted text."""
    problems = []
    for identifier in identifiers:
        if identifier not in text:
            problems.append(f"identifier not extractable intact: {identifier}")
    for broken in FORBIDDEN_FORMS:
        count = text.count(broken)
        if count:
            problems.append(f"broken identifier form found {count} time(s): {broken!r}")
    return problems


def check_fonts(fonts: list[str]) -> list[str]:
    """Return the problems found in the list of embedded font names."""
    return [f"OT1 typewriter font embedded: {name}" for name in fonts if FORBIDDEN_FONT.search(name)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", nargs="?", default=str(ROOT / "main.pdf"), help="compiled PDF (default: main.pdf)")
    args = parser.parse_args(argv)
    pdf = Path(args.pdf)
    if not pdf.is_file():
        print(f"Error: {pdf} not found", file=sys.stderr)
        return 2
    try:
        identifiers = identifiers_for(pdf)
        problems = check_text(extract_text(pdf), identifiers) + check_fonts(embedded_fonts(pdf))
    except (RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    if problems:
        print(f"PDF text check failed for {pdf}:", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        return 1
    print(f"PDF text check passed for {pdf}: {len(identifiers)} identifiers extract intact, "
          f"no broken forms, no OT1 typewriter fonts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
