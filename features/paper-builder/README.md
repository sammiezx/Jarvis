# paper-builder

The active research paper:

> **Tracing Scalar Fields Beyond the Event Horizon: Bogoliubov Transformations
> and Divergent Stress-Energy Inside Black Holes** — Sameer Pant

Extends Hawking 1975 from $\mathscr{I}^+$ into the interior ($v > v_h$).
Uses Kruskal coordinates, the mode mapping $V \mapsto 1/U$, and computes
the Bogoliubov coefficients connecting past-infinity modes to interior
modes:

$$|\beta_{\omega\omega'}|^2 = \frac{\omega'}{\omega \kappa}\,
  \frac{1}{\sinh(\pi \omega'/\kappa)}.$$

The interior stress-energy then diverges as $\langle T_{UU}\rangle \sim 1/U^2$
near the singularity.

## Files

| File | Role |
|------|------|
| [paper.tex](paper.tex) | LaTeX source. |
| [paper.pdf](paper.pdf) | Latest compiled PDF. |
| [build_pdf.py](build_pdf.py) | Build script — wraps `pdflatex`. |

## Build

```bash
cd features/paper-builder
python build_pdf.py
```

Build artefacts (`paper.aux`, `paper.log`, `paper.out`) are regenerated on
every build and are not tracked.

## Roadmap

From [notes.txt](../../notes.txt):

- Extend the paper.
- Better diagrams (the current Kruskal schematic and stress-energy plot
  are TikZ stubs — replace with proper figures).
