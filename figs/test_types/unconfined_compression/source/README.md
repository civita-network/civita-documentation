# Configuration illustration

This is a pilot candidate, not an authoritative Test Figure Design Standard or a published figure. It illustrates a representative unreinforced cylinder loaded along its local z axis (mandatory parameter compression_axis = z). Neither cylinder geometry, platen radius, platen thickness, measurement arrangement nor loading mode is prescribed by the test definition. The illustrative axial displacement gauge is mounted on the specimen and appears in panels (a) and (c). The circumferential gauge is a measurement instrument, not a confining ring. It appears in panels (a), (c), and (d). Neither measurement arrangement is mandatory. The applied force and support reaction arrows are nominal actions, not measurement devices. A separate force transducer is omitted for visual clarity; force measurement and device identity are documented in the appropriate downstream entities. F is the compressive resultant, R is the support reaction, and u indicates prescribed axial motion only if that control mode is used. O is the origin of GLOB-GEO0003, at the center of the specimen's z=0 end. The x-y view projects from +z; the top platen obscures the specimen footprint and its origin; those are overlaid as hidden outline and projected marker.

The mandatory parameter compression_axis is labelled in (c), with a leader to the nominal load/reaction line of action; the same z-axis configuration is projected in all four views. All shown dimensions are illustrative internal construction values; none is a test parameter. Orthographic scale is common to panels b-d. Geometry library, Geometry Figure Design Standard, Reinforcement Figure Design Standard, cylinder/prism and representative longitudinal reinforcement sources were consulted at civita-schema commit 92e94f07db167ffa8f2779a42e2611074d9aed20. The upstream shared geometry style is unchanged (Git blob 5bd03f43ed332b6575a8906b1a6acc4666cb551f, confirmed by git hash-object). It is reused under the upstream MIT license supplied as LICENSE-upstream-MIT.txt. The pilot Test style is a separate extension. No authoritative Test style was identified in the inspected schema tree at this revision.

## Build

From figures/ on a functioning TeX Live installation:

    SOURCE_DATE_EPOCH=0 pdflatex -halt-on-error -no-shell-escape -interaction=nonstopmode configuration.tex
    pdftocairo -svg configuration.pdf configuration.svg
    pdftoppm -png -r 320 -singlefile configuration.pdf configuration_preview

In this workspace the TeX Live format/configuration cache was missing. The existing installed TeX files were used to build a local pdflatex format using the command below, in a separate texfmt directory. No upstream shared source was modified.

    TEXMF='{/usr/share/texlive/texmf-dist,/usr/share/texmf}' pdftex -ini -etex -jobname=pdflatex -interaction=nonstopmode -halt-on-error pdflatex.ini

The figure was then compiled with TEXMF set as above and TEXFORMATS='../../uc_candidate/texfmt:'. The explicit Latin Modern font map in configuration.tex enables the installed fonts. pdfTeX 3.141592653-2.6-1.40.26, pdftocairo 25.03.0, Inkscape 1.4. Outputs are generated from the same TikZ source and the same PDF. No shell escape.

## Inspection

The PDF was rendered to PNG, SVG separately rendered via Inkscape, and each was visually inspected. The audit revision adds axial measurement, directly associates the axis parameter with the line of action, and corrects the support hatch and label placement. Both final renderings were visually inspected without unintended label overlap or clipping. The top view uses the actual projected platen outline plus hidden specimen outline. Axis orientations, projected origin, loading and reaction directions, axial and circumferential measurement glyphs, labels, panel ordering and absence of unintended overlap/clipping were checked visually. No scientific approval implied by graphic verification.
