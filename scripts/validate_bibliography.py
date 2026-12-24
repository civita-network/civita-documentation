#!/usr/bin/env python3
"""Bibliographic consistency checks for the CIVITA documentation.

The bibliography (references.bib) is an authored source of the manual. It lists
external peer-reviewed literature cited in the narrative chapters; CIVITA
specifications are referenced through the consolidated provenance record and the
generated appendices and catalogs instead. This script checks bibliographic consistency only.
It cannot establish that a cited publication supports the statement where it is
cited: scientific relevance remains a matter of scientific review.

Source checks (no compilation needed):
  * the document names exactly one existing BibTeX database;
  * entries parse, keys are unique, stable and follow the key convention;
  * required fields are present for each entry type, years are plausible, and
    every entry records how its metadata were verified;
  * DOIs are well formed (bare 10.xxxx/... form) and unique;
  * the same publication is not recorded under two keys;
  * the database is ASCII (diacritics use LaTeX escapes) and acronyms in
    titles are protected by braces;
  * every key cited in the active document exists and every entry is cited;
  * the generated appendices contain no citations and still match their
    provenance manifests.

Build checks (--log/--blg/--bbl, after compilation):
  * LaTeX reports no undefined citation or reference;
  * BibTeX reports no warning or error and read the declared database;
  * the compiled bibliography contains every cited key.

Usage:
  python3 scripts/validate_bibliography.py
  python3 scripts/validate_bibliography.py --log main.log --blg main.blg --bbl main.bbl
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import documentation_provenance as dp  # noqa: E402

VERSION = "1"
ENTRY_POINT = "main.tex"
KEY_RE = re.compile(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*_(?:1[5-9]|20)\d{2}[a-z]?")
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s{}\"]+")
VERIFICATION_RE = re.compile(r"(crossref|publisher|doi)(\+(crossref|publisher|doi))*:\d{4}-\d{2}-\d{2}")
CITE_RE = re.compile(r"\\(?:[cC]ite[a-zA-Z]*|nocite)\*?\s*(?:\[[^\]]*\]\s*){0,2}\{([^}]*)\}")
REQUIRED = {
    "article": ["author", "title", "journal", "year", "volume", "pages", "doi"],
    "inproceedings": ["author", "title", "booktitle", "year", "pages", "publisher", "doi"],
    "incollection": ["author", "title", "booktitle", "year", "pages", "publisher", "doi"],
    "book": ["title", "publisher", "year"],
}
COMMON_REQUIRED = ["verification"]


class BibError(Exception):
    pass


# --------------------------------------------------------------------------
# BibTeX parsing (the subset used by the manual: @type{key, field = {...}})
# --------------------------------------------------------------------------

def _read_value(text: str, i: int, context: str) -> tuple[str, int]:
    if text[i] == "{":
        depth, start = 0, i
        while i < len(text):
            if text[i] == "{" and text[i - 1] != "\\":
                depth += 1
            elif text[i] == "}" and text[i - 1] != "\\":
                depth -= 1
                if depth == 0:
                    return text[start + 1:i], i + 1
            i += 1
        raise BibError(f"{context}: unbalanced braces")
    if text[i] == '"':
        end = text.find('"', i + 1)
        if end < 0:
            raise BibError(f"{context}: unterminated quoted value")
        return text[i + 1:end], end + 1
    match = re.compile(r"[A-Za-z0-9]+").match(text, i)
    if not match:
        raise BibError(f"{context}: unexpected value at {text[i:i + 20]!r}")
    return match.group(0), match.end()


def parse_bib(text: str, name: str = "references.bib") -> list[dict]:
    """Return the entries in file order: {'type', 'key', 'fields', 'line'}."""
    entries, i = [], 0
    while True:
        at = text.find("@", i)
        if at < 0:
            return entries
        line = text.count("\n", 0, at) + 1
        match = re.compile(r"@\s*([A-Za-z]+)\s*([{(])").match(text, at)
        if not match:
            raise BibError(f"{name}:{line}: malformed entry header")
        etype = match.group(1).lower()
        i = match.end()
        if etype == "comment":
            _, i = _read_value(text, i - 1, f"{name}:{line}")
            continue
        if etype in ("string", "preamble"):
            raise BibError(f"{name}:{line}: @{etype} is not used in this bibliography")
        key_match = re.compile(r"\s*([^,\s]+)\s*,").match(text, i)
        if not key_match:
            raise BibError(f"{name}:{line}: entry without a citation key")
        key, i = key_match.group(1), key_match.end()
        fields: dict[str, str] = {}
        while True:
            while i < len(text) and text[i] in " \t\r\n,":
                i += 1
            if i >= len(text):
                raise BibError(f"{name}:{line}: entry {key} is not terminated")
            if text[i] in "})":
                i += 1
                break
            field_match = re.compile(r"([A-Za-z][A-Za-z0-9_-]*)\s*=\s*").match(text, i)
            if not field_match:
                raise BibError(f"{name}:{line}: malformed field in entry {key}")
            field = field_match.group(1).lower()
            value, i = _read_value(text, field_match.end(), f"{name}:{line} ({key}.{field})")
            if field in fields:
                raise BibError(f"{name}:{line}: field {field} repeated in entry {key}")
            fields[field] = " ".join(value.split())
        entries.append({"type": etype, "key": key, "fields": fields, "line": line})


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------

def normalized_title(title: str) -> str:
    text = re.sub(r"\\[a-zA-Z]+|[{}\\'`^\"~=.]", "", title)
    text = unicodedata.normalize("NFKD", text)
    return re.sub(r"[^a-z0-9]", "", text.lower())


def unprotected_acronyms(title: str) -> list[str]:
    """Words with two or more capitals, or capitals and digits (3D), that a style would lowercase."""
    found, depth, word = [], 0, ""
    for ch in title + " ":
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch.isalnum():
            if depth == 0:
                word += ch
            continue
        capitals = sum(c.isupper() for c in word)
        if capitals >= 2 or (capitals and any(c.isdigit() for c in word)):
            found.append(word)
        word = ""
    return found


def active_citations(docs_dir: Path) -> dict[str, list[str]]:
    """Cited keys of the compiled document (up to the first \\end{document}), by file."""
    inventory = dp.latex_inventory(docs_dir, ENTRY_POINT)
    cited: dict[str, list[str]] = {}
    for path in inventory["tex"]:
        file = docs_dir / path
        if not file.is_file():
            continue  # the generated provenance text is checked by documentation_provenance.py
        text = dp.strip_comments(file.read_text(encoding="utf-8"))
        if path == ENTRY_POINT:
            match = dp.END_DOCUMENT_RE.search(text)
            text = text[:match.start()] if match else text
        for match in CITE_RE.finditer(text):
            for key in (k.strip() for k in match.group(1).split(",")):
                if key:
                    cited.setdefault(key, [])
                    if path not in cited[key]:
                        cited[key].append(path)
    return cited


def generated_outputs(docs_dir: Path) -> list[str]:
    declarations = dp.load_json(docs_dir / dp.DECLARATIONS_FILE, "provenance declarations")
    outputs = [dp.TEX_FILE]
    for component in declarations["components"]:
        manifest = dp.load_json(docs_dir / component["manifest"], "component manifest")
        outputs += [o["path"] for o in dp.manifest_outputs(manifest, component["id"]) if o["path"].endswith(".tex")]
    return outputs


def check_sources(docs_dir: Path) -> tuple[list[str], list[str], dict]:
    errors, warnings = [], []
    try:
        inventory = dp.latex_inventory(docs_dir, ENTRY_POINT)
    except dp.ProvenanceError as error:
        return [str(error)], warnings, {}
    if len(inventory["bibliography"]) != 1:
        errors.append(f"{ENTRY_POINT} must name exactly one BibTeX database with \\bibliography "
                      f"(found {inventory['bibliography'] or 'none'})")
        return errors, warnings, {}
    bib_path = inventory["bibliography"][0]
    raw = (docs_dir / bib_path).read_bytes()
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        text = raw.decode("utf-8", errors="replace")
        lines = sorted({text.count("\n", 0, m.start()) + 1 for m in re.finditer(r"[^\x00-\x7f]", text)})
        errors.append(f"{bib_path}: non-ASCII characters on lines {lines}; write diacritics as LaTeX escapes "
                      "(for example {\\v{c}})")
    try:
        entries = parse_bib(text, bib_path)
    except BibError as error:
        return errors + [str(error)], warnings, {}

    keys, dois, titles = {}, {}, {}
    for entry in entries:
        key, fields, where = entry["key"], entry["fields"], f"{bib_path}:{entry['line']} ({entry['key']})"
        if key in keys:
            errors.append(f"{where}: duplicate citation key (first defined on line {keys[key]['line']})")
            continue
        keys[key] = entry
        if not KEY_RE.fullmatch(key):
            errors.append(f"{where}: key does not follow the convention lowercase_words_YYYY "
                          "(lowercase letters, digits and underscores, ending with the year)")
        if entry["type"] not in REQUIRED:
            errors.append(f"{where}: unsupported entry type @{entry['type']}")
            continue
        required = REQUIRED[entry["type"]] + COMMON_REQUIRED
        if entry["type"] == "book" and not ("author" in fields or "editor" in fields):
            errors.append(f"{where}: a book needs an author or an editor")
        missing = [f for f in required if not fields.get(f)]
        if missing:
            errors.append(f"{where}: missing required field(s) {', '.join(missing)}")
        year = fields.get("year", "")
        if year and not (re.fullmatch(r"\d{4}", year) and 1800 <= int(year) <= 2100):
            errors.append(f"{where}: implausible year {year!r}")
        if year and KEY_RE.fullmatch(key) and not key.rstrip("abcdefghijklmnopqrstuvwxyz").endswith(year):
            errors.append(f"{where}: the key year does not match the year field {year}")
        if fields.get("verification") and not VERIFICATION_RE.fullmatch(fields["verification"]):
            errors.append(f"{where}: verification must read source:YYYY-MM-DD (crossref, publisher or doi)")
        if "pages" in fields and re.search(r"\d\s*-\s*\d", fields["pages"]) and "--" not in fields["pages"]:
            errors.append(f"{where}: use an en dash (--) in page ranges")
        doi = fields.get("doi")
        if doi:
            if not DOI_RE.fullmatch(doi):
                errors.append(f"{where}: invalid DOI {doi!r}; record the bare form 10.xxxx/suffix")
            else:
                folded = doi.lower()
                if folded in dois:
                    errors.append(f"{where}: DOI {doi} is also recorded by {dois[folded]}")
                dois.setdefault(folded, key)
        if fields.get("title"):
            signature = (normalized_title(fields["title"]), year)
            if signature in titles:
                errors.append(f"{where}: same title and year as {titles[signature]}; the publication is "
                              "recorded twice")
            titles.setdefault(signature, key)
            acronyms = unprotected_acronyms(fields["title"])
            if acronyms:
                errors.append(f"{where}: protect acronyms in the title with braces: {', '.join(acronyms)}")
        if "url" in fields and doi and "doi.org" in fields["url"]:
            warnings.append(f"{where}: the url duplicates the DOI; the style links the DOI already")

    cited = active_citations(docs_dir)
    for key, files in sorted(cited.items()):
        if key not in keys:
            errors.append(f"citation key {key} (cited in {', '.join(files)}) is not defined in {bib_path}")
    for key in keys:
        if key not in cited:
            errors.append(f"{bib_path}: entry {key} is never cited in the active document")

    try:
        generated = generated_outputs(docs_dir)
    except (dp.ProvenanceError, KeyError) as error:
        errors.append(f"cannot list the generated appendix outputs: {error}")
        generated = []
    for path in generated:
        if path in {f for files in cited.values() for f in files}:
            errors.append(f"generated file {path} contains citations; generated appendices must not cite the "
                          "bibliography")
    try:
        dp.build_manifest(docs_dir)
    except dp.ProvenanceError as error:
        errors.append(f"generated content or provenance inconsistency: {error}")

    stats = {"database": bib_path, "entries": len(keys), "cited_keys": len(cited),
             "citations_by_file": {}}
    for key, files in cited.items():
        for f in files:
            stats["citations_by_file"].setdefault(f, set()).add(key)
    return errors, warnings, stats


def bibitem_keys(text: str) -> set[str]:
    """Keys of the \\bibitem commands of a .bbl file; natbib labels may contain braces and brackets."""
    keys = set()
    for match in re.finditer(r"\\bibitem\s*", text):
        i = match.end()
        if i < len(text) and text[i] == "[":
            depth = 0
            while i < len(text):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                elif text[i] == "]" and depth == 0:
                    break
                i += 1
            i += 1
        key = re.compile(r"\s*\{([^}]+)\}").match(text, i)
        if key:
            keys.add(key.group(1).strip())
    return keys


def check_build(docs_dir: Path, log: Path | None, blg: Path | None, bbl: Path | None,
                bib_path: str | None, cited: set[str]) -> list[str]:
    errors = []
    if log:
        if not log.is_file():
            errors.append(f"LaTeX log {log} is missing")
        else:
            text = log.read_text(encoding="utf-8", errors="replace")
            for match in re.finditer(r"Citation [`']([^']+)' (?:on page \d+ )?undefined", text):
                errors.append(f"{log.name}: undefined citation {match.group(1)}")
            if "There were undefined citations" in text and not errors:
                errors.append(f"{log.name}: LaTeX reports undefined citations")
            for match in re.finditer(r"Reference [`']([^']+)' on page \d+ undefined", text):
                errors.append(f"{log.name}: undefined reference {match.group(1)}")
            if "Label(s) may have changed" in text or "Citation(s) may have changed" in text:
                errors.append(f"{log.name}: the final LaTeX pass reports changed labels or citations; rerun")
    if blg:
        if not blg.is_file():
            errors.append(f"BibTeX log {blg} is missing")
        else:
            text = blg.read_text(encoding="utf-8", errors="replace")
            for line in text.splitlines():
                if line.startswith("Warning--") or "error message" in line or line.startswith("I couldn't"):
                    errors.append(f"{blg.name}: {line.strip()}")
            read = re.findall(r"^Database file #\d+: (.+)$", text, re.MULTILINE)
            if bib_path and not any(Path(r.strip()).name == Path(bib_path).name for r in read):
                errors.append(f"{blg.name}: BibTeX did not read {bib_path}")
    if bbl:
        if not bbl.is_file():
            errors.append(f"compiled bibliography {bbl} is missing")
        else:
            items = bibitem_keys(bbl.read_text(encoding="utf-8", errors="replace"))
            for key in sorted(cited - items):
                errors.append(f"{bbl.name}: cited key {key} is not in the compiled bibliography")
            for key in sorted(items - cited):
                errors.append(f"{bbl.name}: {key} is in the compiled bibliography but not cited")
    return errors


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--docs-dir", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--log", type=Path, help="LaTeX log of the final pass (post-compilation check)")
    parser.add_argument("--blg", type=Path, help="BibTeX log (post-compilation check)")
    parser.add_argument("--bbl", type=Path, help="compiled bibliography (post-compilation check)")
    args = parser.parse_args(argv)
    docs_dir = args.docs_dir.resolve()

    errors, warnings, stats = check_sources(docs_dir)
    cited = set(active_citations(docs_dir)) if stats else set()
    errors += check_build(docs_dir, args.log, args.blg, args.bbl, stats.get("database"), cited)
    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        print(f"Bibliography validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    by_file = ", ".join(f"{f}: {len(k)}" for f, k in sorted(stats["citations_by_file"].items()))
    print(f"Bibliography is consistent: {stats['entries']} entries in {stats['database']}, all cited; "
          f"{stats['cited_keys']} cited keys resolve ({by_file or 'no citations'}).")
    print("Bibliographic consistency does not establish the scientific relevance of a citation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
