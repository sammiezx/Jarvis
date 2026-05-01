# 01 — Parallel Transport of n^a: From the Event Horizon to Past Null Infinity

**Paper:** Hawking (1975), Section 2, pp. 207-210

**The question:** How does the null vector n^a transform as it is parallel
transported along the geodesic gamma from the event horizon through the
collapsing body and out to J^-? And why does this produce a thermal spectrum?

## Files

```
.
├── README.md                          <-- You are here
├── PHYSICS.md                         <-- Detailed physics explanation with
│                                          equation references and common confusions
│
├── animate_na_rotation_from_horizon_through_collapsing_body_to_jminus.py
│       Animated GIF showing n^a being parallel transported along gamma
│       in 3 stages: horizon → body interior → J^-
│       Watch the red arrow (n^a) rotate from "into the BH" to "along J^-"
│
├── static_penrose_diagram_with_na_vectors_and_thermal_spectrum.py
│       Static 3-panel figure:
│         Left:   Penrose diagram with n^a vectors at 6 labeled points
│         Top-R:  Waveform p_omega on J^- showing oscillation pileup at v0
│         Bot-R:  Resulting Planck spectrum (Bose-Einstein + Fermi-Dirac)
│
└── output/
    ├── na_parallel_transport_animated_penrose_diagram.gif
    │       Pre-generated animation (open in browser to play)
    │
    └── penrose_diagram_phase_pileup_and_planck_spectrum.png
            Pre-generated static figure
```

## How to Run

```bash
# Install dependencies (if needed)
pip install numpy matplotlib Pillow

# Generate the animation (~1 minute render time)
python animate_na_rotation_from_horizon_through_collapsing_body_to_jminus.py

# Generate the static 3-panel figure
python static_penrose_diagram_with_na_vectors_and_thermal_spectrum.py
```

Output is saved to `output/`. Open the `.gif` in a web browser to see
the animation play.

## What to Read First

1. Read **PHYSICS.md** alongside the paper (pp. 207-210)
2. Open the **animation** to see n^a rotate in real time
3. Study the **static figure** to see the phase pileup and resulting spectrum

## Quick Summary

At the event horizon, n^a is an ingoing null vector — the displacement
-epsilon * n^a measures a spatial distance from the horizon. After parallel
transport through the collapsing body, n^a becomes parallel to K^a (the
time-translation Killing vector on J^-). Now -epsilon * n^a measures a
temporal interval (v0 - v).

This conversion from spatial to temporal gives the phase on J^- a
logarithmic form: phase ~ -(omega/kappa) * ln(v0 - v). Fourier
transforming this log produces Bogolubov coefficients satisfying
|beta| = exp(-pi*omega/kappa) * |alpha|, which is exactly a Planck
distribution at the Hawking temperature T = kappa / (2*pi).
