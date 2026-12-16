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
    "literature_sources": (285, 425),
    "keywords": (475, 425),
    "material_batches": (95, 345),
    "geometries": (285, 345),
    "reinforcement_materials": (475, 345),
    "printing_variables": (665, 345),
    "reinforcement_components": (475, 279),
    "reinforcement_layouts": (475, 213),
    "specimens": (340, 143),
    "tests": (340, 82),
    "loading_histories": (95, 14),
    "boundary_interfaces": (285, 14),
    "measurement_devices": (475, 14),
    "data": (665, 14),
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
        "many_to_one", "(geometries.south) -- (285,178) -| (specimens.north)"),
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
        "many_to_one", "(tests.south) -- (340,48) -| (boundary_interfaces.north)"),
    ("tests", "measurement_devices"): (
        "many_to_one", "(tests.south) -- (340,48) -| (measurement_devices.north)"),
    ("tests", "loading_histories"): (
        "many_to_one", "(tests.south) -- (340,48) -| (loading_histories.north)"),
    ("tests", "data"): (
        "many_to_one", "(tests.south) -- (340,48) -| (data.north)"),
    ("measurement_devices", "data"): (
        "many_to_one_optional", "(measurement_devices.east) -- (data.west)"),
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
\input{database_hierarchy_icons.tex}
\pdfinfoomitdate=1
\pdftrailerid{}
\newcommand{\EntityLabel}[3]{%
  \raisebox{-.5\height}{\CivitaIcon{#1}}\hspace{4pt}%
  \raisebox{-.5\height}{\makebox[128pt][c]{\shortstack[c]{#2\\[-1pt]%
  {\mdseries\ttfamily\fontsize{10}{11}\selectfont #3}}}}%
}
\begin{document}
\begin{tikzpicture}[x=1pt,y=1pt,line cap=round,line join=round,
  entity/.style={draw=black,fill=white,rounded corners=5pt,
    line width=1.3pt,minimum width=174pt,minimum height=46pt,
    inner sep=2pt,align=center,text=black,
    font=\rmfamily\bfseries\fontsize{12.5}{14}\selectfont},
  central/.style={entity,line width=1.7pt},
  relationship/.style={draw=black,line width=.9pt},
  required/.style={relationship,-{Latex[length=4.5pt,width=3.5pt]}},
  optional/.style={relationship,dash pattern=on 3pt off 2pt,-{Latex[length=4.5pt,width=3.5pt]}},
  many/.style={relationship,{Latex[length=4.5pt,width=3.5pt]}-{Latex[length=4.5pt,width=3.5pt]}},
  note/.style={text=black,font=\sffamily\fontsize{11}{12}\selectfont,align=center},
  legend/.style={text=black,font=\sffamily\fontsize{10.5}{12}\selectfont,anchor=west}]
\fill[white] (0,-44) rectangle (760,455);
\draw[gray,line width=.55pt,rounded corners=5pt] (3,-15) rectangle (757,391);
\draw[required] (285,402) -- (285,391);
\node[note,anchor=north] at (380,387)
  {All records share the literature source (\texttt{source\_id}); one source per submission.};
"""
FOOTER = r"""% The arrow points from referenced parent to referencing child.
\draw[required] (10,-30) -- (40,-30);
\node[legend] at (44,-30) {Required (one parent per child)};
\draw[optional] (270,-30) -- (300,-30);
\node[legend] at (304,-30) {Optional (zero or one parent)};
\draw[many] (530,-30) -- (560,-30);
\node[legend] at (564,-30) {Many-to-many};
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
        label = key.replace("_", " ").upper()
        if key in {"literature_sources", "material_batches", "printing_variables",
                   "reinforcement_materials", "reinforcement_components",
                   "reinforcement_layouts", "boundary_interfaces",
                   "measurement_devices", "loading_histories"}:
            label = label.replace(" ", r"\\", 1)
        identifier = hierarchy[key].get("format", hierarchy[key]["identifier"])
        identifier = identifier.replace("_", r"\_")
        style = "central" if key in {"literature_sources", "specimens", "tests"} else "entity"
        lines.append(rf"\node[{style}] ({key}) at ({x},{y}) "
                     + r"{\EntityLabel{" + key + "}{" + label + "}{" + identifier + "}};")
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
