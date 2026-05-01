#!/usr/bin/env python3
"""
==============================================================================
ANIMATED VISUALIZATION: Parallel Transport of n^a in Hawking's Derivation
==============================================================================

Paper:  "Particle Creation by Black Holes"
        S. W. Hawking, Commun. math. Phys. 43, 199-220 (1975)

This script produces an animated GIF that visualizes the single most
important geometric construction in Hawking's proof that black holes
radiate thermally: the parallel transport of the null vector n^a along
the null geodesic gamma, from the event horizon through the collapsing
body and out to past null infinity J^-.

==============================================================================
WHAT THIS VISUALIZES  (Paper Reference: Section 2, pp. 207-210)
==============================================================================

Hawking's argument (p. 209, paragraph beginning "Let x be a point..."):

  1. Pick a point x on the event horizon. Define a null pair (l^a, n^a):
       - l^a : tangent to the horizon generator gamma (outgoing null)
       - n^a : future-directed, radially inward null vector, with l_a n^a = -1

  2. The vector  -epsilon * n^a  (epsilon small, positive) connects x on the
     horizon to a nearby surface of constant retarded time u, which is also
     a surface of constant phase of the outgoing solution p_omega.

  3. The affine parameter lambda on the horizon relates to retarded time u by
     (Eq. 2.16):
                    lambda = -C * exp(-kappa * u)
     where kappa is the surface gravity. Therefore the phase connected by
     -epsilon * n^a is  -(omega/kappa)(ln epsilon - ln C).

  4. KEY STEP (p. 209, "This means that if one extends..."): Extend gamma
     backward past the start of the horizon, through the collapsing body,
     and out to J^-. Parallel transport n^a along this extended path.

     Because the solution p_omega has enormous effective frequency near the
     horizon (geometric optics regime), the vector -epsilon * n^a STILL
     connects gamma to the same surface of constant phase after transport.

  5. RESULT (p. 209, "On J^-, n^a will be parallel to the Killing vector
     K^a"): After parallel transport through the body, n^a has become
     parallel to K^a (the time-translation Killing vector, tangent to the
     generators of J^-).

     This means -epsilon * n^a is now a displacement in advanced time v
     along J^-, giving phase (Eq. 2.18):
                    -(omega/kappa) * ln(v0 - v)

  6. This logarithmic phase divergence at v = v0 is the origin of the
     thermal spectrum. Fourier-transforming gives the Bogolubov
     coefficients (Eqs. 2.19-2.20) satisfying |beta| = exp(-pi*omega/kappa)
     * |alpha|, which yields a Planck distribution at temperature
     T = kappa / (2*pi).

WHY THIS MATTERS:
  The parallel transport converts a SPATIAL displacement epsilon (distance
  from the horizon) into a TEMPORAL displacement (v0 - v) on J^-. This is
  the deep geometric reason why black holes radiate thermally.

==============================================================================
HOW TO READ THE ANIMATION
==============================================================================

  LEFT PANEL  - Penrose diagram for spherically symmetric gravitational
                collapse (see Hawking's Fig. 3, p. 205). Shows:
                  - J^-  (past null infinity) and J^+ (future null infinity)
                  - The collapsing body (shaded region, timelike surface)
                  - The event horizon (orange 45-degree line)
                  - The null geodesic gamma (green dotted path)
                  - Faint yellow lines: surfaces of constant phase that
                    pile up near the horizon (cf. Hawking's Fig. 4, p. 208)

  RIGHT PANEL - Explains the physics at each stage, with the relevant
                equations from the paper.

  ANIMATED ELEMENTS:
    - White dot  : current position on gamma
    - Green trail: path already traversed
    - Blue arrow : l^a (tangent to gamma at current point)
    - Red arrow  : n^a (the parallel-transported vector -- WATCH THIS ONE)
    - Yellow dash: -epsilon * n^a (the displacement to constant-phase surface)
    - Progress bar: tracks position along the 3-stage journey

  THE JOURNEY (3 stages, traced BACKWARD in time):
    Stage 1: Along the event horizon (points A and B in Fig. 3)
             n^a points into the black hole (ingoing null direction)
    Stage 2: Through the collapsing body interior
             n^a smoothly rotates (geometric optics approximation)
    Stage 3: Out on J^- approaching v = v0
             n^a is now parallel to K^a (along J^-)

==============================================================================
WHAT TO LOOK FOR
==============================================================================

  Watch the RED ARROW (n^a). It starts pointing UP-LEFT (into the black hole)
  and gradually rotates until it points ALONG J^- (the UP-RIGHT diagonal).

  This rotation is the entire geometric content of Hawking's argument.
  It means: what was a tiny spatial distance from the horizon (epsilon)
  has become a tiny time interval on J^- (v0 - v). The exponential
  relation lambda = -C*exp(-kappa*u) between affine parameter and
  retarded time is what makes this mapping produce a LOGARITHMIC phase,
  and log phase => thermal (Planck) spectrum.

==============================================================================
PREREQUISITES / BACKGROUND READING
==============================================================================

  To fully understand what this visualization shows, you should be
  familiar with:

  1. Penrose (conformal) diagrams — null rays are at 45 degrees, the
     diagram compactifies infinity to finite boundaries. See:
       - Hawking & Ellis, "The Large Scale Structure of Space-Time" (1973)
       - Hawking's Figs. 1-3 in the paper (pp. 204-205)

  2. Null vectors and parallel transport — l^a and n^a form a null tetrad.
     Parallel transport along a geodesic preserves inner products (so
     l_a n^a = -1 is maintained) but rotates the vectors relative to
     coordinate bases as the path curves through the collapsing body.

  3. Bogolubov transformations — the coefficients alpha and beta relate
     the "in" and "out" vacuum states. Particle number = integral of
     |beta|^2. See Eqs. (2.5)-(2.10), pp. 206-207.

  4. Surface gravity kappa — defined by K^{a;b} K_b = -kappa K^a on
     the horizon, where K^a is the time-translation Killing vector.
     For Schwarzschild: kappa = 1/(4M). See Eq. (2.16), p. 208.

==============================================================================
HOW TO RUN
==============================================================================

  Requirements:
    Python 3.7+
    numpy       (pip install numpy)
    matplotlib  (pip install matplotlib)
    Pillow      (pip install Pillow)  -- for GIF encoding

  Run:
    python hawking_animation.py

  Output:
    hawking_transport.gif  (in the same directory)
    Open in a web browser (drag & drop) or any image viewer to play.

  Tweakable parameters (search for "CONFIGURABLE" below):
    - ARROW_SCALE : size of the vector arrows
    - PAUSE_FRAMES: how long to pause at start/end of the loop
    - FPS         : animation speed
    - DPI         : output resolution

==============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.patches as mpatches
from pathlib import Path

# ================================================================
# CONFIGURABLE PARAMETERS
# ================================================================
ARROW_SCALE = 0.18       # Length of l^a and n^a arrows in diagram units
PAUSE_FRAMES = 15        # Frames to pause at the start and end of the loop
FPS = 18                 # Frames per second in the output GIF
DPI = 110                # Resolution of the output GIF
FRAME_DURATION_MS = 55   # Milliseconds per frame (overrides FPS for GIF)

# Output path: saves in the same directory as this script
OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
OUTPUT_GIF = OUTPUT_DIR / "na_parallel_transport_animated_penrose_diagram.gif"

# ================================================================
# COLOR SCHEME (dark theme for readability)
# ================================================================
BG = '#0d1117'            # Background
TEXT = '#e6edf3'          # General text
HORIZON_COL = '#ff6b35'   # Event horizon
GEODESIC_COL = '#00ff88'  # Null geodesic gamma
NA_COL = '#ff3366'        # n^a vector (the star of the show)
LA_COL = '#58a6ff'        # l^a vector (tangent)
PHASE_COL = '#ffcc00'     # Phase surfaces and formulas
BODY_COL = '#3d4466'      # Collapsing body interior
SING_COL = '#ff4444'      # Singularity
JMINUS_COL = '#8b9fcc'    # J^- (past null infinity)
JPLUS_COL = '#7dcc8b'     # J^+ (future null infinity)
GRID_COL = '#21262d'      # Grid lines and progress bar background


# ================================================================
# PENROSE DIAGRAM GEOMETRY
# ================================================================
# The Penrose diagram for a spherically symmetric collapsing body
# (Hawking's Fig. 3, p. 205) is a roughly triangular region bounded by:
#   - Left:  r = 0 (center of symmetry, vertical dashed line)
#   - Lower right: J^- (past null infinity, 45-degree line)
#   - Upper right: J^+ (future null infinity, 45-degree line)
#   - Top: singularity (spacelike, roughly horizontal)
#
# Key vertices in our coordinate system:
i_minus = np.array([0.2, 0.0])     # i^- (past timelike infinity)
i_zero  = np.array([1.4, 1.2])     # i^0 (spatial infinity)
i_plus  = np.array([0.2, 2.4])     # i^+ (future timelike infinity)

# Event horizon: a 45-degree null line from inside the body to the singularity.
# It starts where the body surface crosses the Schwarzschild radius.
# (See Hawking's Fig. 2, p. 205: "surface of collapsed body")
eh_start = np.array([0.26, 1.05])             # where horizon begins (at body surface)
eh_end   = eh_start + np.array([0.65, 0.65])  # where horizon meets singularity

# r = 0 "bounce" point: when we extend gamma backward through the body,
# the null geodesic passes through the center r = 0 and re-emerges.
# In the Penrose diagram this looks like a reflection off the left boundary.
bounce = np.array([0.0, eh_start[1] - eh_start[0]])

# v = v0: the point on J^- where the extended geodesic gamma emerges.
# This is "the latest time that a null geodesic could leave J^-, pass
# through the centre of the body and escape to J^+ before being trapped
# by the event horizon" (p. 208).
v0_frac = 0.55
v0_pt = i_minus + v0_frac * (i_zero - i_minus)

# Unit vector along J^- (used for the K^a direction at the endpoint)
jm_dir = (i_zero - i_minus)
jm_dir = jm_dir / np.linalg.norm(jm_dir)


# ================================================================
# BUILD THE PATH OF GAMMA
# ================================================================
def build_path():
    """
    Construct the path of the null geodesic gamma as a list of (x, y) points
    in Penrose diagram coordinates.

    The path is traced BACKWARD in time (this is how Hawking's argument works:
    you take the outgoing solution p_omega and propagate it backward from J^+
    through the collapsing body to J^-). The three segments are:

      Segment 1 (horizon):  From the upper end of the event horizon down to
                            the point where the horizon starts (at the body surface).
                            [Corresponds to Hawking's Fig. 4, p. 208]

      Segment 2 (body):     From the body surface inward through the collapsing
                            matter to r = 0. The geodesic is a null ray passing
                            through the center of the spherically symmetric body.

      Segment 3 (to J^-):   After passing through r = 0, the geodesic emerges
                            as an outgoing null ray heading toward J^-, arriving
                            at the critical advanced time v = v0.
    """
    pts = []

    # Segment 1: Along event horizon (from eh_end backward to eh_start)
    n1 = 40
    for i in range(n1):
        t = i / (n1 - 1)
        p = eh_end + t * (eh_start - eh_end)
        pts.append(p)

    # Segment 2: From horizon start through body interior to r = 0
    n2 = 30
    for i in range(1, n2):
        t = i / (n2 - 1)
        p = eh_start + t * (bounce - eh_start)
        pts.append(p)

    # Segment 3: From r = 0 out to J^- at v = v0
    n3 = 40
    for i in range(1, n3):
        t = i / (n3 - 1)
        p = bounce + t * (v0_pt - bounce)
        pts.append(p)

    return np.array(pts)


path = build_path()
N_frames = len(path)

# Fractional positions where each segment ends (used for stage detection)
SEG1_FRAC = 40 / N_frames    # end of "on the horizon" stage
SEG2_FRAC = 69 / N_frames    # end of "through the body" stage


# ================================================================
# COMPUTE VECTOR DIRECTIONS AT EACH POINT
# ================================================================
def compute_vectors(t_frac):
    """
    Compute the directions of l^a and n^a at fractional position t_frac
    along gamma (0 = top of horizon, 1 = at v0 on J^-).

    Physics (Hawking pp. 208-209):
    -------
    On the event horizon:
      l^a is tangent to the horizon (outgoing null, 45 degrees up-right)
      n^a is the ingoing null vector (-1, 1) in Penrose diagram coords

    Through the body:
      Both vectors are parallel transported. In the FRW interior metric
      of the collapsing dust, the parallel transport equations cause n^a
      to rotate smoothly. The geometric optics approximation (valid because
      the effective frequency is enormous near the horizon) ensures that
      -epsilon*n^a continues to connect gamma to the same phase surface.

    On J^-:
      n^a has become parallel to K^a, the time-translation Killing vector.
      On J^-, K^a is tangent to the null generators (in the direction of
      increasing advanced time v). In diagram coordinates, this is the
      direction along J^- itself.

    The smooth cosine interpolation through the body is a visualization
    choice — the exact rotation profile depends on the interior metric,
    but the START and END directions are physically determined.

    Returns:
      la_dir, na_dir : unit vectors for l^a and n^a in diagram coordinates.
    """
    # n^a boundary conditions (physically determined):
    na_horizon = np.array([-1.0, 1.0])   # ingoing null at the horizon
    na_jminus  = jm_dir.copy()            # parallel to K^a on J^-

    if t_frac < SEG1_FRAC:
        # STAGE 1: On the event horizon
        # l^a points backward along the horizon (we're tracing backward)
        # n^a is ingoing null (up-left in Penrose diagram)
        la = np.array([-1.0, -1.0])
        na = na_horizon.copy()

    elif t_frac < SEG2_FRAC:
        # STAGE 2: Through the collapsing body
        # Smooth (cosine) interpolation of n^a from horizon value to J^- value.
        # The cosine profile gives a physically reasonable smooth rotation.
        s = (t_frac - SEG1_FRAC) / (SEG2_FRAC - SEG1_FRAC)
        s_smooth = 0.5 * (1 - np.cos(np.pi * s))

        na = (1 - s_smooth) * na_horizon + s_smooth * na_jminus

        # l^a: tangent direction changes as the path curves through the body
        # (from down-left to down-right after the r=0 "bounce")
        la_in  = np.array([-1.0, -1.0])   # heading inward
        la_out = np.array([1.0, -1.0])     # heading outward after bounce
        la = (1 - s_smooth) * la_in + s_smooth * la_out

    else:
        # STAGE 3: Heading toward J^-
        # n^a is now parallel to K^a (along J^-)
        # l^a points down-right (heading toward J^-)
        la = np.array([1.0, -1.0])
        na = na_jminus.copy()

    # Normalize to unit vectors
    la = la / np.linalg.norm(la)
    na = na / np.linalg.norm(na)

    return la, na


# ================================================================
# FIGURE SETUP
# ================================================================
fig, (ax_pen, ax_info) = plt.subplots(
    1, 2, figsize=(20, 10),
    gridspec_kw={'width_ratios': [1.2, 1]}
)
fig.patch.set_facecolor(BG)
fig.suptitle(
    r"Parallel Transport of $n^a$ Along $\gamma$"
    r"  —  Hawking (1975) §2, pp. 207–210",
    fontsize=17, fontweight='bold', color=TEXT, y=0.97
)


# ================================================================
# LEFT PANEL: PENROSE DIAGRAM (static background elements)
# ================================================================
# This draws the Penrose diagram for a spherically symmetric
# gravitational collapse, corresponding to Hawking's Fig. 3 (p. 205).

ax = ax_pen
ax.set_facecolor(BG)
ax.set_xlim(-0.35, 1.75)
ax.set_ylim(-0.25, 2.65)
ax.set_aspect('equal')
ax.axis('off')
ax.set_title("Penrose Diagram  (cf. Hawking Fig. 3, p. 205)",
             fontsize=13, color=TEXT, pad=8)

# --- Null infinities ---
# J^- (past null infinity): where ingoing radiation originates.
# Solutions f_omega are defined here with positive frequency (Eq. 2.3).
ax.plot([i_minus[0], i_zero[0]], [i_minus[1], i_zero[1]],
        color=JMINUS_COL, linewidth=2.5)
ax.text(1.0, 0.35, r'$\mathscr{J}^-$', fontsize=18, color=JMINUS_COL,
        style='italic')

# J^+ (future null infinity): where outgoing radiation is observed.
# Solutions p_omega are defined here with positive frequency (Eq. 2.4).
ax.plot([i_zero[0], i_plus[0]], [i_zero[1], i_plus[1]],
        color=JPLUS_COL, linewidth=2.5)
ax.text(1.0, 2.0, r'$\mathscr{J}^+$', fontsize=18, color=JPLUS_COL,
        style='italic')

# --- r = 0 center of symmetry ---
# Vertical dashed line on left. In the collapse problem, this is the
# non-singular center of the spherically symmetric body. After the
# singularity forms, the r = 0 line becomes the singularity (top).
# "The vertical dotted line on the left represents the non-singular
#  centre of the body" (caption of Fig. 3, p. 205).
ax.plot([0, 0], [0, 1.5], color='#555588', linewidth=2, linestyle='--')
ax.text(-0.15, 0.7, r'$r=0$', fontsize=10, color='#555588', rotation=90,
        ha='center', va='center')

# --- Singularity ---
# Spacelike (roughly horizontal) line at the top. Jagged to indicate
# it's a physical singularity (infinite curvature).
sx = np.linspace(0, 0.65, 120)
sy = 2.0 + 0.55 * (sx / 0.65) + 0.025 * np.sin(35 * sx)
ax.plot(sx, sy, color=SING_COL, linewidth=2.5)
ax.text(0.18, 2.48, 'singularity', fontsize=10, color=SING_COL)

# --- Conformal infinity labels ---
ax.text(i_minus[0], -0.14, r'$i^-$', fontsize=12, color=TEXT, ha='center')
ax.text(i_zero[0] + 0.1, i_zero[1], r'$i^0$', fontsize=12, color=TEXT)
ax.text(i_plus[0], i_plus[1] + 0.08, r'$i^+$', fontsize=12, color=TEXT,
        ha='center')

# --- Collapsing body ---
# The body surface is a timelike curve. It starts at some finite radius
# and collapses inward. The shaded region is the body interior where the
# metric is NOT Schwarzschild (it's a collapsing FRW dust solution in the
# Oppenheimer-Snyder model).
bt = np.linspace(0, 1, 60)
bx = 0.28 + 0.15 * np.sin(np.pi * bt) - 0.18 * bt**2
by = 0.1 + 1.9 * bt
ax.fill_betweenx(by, 0, bx, color=BODY_COL, alpha=0.25)
ax.plot(bx, by, color='#7788aa', linewidth=2)
ax.text(0.06, 0.95, 'collapsing\n   body', fontsize=9, color='#8899bb',
        ha='center', style='italic')

# --- Event horizon ---
# The event horizon is a null surface (45 degrees in the Penrose diagram).
# It starts inside the collapsing body at the point where r = 2M is first
# reached, and extends to the singularity. Everything inside the horizon
# is causally disconnected from J^+.
ax.plot([eh_start[0], eh_end[0]], [eh_start[1], eh_end[1]],
        color=HORIZON_COL, linewidth=2.5)
ax.text(0.78, 1.35, 'event horizon', fontsize=10, color=HORIZON_COL,
        style='italic')

# --- Surfaces of constant phase ---
# These are outgoing null rays just OUTSIDE the event horizon. They
# represent surfaces of constant phase of the solution p_omega.
# Near the horizon, they pile up exponentially (Hawking's Fig. 4, p. 208):
# "The solution p_omega of the wave equation has an infinite number of
#  cycles near the event horizon and near the surface v = v0"
for i in range(10):
    eps = 0.025 + 0.05 * (i / 10)**0.6
    frac = 0.15 + 0.65 * i / 10
    pt = eh_start + frac * (eh_end - eh_start)
    ps = pt + np.array([eps, -eps])   # offset perpendicular to horizon
    pe = ps + np.array([0.5, 0.5])    # extend at 45 degrees (null)
    ax.plot([ps[0], pe[0]], [ps[1], pe[1]],
            color=PHASE_COL, linewidth=0.5, alpha=0.1 + 0.12 * (1 - i/10))

# --- Full geodesic path gamma (faint guide) ---
ax.plot(path[:, 0], path[:, 1], color=GEODESIC_COL, linewidth=1.5,
        alpha=0.2, linestyle=':')
ax.text(0.65, 1.15, r'$\gamma$', fontsize=20, color=GEODESIC_COL,
        fontweight='bold', alpha=0.5)

# --- v = v0 marker on J^- ---
ax.plot(*v0_pt, 'o', color=PHASE_COL, markersize=10, zorder=5)
ax.text(v0_pt[0] + 0.1, v0_pt[1] - 0.08, r'$v\!=\!v_0$',
        fontsize=13, color=PHASE_COL, fontweight='bold')

# --- Legend ---
la_p = mpatches.Patch(color=LA_COL, label=r'$l^a$ (tangent to $\gamma$)')
na_p = mpatches.Patch(color=NA_COL, label=r'$n^a$ (parallel transported)')
ax.legend(handles=[la_p, na_p], loc='lower right', fontsize=11,
          facecolor=BG, edgecolor=GRID_COL, labelcolor=TEXT, framealpha=0.9)


# ================================================================
# RIGHT PANEL: Physics explanation (updated each frame)
# ================================================================
ax_info.set_facecolor(BG)
ax_info.set_xlim(0, 1)
ax_info.set_ylim(0, 1)
ax_info.axis('off')
ax_info.set_title("What's Happening (with paper references)",
                   fontsize=14, color=TEXT, pad=8)


# ================================================================
# ANIMATED ELEMENTS (created once, updated per frame)
# ================================================================

# The white dot marking current position on gamma
dot, = ax.plot([], [], 'o', color='white', markersize=10, zorder=10)

# Green trail showing the path already traversed
trail, = ax.plot([], [], color=GEODESIC_COL, linewidth=3, alpha=0.7, zorder=4)

# l^a arrow (blue): tangent to gamma at the current point
la_arrow, = ax.plot([], [], color=LA_COL, linewidth=3, zorder=9,
                     solid_capstyle='round')
la_head, = ax.plot([], [], marker='>', color=LA_COL, markersize=10, zorder=9)

# n^a arrow (red): the parallel-transported vector — THE KEY OBJECT
na_arrow, = ax.plot([], [], color=NA_COL, linewidth=3, zorder=9,
                     solid_capstyle='round')
na_head, = ax.plot([], [], marker='>', color=NA_COL, markersize=10, zorder=9)

# -epsilon * n^a arrow (yellow dashed): the displacement to the phase surface
eps_arrow, = ax.plot([], [], color=PHASE_COL, linewidth=2, linestyle='--',
                      zorder=8)

# Right-panel text elements (updated per frame)
info_title = ax_info.text(0.5, 0.92, '', fontsize=16, color=GEODESIC_COL,
                           ha='center', fontweight='bold')
info_body = ax_info.text(0.5, 0.75, '', fontsize=12, color=TEXT,
                          ha='center', va='top', linespacing=1.8)
info_formula = ax_info.text(0.5, 0.28, '', fontsize=14, color=PHASE_COL,
                             ha='center', va='top',
                             bbox=dict(boxstyle='round,pad=0.5',
                                       facecolor='#161b28',
                                       edgecolor=PHASE_COL, alpha=0.9))
info_progress = ax_info.text(0.5, 0.05, '', fontsize=10, color=GRID_COL,
                              ha='center')

# Progress bar
ax_info.plot([0.1, 0.9], [0.12, 0.12], color=GRID_COL, linewidth=4)
progress_bar, = ax_info.plot([], [], color=GEODESIC_COL, linewidth=4)


# ================================================================
# INFO TEXT FOR EACH STAGE
# ================================================================
def get_info_text(t_frac):
    """
    Return (title, body, formula) strings for the right panel,
    with references to specific equations and pages in the paper.
    """
    if t_frac < SEG1_FRAC:
        # STAGE 1: On the event horizon
        title = "ON THE EVENT HORIZON"
        body = (
            r"$l^a$: tangent to horizon (outgoing null)" "\n"
            r"$n^a$: future-directed, ingoing null" "\n"
            r"normalized so $l_a\, n^a = -1$" "\n\n"
            r"$-\epsilon\, n^a$ connects the horizon" "\n"
            "to a nearby surface of constant $u$" "\n"
            r"(= constant phase of $p_\omega$)" "\n\n"
            "[Paper: p. 209, below Eq. 2.16]"
        )
        formula = (
            r"Eq. 2.16:  $\lambda = -C\, e^{-\kappa u}$"
            "\n\n"
            r"Phase $= -\frac{\omega}{\kappa}"
            r"\left(\ln\epsilon - \ln C\right)$"
        )

    elif t_frac < SEG2_FRAC:
        # STAGE 2: Through the collapsing body
        s = (t_frac - SEG1_FRAC) / (SEG2_FRAC - SEG1_FRAC)
        title = "THROUGH THE COLLAPSING BODY"
        body = (
            "Geometric optics approximation\n"
            r"(effective frequency $\omega_{\mathrm{eff}} \gg 1$"
            "\ndue to extreme blue-shift)" "\n\n"
            r"$n^a$ parallel transported along $\gamma$:" "\n"
            "smoothly rotating from ingoing null\n"
            r"toward the $K^a$ direction" "\n\n"
            f"Rotation: {s*100:.0f}%   "
            "[Paper: p. 209, geometric optics]"
        )
        formula = (
            r"$-\epsilon\, n^a$ still connects $\gamma$"
            "\n"
            "to the SAME surface of constant phase"
            "\n\n"
            "(parallel transport preserves\n"
            "the phase-surface connection)"
        )

    else:
        # STAGE 3: On J^-
        title = r"ON $\mathscr{J}^-$ (PAST NULL INFINITY)"
        body = (
            r"$n^a$ is now $\parallel$ to $K^a$" "\n"
            "(time-translation Killing vector)" "\n\n"
            r"$-\epsilon\, n^a$ = displacement in $v$" "\n"
            r"(advanced time along $\mathscr{J}^-$)" "\n\n"
            r"Spatial $\epsilon$ became temporal $(v_0 - v)$!" "\n\n"
            r"[Paper: p. 209, Eq. 2.17$-$2.18]"
        )
        formula = (
            r"Eq. 2.18:  $p_\omega^{(2)} \sim$"
            r" $e^{-i(\omega/\kappa)\,\ln(v_0 - v)}$"
            "\n\n"
            r"$\Rightarrow$ Planck spectrum"
            r" with $T = \frac{\kappa}{2\pi}$"
            "\n"
            "[Eq. 2.29, p. 211]"
        )

    return title, body, formula


# ================================================================
# ARROW DRAWING HELPER
# ================================================================
def get_arrow_end(origin, direction, scale=ARROW_SCALE):
    """Compute endpoint of an arrow from origin in the given direction."""
    d = np.array(direction, dtype=float)
    d = d / np.linalg.norm(d)
    return origin + scale * d


# ================================================================
# ANIMATION FUNCTIONS
# ================================================================
def init():
    """Initialize all animated elements to empty state."""
    dot.set_data([], [])
    trail.set_data([], [])
    la_arrow.set_data([], [])
    la_head.set_data([], [])
    na_arrow.set_data([], [])
    na_head.set_data([], [])
    eps_arrow.set_data([], [])
    progress_bar.set_data([], [])
    info_title.set_text('')
    info_body.set_text('')
    info_formula.set_text('')
    info_progress.set_text('')
    return (dot, trail, la_arrow, la_head, na_arrow, na_head,
            eps_arrow, progress_bar, info_title, info_body,
            info_formula, info_progress)


def animate(frame):
    """
    Update all animated elements for a single frame.

    The animation includes pause frames at the start and end so the
    viewer can see the initial and final states clearly.
    """
    total = N_frames + 2 * PAUSE_FRAMES

    # Handle pause frames at start and end
    if frame < PAUSE_FRAMES:
        idx = 0
    elif frame >= total - PAUSE_FRAMES:
        idx = N_frames - 1
    else:
        idx = frame - PAUSE_FRAMES

    idx = min(idx, N_frames - 1)
    t_frac = idx / (N_frames - 1)

    # Current position and vectors
    pos = path[idx]
    la_dir, na_dir = compute_vectors(t_frac)

    # --- Update Penrose diagram elements ---

    # White dot at current position
    dot.set_data([pos[0]], [pos[1]])

    # Green trail showing path traversed so far
    trail.set_data(path[:idx+1, 0], path[:idx+1, 1])

    # l^a arrow (blue)
    la_end = get_arrow_end(pos, la_dir)
    la_arrow.set_data([pos[0], la_end[0]], [pos[1], la_end[1]])
    la_head.set_data([la_end[0]], [la_end[1]])
    la_angle = np.degrees(np.arctan2(la_dir[1], la_dir[0]))
    la_head.set_marker((3, 0, la_angle - 90))  # triangle rotated to match

    # n^a arrow (red) — THE KEY THING TO WATCH
    na_end = get_arrow_end(pos, na_dir)
    na_arrow.set_data([pos[0], na_end[0]], [pos[1], na_end[1]])
    na_head.set_data([na_end[0]], [na_end[1]])
    na_angle = np.degrees(np.arctan2(na_dir[1], na_dir[0]))
    na_head.set_marker((3, 0, na_angle - 90))

    # -epsilon * n^a (yellow dashed, opposite to n^a, shorter)
    eps_end = pos - 0.12 * na_dir / np.linalg.norm(na_dir)
    eps_arrow.set_data([pos[0], eps_end[0]], [pos[1], eps_end[1]])

    # --- Update right panel ---

    # Progress bar
    bar_x = 0.1 + 0.8 * t_frac
    progress_bar.set_data([0.1, bar_x], [0.12, 0.12])

    # Info text
    title, body, formula = get_info_text(t_frac)
    info_title.set_text(title)
    info_body.set_text(body)
    info_formula.set_text(formula)

    # Stage label
    if t_frac < SEG1_FRAC:
        stage = "Stage 1/3: Event Horizon"
    elif t_frac < SEG2_FRAC:
        stage = "Stage 2/3: Inside Collapsing Body"
    else:
        stage = r"Stage 3/3: Past Null Infinity $\mathscr{J}^-$"
    info_progress.set_text(stage)

    return (dot, trail, la_arrow, la_head, na_arrow, na_head,
            eps_arrow, progress_bar, info_title, info_body,
            info_formula, info_progress)


# ================================================================
# CREATE AND SAVE ANIMATION
# ================================================================
total_frames = N_frames + 2 * PAUSE_FRAMES

anim = animation.FuncAnimation(
    fig, animate, init_func=init,
    frames=total_frames,
    interval=FRAME_DURATION_MS,
    blit=False, repeat=True
)

# Save using PillowWriter
print(f"Rendering {total_frames} frames to: {OUTPUT_GIF}")
print("(This takes about a minute...)")

from matplotlib.animation import PillowWriter
writer = PillowWriter(fps=FPS)
anim.save(str(OUTPUT_GIF), writer=writer, dpi=DPI,
          savefig_kwargs={'facecolor': BG})

# Fix GIF frame duration (matplotlib's PillowWriter sometimes gets it wrong)
from PIL import Image
im = Image.open(str(OUTPUT_GIF))
frames = []
try:
    while True:
        frames.append(im.copy())
        im.seek(im.tell() + 1)
except EOFError:
    pass
frames[0].save(str(OUTPUT_GIF), save_all=True, append_images=frames[1:],
               duration=FRAME_DURATION_MS, loop=0)

duration_s = len(frames) * FRAME_DURATION_MS / 1000
print(f"\nDone! Saved {len(frames)} frames ({duration_s:.1f}s loop)")
print(f"Output: {OUTPUT_GIF}")
print("\nOpen in a web browser (drag & drop the .gif) or any image viewer.")
