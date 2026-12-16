#!/usr/bin/env python3
"""Generate the standalone hierarchy TikZ figure from the authoritative JSON.

Usage: python3 figs/build_database_hierarchy.py PATH/TO/database_hierarchy.json
The layout is deliberately explicit: an unfamiliar entity, relationship, or
source-association contract fails rather than silently disappearing.
"""
import argparse
import hashlib
import json
from pathlib import Path

# Entity positions, in TeX points. Labels derive from the entity keys.
POSITIONS = {
    "literature_sources": (176, 502),
    "keywords": (359, 502),
    "material_batches": (65, 410),
    "geometries": (190, 410),
    "reinforcement_materials": (315, 410),
    "printing_variables": (440, 410),
    "reinforcement_components": (315, 342),
    "reinforcement_layouts": (315, 274),
    "specimens": (229, 201),
    "tests": (229, 139),
    "boundary_interfaces": (104, 81),
    "measurement_devices": (354, 81),
    "loading_histories": (104, 19),
    "data": (354, 19),
}

# Paths are directed from parent to child. Each entry also states the
# relationship expected from the JSON, so a change requires layout review.
ROUTES = {
    ("literature_sources", "keywords"): (
        "many_to_one", "(literature_sources.east) -- (keywords.west)"),
    ("material_batches", "specimens"): (
        "many_to_one", "(material_batches.south) |- (specimens.west)"),
    ("geometries", "reinforcement_components"): (
        "many_to_one", "(geometries.south) |- (reinforcement_components.west)"),
    ("geometries", "reinforcement_layouts"): (
        "many_to_one", "(geometries.south) |- (reinforcement_layouts.west)"),
    ("geometries", "specimens"): (
        "many_to_one", "(geometries.south) -- (190,237) -| (specimens.north)"),
    ("reinforcement_materials", "reinforcement_components"): (
        "many_to_one", "(reinforcement_materials.south) -- (reinforcement_components.north)"),
    ("reinforcement_components", "reinforcement_layouts"): (
        "many_to_many", "(reinforcement_components.south) -- (reinforcement_layouts.north)"),
    ("reinforcement_layouts", "specimens"): (
        "many_to_one_optional", "(reinforcement_layouts.south) |- ([yshift=9pt]specimens.east)"),
    ("printing_variables", "specimens"): (
        "many_to_one_optional", "(printing_variables.south) |- ([yshift=-9pt]specimens.east)"),
    ("specimens", "tests"): (
        "many_to_one", "(specimens.south) -- (tests.north)"),
    ("tests", "boundary_interfaces"): (
        "many_to_one", "(tests.west) -| (boundary_interfaces.north)"),
    ("tests", "measurement_devices"): (
        "many_to_one", "(tests.east) -| (measurement_devices.north)"),
    ("tests", "loading_histories"): (
        "many_to_one", "(tests.south) |- (loading_histories.east)"),
    ("tests", "data"): (
        "many_to_one", "(tests.south) |- (data.west)"),
    ("boundary_interfaces", "loading_histories"): (
        "many_to_one_optional", "(boundary_interfaces.south) -- (loading_histories.north)"),
    ("measurement_devices", "data"): (
        "many_to_one_optional", "(measurement_devices.south) -- (data.north)"),
}
STYLES = {
    "many_to_one": "required",
    "many_to_one_optional": "optional",
    "many_to_many": "many",
}

HEADER = r"""\documentclass[border=3pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{tikz}
\usetikzlibrary{arrows.meta}
\pdfinfoomitdate=1
\pdftrailerid{}
\definecolor{CivitaText}{HTML}{1B1B1B}
\definecolor{CivitaEdge}{HTML}{242424}
\definecolor{CivitaBlue}{HTML}{245B83}
\definecolor{CivitaSurface}{HTML}{ECEFF1}
\begin{document}
\begin{tikzpicture}[x=1pt,y=1pt,line cap=round,line join=round,
  entity/.style={draw=CivitaEdge,fill=CivitaSurface,rounded corners=2pt,
    line width=.65pt,minimum width=108pt,minimum height=43pt,
    text width=102pt,inner sep=2pt,align=center,
    text=CivitaText,font=\sffamily\bfseries\fontsize{11}{12}\selectfont},
  central/.style={entity,draw=CivitaBlue,fill=CivitaBlue!9!white},
  relationship/.style={draw=CivitaEdge,line width=.65pt},
  required/.style={relationship,-{Latex[length=4pt,width=3pt]}},
  optional/.style={relationship,dash pattern=on 3pt off 2pt,-{Latex[length=4pt,width=3pt]}},
  many/.style={relationship,{Latex[length=4pt,width=3pt]}-{Latex[length=4pt,width=3pt]}},
  note/.style={text=CivitaText,font=\sffamily\fontsize{10}{12}\selectfont,align=center},
  legend/.style={text=CivitaText,font=\sffamily\fontsize{9.5}{11}\selectfont,anchor=west}]
\fill[white] (0,-68) rectangle (505,531);
\draw[CivitaBlue!60!white,line width=.6pt,rounded corners=4pt]
  (3,-12) rectangle (502,465);
\draw[required] (176,480.5) -- (176,465);
\node[note,anchor=north] at (252.5,460)
  {All records share the literature source (\texttt{source\_id}).};
"""
FOOTER = r"""% Legend: the arrow points from referenced parent to referencing child.
\draw[required] (12,-29) -- (38,-29);
\node[legend] at (42,-29) {Required (one parent per child)};
\draw[optional] (270,-29) -- (296,-29);
\node[legend] at (300,-29) {Optional (zero or one parent)};
\draw[many] (12,-49) -- (38,-49);
\node[legend] at (42,-49) {Many-to-many};
\node[note,anchor=east] at (493,-49)
  {One literature source per submission};
\end{tikzpicture}
\end{document}
"""

def read_relationships(hierarchy):
    relationships = {}
    for child, entry in hierarchy.items():
        parents = entry.get("parents", [entry["parent"]] if "parent" in entry else [])
        for parent in parents:
            relation = entry["relationship"]
            if isinstance(relation, dict):
                relation = relation[parent]
            if parent == "source":
                if relation != "many_to_one":
                    raise ValueError(f"Unexpected source relationship: {child}")
                if child != "keywords":
                    continue  # represented by the single-source note
                parent = "literature_sources"
            relationships[parent, child] = relation
    return relationships

def generate(raw):
    data = json.loads(raw)
    hierarchy = data["database_hierarchy"]
    if set(hierarchy) != set(POSITIONS):
        raise ValueError("Hierarchy entities changed; review figure layout.")
    if set(hierarchy["literature_sources"]["children"]) != set(hierarchy) - {"literature_sources"}:
        raise ValueError("Source children changed; review the source association.")
    source = data["source_association"]
    if (source["field"], source["source_entity"], source["applies_to"],
        source["submission_scope"]) != ("source_id", "literature_sources", "all_entities", "single_source"):
        raise ValueError("Source association changed; review figure.")
    if read_relationships(hierarchy) != {key: value[0] for key, value in ROUTES.items()}:
        raise ValueError("Hierarchy relationships changed; review figure layout.")
    lines = ["% Generated from database_hierarchy.json; do not edit directly.",
             "% JSON SHA-256: " + hashlib.sha256(raw).hexdigest(),
             HEADER]
    for key, (x, y) in POSITIONS.items():
        label = key.replace("_", " ").title()
        # Explicit two-line group names avoid dependence on font wrapping.
        if key.startswith("reinforcement_"):
            label = label.replace(" ", r"\\", 1)
        if key == "boundary_interfaces":
            label = r"Boundary\\Interfaces"
        if key == "measurement_devices":
            label = r"Measurement\\Devices"
        identifier = hierarchy[key].get("format", hierarchy[key]["identifier"])
        identifier = identifier.replace("_", r"\_")
        style = "central" if key in {"literature_sources", "specimens", "tests"} else "entity"
        lines.append(rf"\node[{style}] ({key}) at ({x},{y}) "
                     + "{" + label + r"\\[-1pt]{\mdseries\ttfamily\fontsize{9}{10}\selectfont "
                     + identifier + "}};")
    for relation, path in ROUTES.values():
        lines.append(rf"\draw[{STYLES[relation]}] {path};")
    lines.append(FOOTER)
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hierarchy", type=Path)
    parser.add_argument("--check", action="store_true", help="Verify existing TikZ source instead of writing.")
    args = parser.parse_args()
    output = Path(__file__).with_name("database_hierarchy.tex")
    generated = generate(args.hierarchy.read_bytes())
    if args.check:
        if output.read_text() != generated:
            raise SystemExit("Generated hierarchy source is stale.")
        print("Hierarchy figure source matches all JSON entities and scientific relationships.")
    else:
        output.write_text(generated)

if __name__ == "__main__":
    main()
