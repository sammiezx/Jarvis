# Study Guide: "Particle Creation by Black Holes" — S. W. Hawking (1975)

**Paper:** Commun. math. Phys. 43, 199-220 (1975)

This repository contains interactive visualizations, physics explanations,
and annotated code to help you work through the hard parts of Hawking's
landmark paper proving that black holes emit thermal radiation.

## The Paper

[`hawking-1975-particle-creation-by-black-holes-original.pdf`](hawking-1975-particle-creation-by-black-holes-original.pdf)

## Topics (one folder per difficult concept)

Each folder is self-contained with its own README, runnable code, output
images/animations, and a physics explanation document.

| # | Folder | Paper Section | Pages | What's Hard About It |
|---|--------|--------------|-------|---------------------|
| 01 | [`01-parallel-transport-of-na-vector-horizon-to-past-null-infinity/`](01-parallel-transport-of-na-vector-horizon-to-past-null-infinity/) | §2 | 207-210 | How n^a rotates from "spatial" to "temporal" via parallel transport, producing the log phase that gives the thermal spectrum |

*(More topics will be added as we work through the paper.)*

## Requirements

```
Python 3.7+
pip install numpy matplotlib Pillow
```

## Paper Structure at a Glance

| Section | Pages | Content |
|---------|-------|---------|
| §1 | 199-203 | Motivation: QFT in curved spacetime, particle creation from mode mixing |
| §2 | 203-213 | **Core derivation**: Gravitational collapse, Bogolubov coefficients, thermal spectrum |
| §3 | 213-216 | Angular momentum (Kerr) and charge: superradiance, Fermi-Dirac statistics |
| §4 | 216-220 | Back-reaction on the metric, area decrease, evaporation, Penrose diagram of evaporating BH |
