# Full paper — Overleaf project

Self-contained LaTeX source for the SSAC27 full paper.

```
paper/
  main.tex          the paper
  refs.bib          bibliography (natbib + plainnat)
  figures/          all four figures, 300 dpi PNG
  rvalue-paper.zip  ready to upload to Overleaf
```

## Getting it into Overleaf

**Upload the zip (simplest).** At [overleaf.com/project](https://www.overleaf.com/project)
choose *New Project → Upload Project* and select `rvalue-paper.zip`. Overleaf
unpacks it, finds `main.tex` as the root, and compiles with no configuration.

**Or import from GitHub** (Overleaf premium). *New Project → Import from GitHub*,
pick `Shreyas23x/r-value`, then set the root document to `paper/main.tex` in
Menu → Settings. This keeps Overleaf in sync with the repository.

Compiler: **pdfLaTeX** (the default). The bibliography uses `natbib` with the
`plainnat` style, so Overleaf runs BibTeX automatically on the first build —
if citations show as `[?]`, hit Recompile once more.

## Regenerating the figures

From the repository root, not this folder:

```bash
python paper_analysis.py    # writes output/paper_analysis.json
python paper_figures.py     # writes figure2, figure3
python sloan/make_figure.py # writes figure1
```

Then copy the PNGs from `output/` into `paper/figures/` under the names
`fig1_champions.png`, `fig2_spectral.png`, `fig3_alpha.png`,
`fig4_distributions.png`.
