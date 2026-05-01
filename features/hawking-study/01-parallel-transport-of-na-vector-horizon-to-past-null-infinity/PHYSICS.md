# Physics: Parallel Transport of n^a from the Horizon to Past Null Infinity

**Paper reference:** Section 2, pp. 207-210 (especially p. 209)

## Why This Matters

This is the geometric heart of Hawking's entire argument. Everything else
(Bogolubov coefficients, Planck spectrum, temperature) follows directly
from this one construction. If you understand this, you understand the paper.

## The Setup

Hawking wants to compute how many particles a collapsing black hole emits.
To do this, he needs the Bogolubov coefficients alpha and beta that relate
the "in" modes (defined on J^-) to the "out" modes (defined on J^+). The
particle number is |beta|^2 (Eq. 2.10, p. 207).

To find beta, he takes an outgoing solution p_omega and propagates it
BACKWARD from J^+ through the collapsing body and out onto J^-, then
reads off its Fourier decomposition there.

## The Construction (p. 209)

### Step 1: Define the null pair at the horizon

Pick a point x on the event horizon (in the exterior Schwarzschild region).
Define two null vectors:

- **l^a**: tangent to the horizon generator gamma, future-directed
- **n^a**: future-directed, radially inward, normalized so l_a n^a = -1

These form a null dyad at x.

### Step 2: What -epsilon * n^a does at the horizon

The vector **-epsilon * n^a** (epsilon small, positive) points AWAY from
the horizon. It connects x to a nearby null surface of constant retarded
time u — which is the same as a surface of constant phase of the outgoing
solution p_omega.

The affine parameter lambda on the horizon relates to u by (Eq. 2.16):

    lambda = -C * exp(-kappa * u)

where kappa is the surface gravity (kappa = 1/4M for Schwarzschild).
Therefore the phase connected by -epsilon * n^a is:

    phase = -(omega/kappa) * (ln epsilon - ln C)

### Step 3: Extend gamma backward and parallel transport n^a

Now extend the geodesic gamma backward in time:
- Past the starting point of the event horizon
- Into the collapsing body
- Through the center r = 0
- Out onto J^- at the critical advanced time v = v0

v0 is defined as (p. 208): "the latest time that a null geodesic could
leave J^-, pass through the centre of the body and escape to J^+ before
being trapped by the event horizon."

As we extend gamma, we **parallel transport** both l^a and n^a along it.

### Step 4: Why geometric optics applies

Near the event horizon, the outgoing solution p_omega has been enormously
blue-shifted (the surfaces of constant phase pile up — see Fig. 4, p. 208).
The effective frequency is huge compared to the curvature scale.

This means the **geometric optics approximation** is valid: the wave
propagates along null geodesics, and the vector -epsilon * n^a continues
to connect gamma to the same surface of constant phase, even as it passes
through the body.

### Step 5: The key result on J^-

After parallel transport through the body and out to J^-:

> "On J^-, n^a will be parallel to the Killing vector K^a which is
>  tangent to the null geodesic generators of J^-."  (p. 209)

This means:
- **Before** (at the horizon): -epsilon * n^a was a SPATIAL displacement
  (distance epsilon from the horizon)
- **After** (on J^-): -epsilon * n^a is a TEMPORAL displacement
  (interval in advanced time v along J^-)

### Step 6: The phase on J^- (Eq. 2.18)

Since n^a is now along J^- (parallel to K^a), the displacement corresponds
to v0 - v (how far before v0 we are on J^-). The phase becomes:

    phase = -(omega/kappa) * ln(v0 - v)        [for v < v0]
    p_omega = 0                                  [for v > v0]

This is Eq. 2.18 (p. 209).

## Why This Gives a Thermal Spectrum

The logarithmic phase ln(v0 - v) is the key. When you Fourier transform
this to get the Bogolubov coefficients:

1. alpha_omega_omega' has a factor (omega')^{-1 + i*omega/kappa}  (Eq. 2.19)
2. beta_omega_omega' requires analytic continuation around the log singularity
3. This gives |beta| = exp(-pi*omega/kappa) * |alpha|  (Eq. 2.21)
4. Using |alpha|^2 - |beta|^2 = absorption fraction (from flux conservation)
5. Particle number = Gamma / (exp(2*pi*omega/kappa) - 1)  (Eq. 2.29)

This is exactly the **Bose-Einstein distribution** at temperature:

    T = kappa / (2*pi)    [in natural units]
    T = hbar*kappa / (2*pi*k_B*c)    [in SI units]

For a Schwarzschild black hole (kappa = c^4 / 4GM):

    T_Hawking ~ 6 x 10^{-8} * (M_sun / M) Kelvin

## The Chain of Logic (One Line)

    spatial epsilon at horizon
    --> parallel transport through body -->
    temporal (v0 - v) on J^-
    --> phase ~ ln(v0 - v)
    --> |beta| = e^{-pi*omega/kappa} |alpha|
    --> Planck spectrum at T = kappa / 2*pi

## Common Confusions

**Q: Where does the particle creation happen? At the horizon?**
No. Hawking emphasizes (p. 216) that it's a global, non-local process.
An observer falling through the horizon sees only a tiny local energy
density of order M^{-4}. The particle creation comes from the global
mismatch between the "in" and "out" vacuum states.

**Q: Is the virtual-pair picture correct?**
It's heuristic only. Hawking himself warns (p. 202): "these pictures of
the mechanism responsible for the thermal emission... are heuristic only
and should not be taken too literally." The real derivation is this
Bogolubov coefficient calculation.

**Q: Why does n^a become parallel to K^a on J^-?**
Because the collapsing body is asymptotically static in the past. On J^-,
the metric approaches flat Minkowski, and the natural null direction that
n^a parallel-transports into is along the time-translation symmetry of
the asymptotically flat region.

**Q: What about the greybody factor Gamma?**
Not all emitted radiation escapes to infinity. A fraction (1 - Gamma) is
reflected back by the gravitational potential barrier at r ~ 3M (the
photon sphere). Gamma is the absorption cross-section of the black hole,
and it depends on omega and l. The thermal factor gives the emission
RATE; Gamma gives the PROBABILITY of escape.
