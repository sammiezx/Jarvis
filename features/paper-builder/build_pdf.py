"""
Build the QFT paper as a PDF using fpdf2 + matplotlib (no LaTeX installation needed).
Run:  python build_pdf.py
Output: paper.pdf
"""

import os, tempfile, textwrap
from fpdf import FPDF
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paper.pdf")
TMP = tempfile.mkdtemp()

# ── helpers ──────────────────────────────────────────────────────────────

def render_equation(latex: str, filename: str, fontsize: int = 14, dpi: int = 200) -> str:
    """Render a LaTeX string to a PNG via matplotlib and return the path."""
    path = os.path.join(TMP, filename)
    fig, ax = plt.subplots(figsize=(7, 0.6))
    ax.axis('off')
    ax.text(0.5, 0.5, f"${latex}$", fontsize=fontsize,
            ha='center', va='center', transform=ax.transAxes)
    fig.savefig(path, dpi=dpi, bbox_inches='tight', pad_inches=0.05, transparent=False,
                facecolor='white')
    plt.close(fig)
    return path


def render_display_eq(latex: str, filename: str, fontsize: int = 14, height: float = 0.8, dpi: int = 200) -> str:
    path = os.path.join(TMP, filename)
    fig, ax = plt.subplots(figsize=(7, height))
    ax.axis('off')
    ax.text(0.5, 0.5, f"${latex}$", fontsize=fontsize,
            ha='center', va='center', transform=ax.transAxes)
    fig.savefig(path, dpi=dpi, bbox_inches='tight', pad_inches=0.08, transparent=False,
                facecolor='white')
    plt.close(fig)
    return path


def render_tikz_kruskal(filename: str) -> str:
    """Render the Kruskal schematic."""
    path = os.path.join(TMP, filename)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.set_xlim(-3.5, 4)
    ax.set_ylim(-1, 5)
    ax.axis('off')
    # Horizon & Singularity
    ax.plot([-3, 3], [0, 0], 'k-', lw=2)
    ax.text(3.1, 0, 'Horizon', fontsize=10, va='center')
    ax.plot([-3, 3], [4, 4], 'k-', lw=2)
    ax.text(3.1, 4, 'Singularity', fontsize=10, va='center')
    # Arrows
    ax.annotate('', xy=(0, 0.5), xytext=(0, -0.5),
                arrowprops=dict(arrowstyle='->', color='blue', lw=2))
    ax.text(-1.2, 0, r'$v<v_h$, PW', fontsize=10, color='blue')
    ax.annotate('', xy=(0, 3.5), xytext=(0, 0.5),
                arrowprops=dict(arrowstyle='->', color='red', lw=2))
    ax.text(-1.2, 2, r'$v>v_h$, QW', fontsize=10, color='red')
    ax.text(-2.5, -0.5, 'Past Infinity', fontsize=9)
    ax.text(-2.5, 4.4, 'Future Singularity', fontsize=9)
    fig.savefig(path, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path


def render_stress_plot(filename: str) -> str:
    path = os.path.join(TMP, filename)
    fig, ax = plt.subplots(figsize=(5, 3))
    U = np.linspace(0.5, 5.5, 300)
    ax.plot(U, 2 / U**2, 'r-', lw=2)
    ax.axvline(0.5, ls='--', color='gray', lw=1)
    ax.text(0.55, 7, 'Singularity', fontsize=8, color='gray')
    ax.text(4, 3.5, r'$\sim 1/U^2$', fontsize=12, color='red')
    ax.set_xlabel(r'$U$', fontsize=12)
    ax.set_ylabel(r'$\langle T_{UU} \rangle$', fontsize=12)
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 9)
    fig.savefig(path, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path


def render_particle_plot(filename: str) -> str:
    path = os.path.join(TMP, filename)
    fig, ax = plt.subplots(figsize=(5, 3))
    U = np.linspace(0.2, 4, 300)
    ax.plot(U, 1 / U**2, 'r-', lw=2)
    ax.text(3, 3, r'Divergence near $U \to 0$', fontsize=10)
    ax.set_xlabel(r'$U$', fontsize=12)
    ax.set_ylabel(r'$N_\omega$', fontsize=12)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5)
    fig.savefig(path, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path


# ── Pre-render all equations ─────────────────────────────────────────────

eqs = {
    "eq1": r"\phi = \int_0^\infty d\omega \left( a_\omega f_\omega + a_\omega^\dagger f_\omega^* \right)",
    "eq2": r"\phi = \int_0^\infty d\omega \left( b_\omega h_\omega + b_\omega^\dagger h_\omega^* \right), \quad h_\omega(U) = \frac{1}{\sqrt{4\pi \omega}}\, e^{-i \omega U}",
    "eq3": r"V \mapsto \frac{1}{U}, \quad g(1/U) = U^{i\omega'/\kappa}",
    "eq4": r"g(1/U) = \int_0^\infty d\omega \left( \alpha_{\omega\omega'}\, h_\omega(U) + \beta_{\omega\omega'}\, h_\omega^*(U) \right)",
    "eq5": r"\beta_{\omega\omega'} = -\langle h_\omega^*,\, g(1/U)\rangle = -i\!\int_0^\infty \!dU \left( h_\omega\, \partial_U g(1/U) - g(1/U)\, \partial_U h_\omega \right)",
    "eq6a": r"\partial_U h_\omega = -i\omega \frac{1}{\sqrt{4\pi\omega}}\, e^{-i\omega U}",
    "eq6b": r"\partial_U g(1/U) = \frac{i\omega'}{\kappa}\, U^{i\omega'/\kappa - 1}",
    "eq7": r"|\beta_{\omega\omega'}|^2 = \frac{\omega'}{\omega\,\kappa}\;\frac{1}{\sinh(\pi\omega'/\kappa)}",
    "eq8": r"\langle T_{UU}\rangle = \int_0^\infty d\omega\;\frac{\omega}{4\pi}\int_0^\infty d\omega'\;|\beta_{\omega\omega'}|^2",
    "eq9": r"\langle T_{UU}\rangle \sim \frac{1}{U^2}",
    "eq10": r"N_\omega = \int_0^\infty d\omega'\;|\beta_{\omega\omega'}|^2 \sim \int_0^{1/U} d\omega'\;\frac{1}{\sinh(\pi\omega'/\kappa)}",
}

print("Rendering equations...")
eq_imgs = {}
for name, latex in eqs.items():
    h = 1.0 if name in ("eq2", "eq4", "eq5") else 0.8
    eq_imgs[name] = render_display_eq(latex, f"{name}.png", height=h)

print("Rendering figures...")
fig_kruskal = render_tikz_kruskal("fig_kruskal.png")
fig_stress  = render_stress_plot("fig_stress.png")
fig_particle = render_particle_plot("fig_particle.png")

# ── Build PDF ────────────────────────────────────────────────────────────

class Paper(FPDF):
    def header(self):
        pass  # no running header

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')

    def section_title(self, num, title):
        self.ln(6)
        self.set_font('Helvetica', 'B', 13)
        self.cell(0, 8, f"{num}  {title}", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def subsection_title(self, num, title):
        self.ln(4)
        self.set_font('Helvetica', 'B', 11)
        self.cell(0, 7, f"{num}  {title}", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font('Helvetica', '', 10.5)
        self.multi_cell(0, 5.5, text)
        self.ln(1)

    def add_equation(self, img_path, w=140):
        img_x = (self.w - w) / 2
        # Check if we need a new page
        if self.get_y() + 25 > self.h - 30:
            self.add_page()
        self.image(img_path, x=img_x, w=w)
        self.ln(4)

    def add_figure(self, img_path, caption, w=100):
        img_x = (self.w - w) / 2
        if self.get_y() + 80 > self.h - 30:
            self.add_page()
        self.image(img_path, x=img_x, w=w)
        self.ln(2)
        self.set_font('Helvetica', 'I', 9)
        self.multi_cell(0, 4.5, caption, align='C')
        self.ln(4)


pdf = Paper()
pdf.set_auto_page_break(auto=True, margin=25)
pdf.add_page()

# ── Title ──
pdf.set_font('Helvetica', 'B', 16)
pdf.multi_cell(0, 8, "Tracing Scalar Fields Beyond the Event Horizon:\nBogoliubov Transformations and Divergent Stress-Energy Inside Black Holes", align='C')
pdf.ln(4)

pdf.set_font('Helvetica', '', 11)
pdf.cell(0, 6, "Sameer Pant", align='C', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('Helvetica', 'I', 9)
pdf.cell(0, 5, "Email: sameerpantz@gmail.com", align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
pdf.set_font('Helvetica', '', 10)
pdf.cell(0, 5, "April 3, 2026", align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(6)

# ── Abstract ──
pdf.set_font('Helvetica', 'B', 11)
pdf.cell(0, 7, "Abstract", align='C', new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
pdf.set_font('Helvetica', 'I', 10)
pdf.multi_cell(0, 5, textwrap.dedent("""\
We extend the analysis of scalar fields in black hole spacetimes beyond the event horizon \
using Kruskal coordinates. By tracing modes that fall into the singularity and expanding them \
in a suitable interior basis, we explicitly compute the Bogoliubov coefficients connecting past \
null infinity modes to interior modes. This construction allows us to calculate the expectation \
value of the stress-energy tensor inside the black hole and demonstrates the divergence near \
the singularity. Our approach generalizes the Hawking radiation framework to probe the interior \
semiclassical structure, providing insights into unitarity, high-frequency behavior, and the \
local geometry of the black hole interior."""))
pdf.ln(4)

# ── 1. Introduction ──
pdf.section_title("1", "Introduction")
pdf.body_text(
"The study of quantum fields in black hole spacetimes has historically focused on radiation "
"observed at future null infinity, leading to the seminal result of Hawking [1]. However, "
"the behavior of quantum fields inside the horizon remains less explored. In this work, we "
"systematically extend the field analysis beyond the event horizon, mapping past infinity "
"modes to the interior and computing the resulting Bogoliubov transformation."
)
pdf.body_text(
"We adopt Kruskal coordinates to remove coordinate singularities at the horizon and define "
"a complete set of interior modes. This allows a rigorous treatment of fields that terminate "
"at the singularity."
)

# ── 2. Scalar Field Expansion ──
pdf.section_title("2", "Scalar Field Expansion Outside and Inside the Black Hole")
pdf.subsection_title("2.1", "Exterior Field Modes")
pdf.body_text(
"Outside the black hole, along future null infinity, the scalar field can be expanded as"
)
pdf.add_equation(eq_imgs["eq1"])
pdf.body_text(
"where the f are positive-frequency outgoing modes, and a and a-dagger are the usual "
"annihilation and creation operators."
)

pdf.subsection_title("2.2", "Interior Field Modes")
pdf.body_text(
"Inside the horizon, along the ingoing null coordinate U in Kruskal coordinates, we define"
)
pdf.add_equation(eq_imgs["eq2"])

# ── 3. Mode Mapping ──
pdf.section_title("3", "Mode Mapping via V -> 1/U")
pdf.body_text(
"To connect past null infinity modes g(V) to interior modes, we use"
)
pdf.add_equation(eq_imgs["eq3"])
pdf.body_text(
"This nontrivial mapping allows us to define a Bogoliubov transformation:"
)
pdf.add_equation(eq_imgs["eq4"])
pdf.body_text(
"where alpha and beta are the Bogoliubov coefficients."
)

# Kruskal figure
pdf.add_figure(fig_kruskal,
    "Figure 1: Schematic of Kruskal coordinates. Modes with v < v_h propagate to future "
    "infinity (PW), whereas modes with v > v_h fall into the singularity (QW).", w=90)

# ── 4. Bogoliubov Coefficients ──
pdf.section_title("4", "Computation of Bogoliubov Coefficients")
pdf.subsection_title("4.1", "Definition")
pdf.body_text(
"The coefficients are computed via the Klein-Gordon inner product:"
)
pdf.add_equation(eq_imgs["eq5"])

pdf.subsection_title("4.2", "Explicit Evaluation")
pdf.body_text("We find:")
pdf.add_equation(eq_imgs["eq6a"])
pdf.add_equation(eq_imgs["eq6b"])
pdf.body_text("The integral reduces to")
pdf.add_equation(eq_imgs["eq7"])

# ── 5. Stress-Energy ──
pdf.section_title("5", "Stress-Energy Tensor Inside the Black Hole")
pdf.body_text(
"The expectation value of the null component of the stress-energy tensor is"
)
pdf.add_equation(eq_imgs["eq8"])
pdf.body_text(
"Introducing a high-frequency cutoff, we find"
)
pdf.add_equation(eq_imgs["eq9"])

pdf.add_figure(fig_stress,
    "Figure 2: Stress-energy tensor inside the black hole as a function of Kruskal "
    "coordinate U. Divergence occurs as U -> 0 near the singularity.", w=100)

# ── 6. Particle Content ──
pdf.section_title("6", "Particle Content Near the Singularity")
pdf.body_text(
"The local particle number density diverges due to high-frequency modes:"
)
pdf.add_equation(eq_imgs["eq10"])

pdf.add_figure(fig_particle,
    "Figure 3: Particle number density increases sharply as modes approach the "
    "singularity (U -> 0).", w=100)

# ── 7. Discussion ──
pdf.section_title("7", "Discussion")
bullets = [
    "This approach generalizes Hawking radiation analysis to the black hole interior.",
    "The Bogoliubov transformation preserves unitarity, while local energy diverges near the singularity.",
    "The divergence is geometric and dominated by high-frequency modes.",
    "Future work: include backreaction and explore holographic connections.",
]
pdf.set_font('Helvetica', '', 10.5)
for b in bullets:
    pdf.cell(8)
    pdf.cell(0, 6, f"-  {b}", new_x="LMARGIN", new_y="NEXT")
pdf.ln(4)

# ── 8. Conclusion ──
pdf.section_title("8", "Conclusion")
pdf.body_text(
"We have traced scalar field modes beyond the horizon using Kruskal coordinates, computed "
"explicit Bogoliubov coefficients, and demonstrated the divergent stress-energy at the "
"singularity. This provides a rigorous semiclassical description of black hole interiors "
"and opens pathways for further quantum field theoretic studies inside black holes."
)

# ── Acknowledgments ──
pdf.ln(4)
pdf.set_font('Helvetica', 'B', 13)
pdf.cell(0, 8, "Acknowledgments", new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
pdf.body_text(
"The author thanks Leonard Susskind for inspiring work on black hole physics."
)

# ── References ──
pdf.ln(2)
pdf.set_font('Helvetica', 'B', 13)
pdf.cell(0, 8, "References", new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
refs = [
    "[1] S. W. Hawking, Particle Creation by Black Holes, Commun. Math. Phys. 43, 199 (1975).",
    "[2] N. D. Birrell and P. C. W. Davies, Quantum Fields in Curved Space, Cambridge University Press (1982).",
    "[3] W. G. Unruh, Notes on Black Hole Evaporation, Phys. Rev. D 14, 870 (1976).",
]
pdf.set_font('Helvetica', '', 10)
for r in refs:
    pdf.multi_cell(0, 5, r)
    pdf.ln(1)

# ── Save ──
pdf.output(OUT)
print(f"\nDone! PDF saved to:\n  {OUT}")
