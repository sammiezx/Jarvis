"""
Visualization: Parallel Transport of n^a in Hawking's Black Hole Radiation

Shows how the null vector n^a transforms as it is parallel transported along
the null geodesic gamma from the event horizon through the collapsing body
to past null infinity J^-.

Key insight: n^a starts as a "spatial" displacement from the horizon and
becomes a "temporal" displacement along J^-. This is what produces the
logarithmic phase -(omega/kappa)*ln(v0 - v) and hence the thermal spectrum.

Reference: "Particle Creation by Black Holes", S.W. Hawking (1975), Section 2

Requirements: numpy, matplotlib
Run: python hawking_parallel_transport.py
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ================================================================
# COLOR SCHEME (dark theme)
# ================================================================
BG = '#0d1117'
TEXT = '#e6edf3'
HORIZON_COL = '#ff6b35'
GEODESIC_COL = '#00ff88'
NA_COL = '#ff3366'
LA_COL = '#58a6ff'
PHASE_COL = '#ffcc00'
BODY_COL = '#3d4466'
SING_COL = '#ff4444'
JMINUS_COL = '#8b9fcc'
JPLUS_COL = '#7dcc8b'
GRID_COL = '#21262d'

# ================================================================
# FIGURE: 2 rows x 2 cols (left column = tall Penrose diagram)
# ================================================================
fig = plt.figure(figsize=(22, 11), facecolor=BG)
fig.suptitle(
    r"Parallel Transport of $n^a$ Along $\gamma$  —  Hawking (1975) §2",
    fontsize=17, fontweight='bold', color=TEXT, y=0.98
)

# Left: Penrose diagram (spans both rows)
ax_pen = fig.add_axes([0.01, 0.05, 0.44, 0.88])
# Top-right: Phase on J^-
ax_phase = fig.add_axes([0.52, 0.55, 0.45, 0.37])
# Bottom-right: Thermal spectrum
ax_spec = fig.add_axes([0.52, 0.07, 0.45, 0.37])

for ax in [ax_pen, ax_phase, ax_spec]:
    ax.set_facecolor(BG)
    ax.tick_params(colors=TEXT, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(GRID_COL)

# ================================================================
# PANEL 1: PENROSE DIAGRAM
# ================================================================
ax = ax_pen
ax.set_xlim(-0.25, 1.75)
ax.set_ylim(-0.2, 2.55)
ax.set_aspect('equal')
ax.axis('off')
ax.set_title("Penrose Diagram  (Gravitational Collapse)",
             fontsize=13, color=TEXT, pad=10)

# --- Key vertices ---
i_minus = np.array([0.2, 0.0])
i_zero  = np.array([1.4, 1.2])
i_plus  = np.array([0.2, 2.4])

# --- J^- : from i^- to i^0 (45 degrees) ---
ax.plot([i_minus[0], i_zero[0]], [i_minus[1], i_zero[1]],
        color=JMINUS_COL, linewidth=2.5)
ax.text(1.05, 0.35, r'$\mathscr{J}^-$', fontsize=18, color=JMINUS_COL,
        style='italic')

# --- J^+ : from i^0 to i^+ (45 degrees up-left) ---
ax.plot([i_zero[0], i_plus[0]], [i_zero[1], i_plus[1]],
        color=JPLUS_COL, linewidth=2.5)
ax.text(1.05, 2.0, r'$\mathscr{J}^+$', fontsize=18, color=JPLUS_COL,
        style='italic')

# --- r=0 origin (vertical dashed line on left) ---
ax.plot([0, 0], [0, 1.5], color='#555588', linewidth=2, linestyle='--')
ax.text(-0.12, 0.7, r'$r\!=\!0$', fontsize=10, color='#555588',
        rotation=90, ha='center', va='center')

# --- Singularity (spacelike, jagged, at top) ---
sing_x = np.linspace(0, 0.65, 120)
sing_y = 2.0 + 0.55 * (sing_x / 0.65)
jag = 0.025 * np.sin(35 * sing_x)
ax.plot(sing_x, sing_y + jag, color=SING_COL, linewidth=2.5)
ax.text(0.18, 2.45, 'singularity', fontsize=10, color=SING_COL)

# --- Labels ---
ax.text(i_minus[0], -0.12, r'$i^-$', fontsize=12, color=TEXT, ha='center')
ax.text(i_zero[0] + 0.1, i_zero[1], r'$i^0$', fontsize=12, color=TEXT)
ax.text(i_plus[0], i_plus[1] + 0.08, r'$i^+$', fontsize=12, color=TEXT,
        ha='center')

# --- Collapsing body surface (timelike curve) ---
bt = np.linspace(0, 1, 60)
bx = 0.28 + 0.15 * np.sin(np.pi * bt) - 0.18 * bt**2
by = 0.1 + 1.9 * bt
ax.fill_betweenx(by, 0, bx, color=BODY_COL, alpha=0.25)
ax.plot(bx, by, color='#7788aa', linewidth=2.2)
ax.text(0.06, 1.0, 'collapsing\n   body', fontsize=9, color='#8899bb',
        ha='center', style='italic')

# --- Event horizon (45-degree null line) ---
eh_start = np.array([0.26, 1.05])
eh_mid   = eh_start + np.array([0.35, 0.35])
eh_end   = eh_start + np.array([0.65, 0.65])
ax.plot([eh_start[0], eh_end[0]], [eh_start[1], eh_end[1]],
        color=HORIZON_COL, linewidth=2.5)
ax.text(0.75, 1.3, 'event\nhorizon', fontsize=10, color=HORIZON_COL,
        style='italic')

# --- Surfaces of constant phase (outgoing null rays piling up) ---
for i in range(10):
    eps = 0.025 + 0.05 * (i / 10)**0.6
    frac = 0.15 + 0.65 * i / 10
    pt = eh_start + frac * (eh_end - eh_start)
    ps = pt + np.array([eps, -eps])  # offset outward from horizon
    pe = ps + np.array([0.5, 0.5])
    alpha = 0.08 + 0.15 * (1 - i / 10)
    ax.plot([ps[0], pe[0]], [ps[1], pe[1]],
            color=PHASE_COL, linewidth=0.6, alpha=alpha)

ax.text(1.15, 1.65, 'constant-phase\nsurfaces pile up',
        fontsize=7, color=PHASE_COL, alpha=0.6, ha='center', style='italic')

# --- THE NULL GEODESIC gamma ---
# On the horizon (future direction, shown as the horizon line itself)
# Extended backward: from eh_start through body to r=0, then to J^-

# Bounce point at r=0
bounce = np.array([0.0, eh_start[1] - eh_start[0]])

# v0 point on J^-
v0_frac = 0.55
v0_pt = i_minus + v0_frac * (i_zero - i_minus)

# Draw gamma segments
# On horizon
ax.plot([eh_start[0], eh_end[0]], [eh_start[1], eh_end[1]],
        color=GEODESIC_COL, linewidth=3.5, alpha=0.9, zorder=3)

# Backward through body to r=0
ax.plot([eh_start[0], bounce[0]], [eh_start[1], bounce[1]],
        color=GEODESIC_COL, linewidth=3, alpha=0.6, linestyle='--', zorder=3)

# From bounce to J^- at v0
ax.plot([bounce[0], v0_pt[0]], [bounce[1], v0_pt[1]],
        color=GEODESIC_COL, linewidth=3, alpha=0.6, linestyle='--', zorder=3)

ax.text(0.68, 1.15, r'$\gamma$', fontsize=20, color=GEODESIC_COL,
        fontweight='bold')

# Mark v0
ax.plot(v0_pt[0], v0_pt[1], 'o', color=PHASE_COL, markersize=10, zorder=5)
ax.text(v0_pt[0] + 0.1, v0_pt[1] - 0.08, r'$v\!=\!v_0$', fontsize=13,
        color=PHASE_COL, fontweight='bold')


# --- VECTORS l^a and n^a at key points ---
def draw_vec(ax, origin, direction, color, scale=0.14, lw=2.5):
    d = np.array(direction, dtype=float)
    d = d / np.linalg.norm(d)
    end = origin + scale * d
    ax.annotate('', xy=end, xytext=origin,
                arrowprops=dict(arrowstyle='->', color=color, lw=lw,
                                mutation_scale=18),
                zorder=6)
    return end


# Point A: On the event horizon (mid-point)
pA = eh_start + 0.45 * (eh_end - eh_start)
ax.plot(*pA, 'o', color='white', markersize=6, zorder=7)
ax.text(pA[0] - 0.01, pA[1] + 0.1, 'A', fontsize=11, color='white',
        fontweight='bold', ha='center')
draw_vec(ax, pA, [1, 1], LA_COL, scale=0.16)       # l^a along horizon
draw_vec(ax, pA, [-1, 1], NA_COL, scale=0.16)       # n^a ingoing

# Point B: Near horizon start (entering body)
pB = eh_start + np.array([-0.02, -0.02])
ax.plot(*pB, 'o', color='white', markersize=6, zorder=7)
ax.text(pB[0] + 0.1, pB[1] + 0.08, 'B', fontsize=11, color='white',
        fontweight='bold', ha='center')
draw_vec(ax, pB, [1, 1], LA_COL, scale=0.13)
draw_vec(ax, pB, [-1, 1], NA_COL, scale=0.13)

# Point C: Inside the body (heading to r=0)
pC = 0.5 * eh_start + 0.5 * bounce
ax.plot(*pC, 'o', color='white', markersize=6, zorder=7)
ax.text(pC[0] + 0.1, pC[1] + 0.03, 'C', fontsize=11, color='white',
        fontweight='bold', ha='center')
draw_vec(ax, pC, [-1, -1], LA_COL, scale=0.13)      # tangent (backward)
draw_vec(ax, pC, [-0.3, 1], NA_COL, scale=0.13)     # n^a rotating

# Point D: Near r=0 bounce
pD = bounce + np.array([0.05, 0.04])
ax.plot(*pD, 'o', color='white', markersize=6, zorder=7)
ax.text(pD[0] - 0.1, pD[1] + 0.08, 'D', fontsize=11, color='white',
        fontweight='bold', ha='center')
draw_vec(ax, pD, [0.5, -1], LA_COL, scale=0.13)
draw_vec(ax, pD, [0.5, 1], NA_COL, scale=0.13)      # n^a turning upward

# Point E: Heading toward J^-
pE = 0.45 * bounce + 0.55 * v0_pt
jm_dir = (i_zero - i_minus)
jm_dir = jm_dir / np.linalg.norm(jm_dir)
ax.plot(*pE, 'o', color='white', markersize=6, zorder=7)
ax.text(pE[0] + 0.0, pE[1] + 0.12, 'E', fontsize=11, color='white',
        fontweight='bold', ha='center')
draw_vec(ax, pE, [1, -1], LA_COL, scale=0.13)
draw_vec(ax, pE, jm_dir, NA_COL, scale=0.13)         # n^a ~ along J^-

# Point F: At v0 on J^-
pF = v0_pt - 0.08 * jm_dir
ax.plot(*pF, 'o', color='white', markersize=6, zorder=7)
ax.text(pF[0] - 0.08, pF[1] + 0.1, 'F', fontsize=11, color='white',
        fontweight='bold', ha='center')
draw_vec(ax, pF, [1, -1], LA_COL, scale=0.13)
draw_vec(ax, pF, jm_dir, NA_COL, scale=0.15)          # n^a || K^a

# --- Annotation boxes ---
ax.annotate(
    r'$n^a$: ingoing null' '\n'
    r'$-\epsilon n^a$ connects to' '\n'
    r'surface of constant $u$' '\n'
    r'phase $= -\frac{\omega}{\kappa}\ln\epsilon$',
    xy=pA, xytext=(1.2, 0.85),
    fontsize=9, color=TEXT, ha='center',
    bbox=dict(boxstyle='round,pad=0.35', facecolor='#161b28',
              edgecolor=NA_COL, alpha=0.95),
    arrowprops=dict(arrowstyle='->', color=NA_COL, lw=1.3))

ax.annotate(
    r'$n^a \parallel K^a$' '\n'
    r'$-\epsilon n^a$ = displacement in $v$' '\n'
    r'phase $= -\frac{\omega}{\kappa}\ln(v_0\!-\!v)$',
    xy=pF, xytext=(1.15, 0.2),
    fontsize=9, color=TEXT, ha='center',
    bbox=dict(boxstyle='round,pad=0.35', facecolor='#161b28',
              edgecolor=PHASE_COL, alpha=0.95),
    arrowprops=dict(arrowstyle='->', color=PHASE_COL, lw=1.3))

# Explanation of the transformation through the body
ax.text(-0.15, 0.2,
        'Through the body:\n'
        r'geometric optics ($\omega_{\mathrm{eff}} \gg 1$)' '\n'
        r'$n^a$ rotates smoothly' '\n'
        'from "spatial" to "temporal"',
        fontsize=8, color='#aabbcc', ha='left', va='top',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#161b28',
                  edgecolor='#555577', alpha=0.85))

# --- Vector legend ---
la_patch = mpatches.Patch(color=LA_COL,
                          label=r'$l^a$ (tangent to $\gamma$)')
na_patch = mpatches.Patch(color=NA_COL,
                          label=r'$n^a$ (parallel transported)')
ax.legend(handles=[la_patch, na_patch], loc='lower right', fontsize=10,
          facecolor=BG, edgecolor=GRID_COL, labelcolor=TEXT,
          framealpha=0.9)

# ================================================================
# PANEL 2: PHASE OF p^(2) ON J^-
# ================================================================
ax2 = ax_phase
ax2.set_title(
    r"Waveform $p_\omega^{(2)}$ on $\mathscr{J}^-$ near $v = v_0$",
    fontsize=13, color=TEXT, pad=10)

v0 = 1.0
kappa = 0.25
omega = 2.0

v = np.linspace(v0 - 0.98, v0 - 1e-4, 8000)
phase = -(omega / kappa) * np.log(v0 - v)
amp = 1.0 / np.sqrt(np.abs(v0 - v) + 0.005)
amp = np.clip(amp, 0, 4)
wave = amp * np.cos(phase)
wave = np.clip(wave, -4, 4)

ax2.plot(v, wave, color=PHASE_COL, linewidth=0.7, alpha=0.9)
ax2.axvline(x=v0, color=SING_COL, linewidth=2, linestyle='--', alpha=0.8)
ax2.axhline(y=0, color=GRID_COL, linewidth=0.5)
ax2.axvspan(v0, v0 + 0.3, color=GRID_COL, alpha=0.3)

ax2.text(v0 + 0.04, 2.5, r'$p_\omega^{(2)} = 0$' '\nfor $v > v_0$',
         fontsize=10, color=TEXT, alpha=0.7)
ax2.text(v0 + 0.02, -3.5, r'$v = v_0$', fontsize=13, color=SING_COL,
         fontweight='bold')

ax2.annotate('infinite oscillations\npile up here\n(blue-shift)',
             xy=(v0 - 0.03, 3.5), xytext=(v0 - 0.45, 3.8),
             fontsize=9, color=PHASE_COL,
             arrowprops=dict(arrowstyle='->', color=PHASE_COL, lw=1.2))

ax2.text(0.03, 0.95,
         r'phase $= -\dfrac{\omega}{\kappa}\,\ln(v_0 - v)$'
         '\n\nThis log divergence\n'
         r'$\Rightarrow$ thermal spectrum',
         fontsize=11, color=TEXT, transform=ax2.transAxes, va='top',
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#161b28',
                   edgecolor=PHASE_COL, alpha=0.95))

ax2.set_xlabel(r'advanced time $v$ on $\mathscr{J}^-$', fontsize=11,
               color=TEXT)
ax2.set_ylabel(r'$p_\omega^{(2)}(v)$', fontsize=12, color=TEXT)
ax2.set_xlim(v0 - 1.0, v0 + 0.25)
ax2.set_ylim(-5, 5)

# ================================================================
# PANEL 3: THERMAL SPECTRUM
# ================================================================
ax3 = ax_spec
ax3.set_title("Result: Hawking Thermal Radiation", fontsize=13,
              color=TEXT, pad=10)

kp = 1.0
w = np.linspace(0.02, 5, 400)
Gamma = 1 - np.exp(-2 * w)
N_bose = Gamma / (np.exp(2 * np.pi * w / kp) - 1)
N_fermi = Gamma / (np.exp(2 * np.pi * w / kp) + 1)
N_planck = 1.0 / (np.exp(2 * np.pi * w / kp) - 1)

ax3.fill_between(w, N_bose, alpha=0.15, color=PHASE_COL)
ax3.plot(w, N_bose, color=PHASE_COL, linewidth=2.5,
         label=r'Bosons: $\frac{\Gamma_\omega}{e^{2\pi\omega/\kappa} - 1}$')
ax3.plot(w, N_fermi, color=NA_COL, linewidth=2, linestyle='--',
         label=r'Fermions: $\frac{\Gamma_\omega}{e^{2\pi\omega/\kappa} + 1}$')
ax3.plot(w, N_planck, color=GRID_COL, linewidth=1, linestyle=':',
         alpha=0.4, label=r'Ideal blackbody ($\Gamma\!=\!1$)')

ax3.set_xlabel(r'frequency $\omega$', fontsize=11, color=TEXT)
ax3.set_ylabel(r'$\langle N_\omega \rangle$  (particles per mode)',
               fontsize=11, color=TEXT)
ax3.set_ylim(0, 0.45)
ax3.legend(fontsize=9, facecolor=BG, edgecolor=GRID_COL, labelcolor=TEXT,
           loc='upper right')

ax3.text(0.03, 0.92,
         r'$T_H = \dfrac{\hbar\, \kappa}{2\pi\, k_B\, c}$'
         '\n\n'
         r'Schwarzschild: $\kappa = \dfrac{c^4}{4GM}$'
         '\n\n'
         r'$T_H \approx 6\times 10^{-8}$'
         r'$\left(\dfrac{M_\odot}{M}\right)$ K',
         fontsize=10, color=TEXT, transform=ax3.transAxes, va='top',
         bbox=dict(boxstyle='round,pad=0.4', facecolor='#161b28',
                   edgecolor=HORIZON_COL, alpha=0.95))

# ================================================================
# BOTTOM BANNER: Chain of logic
# ================================================================
fig.text(0.5, 0.005,
         r'$-\epsilon\, n^a$ at horizon (spatial $\epsilon$)'
         r'  $\longrightarrow$  parallel transport through body'
         r'  $\longrightarrow$  $-\epsilon\, n^a$ on $\mathscr{J}^-$'
         r' (temporal $v_0\!-\!v$)'
         r'  $\Rightarrow$  phase $\sim \ln(v_0\!-\!v)$'
         r'  $\Rightarrow$  $|\beta| = e^{-\pi\omega/\kappa}|\alpha|$'
         r'  $\Rightarrow$  Planck spectrum',
         fontsize=10, color=PHASE_COL, ha='center', va='bottom',
         bbox=dict(boxstyle='round,pad=0.3', facecolor='#161b28',
                   edgecolor=PHASE_COL, alpha=0.9))

# Save and show
from pathlib import Path
out_dir = Path(__file__).parent / "output"
out_dir.mkdir(exist_ok=True)
out = out_dir / "penrose_diagram_phase_pileup_and_planck_spectrum.png"
plt.savefig(str(out), dpi=150, facecolor=BG, bbox_inches='tight')
print(f"Saved: {out}")
plt.show()
