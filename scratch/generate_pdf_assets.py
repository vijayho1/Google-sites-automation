"""
Generate high-resolution educational diagrams for the Digital Electronics TWSL Activity PDF.
Creates 5 publication-quality diagrams in assets/generated/
"""

import os
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_DIR = Path("assets/generated")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_and_polygon(x, y, w, h):
    """Generate exact coordinates for standard ANSI AND gate."""
    r = h / 2.0
    w_flat = max(0, w - r)
    theta = np.linspace(-np.pi / 2, np.pi / 2, 50)
    arc_x = (x + w_flat) + r * np.cos(theta)
    arc_y = y + r * np.sin(theta)
    
    # Order: bottom-left (x, y-r) -> bottom-flat (x+w_flat, y-r) -> arc to top-flat (x+w_flat, y+r) -> top-left (x, y+r) -> close
    xs = [x, x + w_flat] + list(arc_x) + [x, x]
    ys = [y - r, y - r] + list(arc_y) + [y + r, y - r]
    return np.column_stack([xs, ys]), x + w_flat + r, y


def make_or_polygon(x, y, w, h):
    """Generate exact coordinates for standard ANSI OR gate."""
    r = h / 2.0
    # Back concave arc from (x, y-r) to (x, y+r)
    t = np.linspace(-1, 1, 40)
    back_x = x + 0.25 * w * (1 - t**2)
    back_y = y + r * t
    
    # Top curved edge from (x, y+r) to (x+w, y)
    t_top = np.linspace(0, 1, 40)
    top_x = (1 - t_top) * x + t_top * (x + w)
    top_y = y + r * (1 - t_top**1.5)
    
    # Bottom curved edge from (x+w, y) to (x, y-r)
    t_bot = np.linspace(0, 1, 40)
    bot_x = (1 - t_bot) * (x + w) + t_bot * x
    bot_y = y - r * (t_bot**1.5)
    
    xs = list(back_x) + list(top_x) + list(bot_x)
    ys = list(back_y) + list(top_y) + list(bot_y)
    return np.column_stack([xs, ys]), x + w, y


def draw_gate(ax, pts, fill_color="#1e293b", edge_color="#38bdf8", zorder=3):
    polygon = patches.Polygon(pts, closed=True, facecolor=fill_color, edgecolor=edge_color, lw=2, zorder=zorder)
    ax.add_patch(polygon)


def draw_and(ax, x, y, w=12, h=10, fill_color="#1e293b", edge_color="#38bdf8"):
    pts, out_x, out_y = make_and_polygon(x, y, w, h)
    draw_gate(ax, pts, fill_color, edge_color)
    return out_x, out_y


def draw_nand(ax, x, y, w=12, h=10, fill_color="#1e293b", edge_color="#38bdf8"):
    pts, out_x, out_y = make_and_polygon(x, y, w, h)
    draw_gate(ax, pts, fill_color, edge_color)
    bubble_r = 0.9
    bubble = patches.Circle((out_x + bubble_r, out_y), bubble_r, facecolor=fill_color, edgecolor=edge_color, lw=2, zorder=4)
    ax.add_patch(bubble)
    return out_x + bubble_r * 2, out_y


def draw_or(ax, x, y, w=13, h=10, fill_color="#1e293b", edge_color="#38bdf8"):
    pts, out_x, out_y = make_or_polygon(x, y, w, h)
    draw_gate(ax, pts, fill_color, edge_color)
    return out_x, out_y


def draw_nor(ax, x, y, w=13, h=10, fill_color="#1e293b", edge_color="#38bdf8"):
    pts, out_x, out_y = make_or_polygon(x, y, w, h)
    draw_gate(ax, pts, fill_color, edge_color)
    bubble_r = 0.9
    bubble = patches.Circle((out_x + bubble_r, out_y), bubble_r, facecolor=fill_color, edgecolor=edge_color, lw=2, zorder=4)
    ax.add_patch(bubble)
    return out_x + bubble_r * 2, out_y


def generate_q1_and_diagram():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=150)
    fig.patch.set_facecolor("#0b1329")
    ax.set_facecolor("#0b1329")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis("off")

    # Header
    ax.text(50, 46, "Q1: MACHINE SAFETY INDICATOR (AND GATE)", color="#38bdf8", fontsize=13, fontweight="bold", ha="center")
    ax.text(50, 42, "Condition: Machine indicator (M) turns ON if both Safety Switch (S) & Start Switch (T) are ON", color="#94a3b8", fontsize=9, ha="center")

    # Inputs
    ax.plot([12, 35], [29, 29], color="#38bdf8", lw=2)
    ax.plot([12, 35], [19, 19], color="#38bdf8", lw=2)
    ax.text(10, 29, "Safety Switch (S)", color="#e2e8f0", fontsize=10, fontweight="bold", va="center", ha="right")
    ax.text(10, 19, "Start Switch (T)", color="#e2e8f0", fontsize=10, fontweight="bold", va="center", ha="right")

    # AND gate
    out_x, out_y = draw_and(ax, 35, 24, w=14, h=14, fill_color="#1e293b", edge_color="#38bdf8")

    # Output wire & Indicator
    ax.plot([out_x, 62], [out_y, out_y], color="#38bdf8", lw=2)
    ax.text(55, out_y + 2.5, "M = S · T", color="#38bdf8", fontsize=9.5, fontweight="bold")

    # Machine Indicator Lamp
    lamp_box = patches.FancyBboxPatch((62, out_y - 6), 26, 12, boxstyle="round,pad=0.8", facecolor="#0369a1", edgecolor="#38bdf8", lw=2)
    ax.add_patch(lamp_box)
    ax.text(75, out_y + 1, "MACHINE INDICATOR", color="#ffffff", fontsize=9, fontweight="bold", ha="center", va="center")
    ax.text(75, out_y - 3, "Output (M) = 1 (ON)", color="#bfdbfe", fontsize=8.5, ha="center", va="center")

    # Truth Table Mini-Card
    table_card = patches.FancyBboxPatch((15, 3), 70, 9, boxstyle="round,pad=0.5", facecolor="#1e293b", edgecolor="#475569", lw=1)
    ax.add_patch(table_card)
    ax.text(18, 7.5, "TRUTH TABLE:", color="#94a3b8", fontsize=8, fontweight="bold", va="center")
    ax.text(32, 7.5, "S=0, T=0 → M=0", color="#cbd5e1", fontsize=8, va="center")
    ax.text(48, 7.5, "S=0, T=1 → M=0", color="#cbd5e1", fontsize=8, va="center")
    ax.text(64, 7.5, "S=1, T=0 → M=0", color="#cbd5e1", fontsize=8, va="center")
    ax.text(80, 7.5, "S=1, T=1 → M=1 [ACTIVE]", color="#4ade80", fontsize=8, fontweight="bold", va="center")

    out_file = OUT_DIR / "and_gate_indicator.png"
    plt.tight_layout()
    plt.savefig(out_file, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"✅ Generated: {out_file}")


def generate_q2_nand_diagram():
    fig, ax = plt.subplots(figsize=(11, 6), dpi=150)
    fig.patch.set_facecolor("#0b1329")
    ax.set_facecolor("#0b1329")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis("off")

    # Header
    ax.text(50, 56, "Q2: UNIVERSAL NAND GATE REALIZATION", color="#38bdf8", fontsize=13, fontweight="bold", ha="center")
    ax.text(50, 52, "Equation: Y = A(B + C) = AB + AC = ((AB)' · (AC)')' using 3 NAND Gates", color="#94a3b8", fontsize=9, ha="center")

    # Inputs A, B, C
    ax.text(8, 43, "Input A", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(8, 35, "Input B", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(8, 17, "Input C", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")

    # Gate 1: G1 = NAND(A, B) at (25, 39)
    ax.plot([10, 25], [43, 43], color="#38bdf8", lw=2)  # A to G1
    ax.plot([10, 25], [35, 35], color="#38bdf8", lw=2)  # B to G1
    g1_out_x, g1_out_y = draw_nand(ax, 25, 39, w=12, h=10)
    ax.text(31, 39, "G1", color="#ffffff", fontsize=9, fontweight="bold", ha="center", va="center")
    ax.text(g1_out_x + 1, g1_out_y + 3, "G1 = (AB)'", color="#93c5fd", fontsize=8.5, fontweight="bold")

    # Gate 2: G2 = NAND(A, C) at (25, 21)
    ax.plot([17, 17], [43, 25], color="#38bdf8", lw=2)
    ax.plot([17, 25], [25, 25], color="#38bdf8", lw=2)
    ax.scatter([17], [43], color="#38bdf8", s=30, zorder=5)  # tap point
    ax.plot([10, 25], [17, 17], color="#38bdf8", lw=2)
    g2_out_x, g2_out_y = draw_nand(ax, 25, 21, w=12, h=10)
    ax.text(31, 21, "G2", color="#ffffff", fontsize=9, fontweight="bold", ha="center", va="center")
    ax.text(g2_out_x + 1, g2_out_y - 3, "G2 = (AC)'", color="#93c5fd", fontsize=8.5, fontweight="bold")

    # Wire to Gate 3: Output NAND(G1, G2) at (58, 30)
    ax.plot([g1_out_x, 48, 58], [g1_out_y, g1_out_y, 34], color="#38bdf8", lw=2)
    ax.plot([g2_out_x, 48, 58], [g2_out_y, g2_out_y, 26], color="#38bdf8", lw=2)

    g3_out_x, g3_out_y = draw_nand(ax, 58, 30, w=13, h=12)
    ax.text(64.5, 30, "G3", color="#ffffff", fontsize=9, fontweight="bold", ha="center", va="center")

    # Output line
    ax.plot([g3_out_x, 83], [g3_out_y, g3_out_y], color="#4ade80", lw=2.5)
    ax.text(85, g3_out_y, "Y = A(B + C)", color="#4ade80", fontsize=10.5, fontweight="bold", va="center")
    ax.text(85, g3_out_y - 4, "= AB + AC", color="#94a3b8", fontsize=8.5, va="center")

    # Proof Box
    proof_box = patches.FancyBboxPatch((15, 2), 70, 8, boxstyle="round,pad=0.5", facecolor="#1e293b", edgecolor="#475569", lw=1)
    ax.add_patch(proof_box)
    ax.text(50, 6, "De Morgan Proof: Y = NAND(G1, G2) = ((AB)' · (AC)')' = (AB)'' + (AC)'' = AB + AC = A(B + C)", color="#e2e8f0", fontsize=8.5, ha="center", va="center")

    out_file = OUT_DIR / "nand_universal_impl.png"
    plt.tight_layout()
    plt.savefig(out_file, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"✅ Generated: {out_file}")


def generate_q3_nor_diagram():
    fig, ax = plt.subplots(figsize=(11, 6), dpi=150)
    fig.patch.set_facecolor("#0b1329")
    ax.set_facecolor("#0b1329")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 60)
    ax.axis("off")

    # Header
    ax.text(50, 56, "Q3: UNIVERSAL NOR GATE REALIZATION", color="#38bdf8", fontsize=13, fontweight="bold", ha="center")
    ax.text(50, 52, "Equation: Y = (A + B)C = ((A + B)' + C')' using 3 NOR Gates (G2 as Inverter)", color="#94a3b8", fontsize=9, ha="center")

    # Inputs A, B, C
    ax.text(8, 43, "Input A", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(8, 35, "Input B", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(8, 20, "Input C", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")

    # Gate 1: G1 = NOR(A, B) at (25, 39)
    ax.plot([10, 25], [43, 43], color="#38bdf8", lw=2)
    ax.plot([10, 25], [35, 35], color="#38bdf8", lw=2)
    g1_out_x, g1_out_y = draw_nor(ax, 25, 39, w=12, h=10)
    ax.text(31, 39, "G1", color="#ffffff", fontsize=9, fontweight="bold", ha="center", va="center")
    ax.text(g1_out_x + 1, g1_out_y + 3, "G1 = (A+B)'", color="#93c5fd", fontsize=8.5, fontweight="bold")

    # Gate 2: G2 = NOR(C, C) tied input inverter at (25, 20)
    ax.plot([10, 18], [20, 20], color="#38bdf8", lw=2)
    ax.plot([18, 18], [17, 23], color="#38bdf8", lw=2)
    ax.plot([18, 25], [23, 23], color="#38bdf8", lw=2)
    ax.plot([18, 25], [17, 17], color="#38bdf8", lw=2)
    g2_out_x, g2_out_y = draw_nor(ax, 25, 20, w=12, h=10)
    ax.text(31, 20, "G2", color="#ffffff", fontsize=9, fontweight="bold", ha="center", va="center")
    ax.text(g2_out_x + 1, g2_out_y - 3, "G2 = C' (Inverter)", color="#93c5fd", fontsize=8.5, fontweight="bold")

    # Wire to Gate 3: Output NOR(G1, G2) at (58, 30)
    ax.plot([g1_out_x, 48, 58], [g1_out_y, g1_out_y, 34], color="#38bdf8", lw=2)
    ax.plot([g2_out_x, 48, 58], [g2_out_y, g2_out_y, 26], color="#38bdf8", lw=2)

    g3_out_x, g3_out_y = draw_nor(ax, 58, 30, w=13, h=12)
    ax.text(64.5, 30, "G3", color="#ffffff", fontsize=9, fontweight="bold", ha="center", va="center")

    # Output line
    ax.plot([g3_out_x, 83], [g3_out_y, g3_out_y], color="#4ade80", lw=2.5)
    ax.text(85, g3_out_y, "Y = (A + B)C", color="#4ade80", fontsize=10.5, fontweight="bold", va="center")
    ax.text(85, g3_out_y - 4, "= ((A+B)' + C')'", color="#94a3b8", fontsize=8.5, va="center")

    # Proof Box
    proof_box = patches.FancyBboxPatch((15, 2), 70, 8, boxstyle="round,pad=0.5", facecolor="#1e293b", edgecolor="#475569", lw=1)
    ax.add_patch(proof_box)
    ax.text(50, 6, "De Morgan Proof: Y = NOR(G1, G2) = ((A+B)' + C')' = (A+B)'' · C'' = (A + B)C", color="#e2e8f0", fontsize=8.5, ha="center", va="center")

    out_file = OUT_DIR / "nor_universal_impl.png"
    plt.tight_layout()
    plt.savefig(out_file, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"✅ Generated: {out_file}")


def generate_q4_or_simplified_diagram():
    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=150)
    fig.patch.set_facecolor("#0b1329")
    ax.set_facecolor("#0b1329")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 55)
    ax.axis("off")

    # Header
    ax.text(50, 51, "Q4: BOOLEAN LAW SIMPLIFICATION & CIRCUIT", color="#38bdf8", fontsize=13, fontweight="bold", ha="center")
    ax.text(50, 47, "Expression: Y = A + A'B + AB  →  Simplified: Y = A + B", color="#94a3b8", fontsize=9, ha="center")

    # Left: Proof Card
    proof_box = patches.FancyBboxPatch((5, 12), 44, 31, boxstyle="round,pad=0.8", facecolor="#1e293b", edgecolor="#38bdf8", lw=1.5)
    ax.add_patch(proof_box)
    ax.text(7, 39, "STEP-BY-STEP ALGEBRAIC PROOF:", color="#38bdf8", fontsize=9, fontweight="bold")
    ax.text(7, 34, "1. Y = A + AB + A'B  (Rearrange terms)", color="#cbd5e1", fontsize=8.5)
    ax.text(7, 29, "2.   = A(1 + B) + A'B  (Factor out A)", color="#cbd5e1", fontsize=8.5)
    ax.text(7, 24, "3.   = A(1) + A'B = A + A'B  (Since 1 + B = 1)", color="#cbd5e1", fontsize=8.5)
    ax.text(7, 19, "4.   = (A + A')(A + B)  (Distributive Law)", color="#cbd5e1", fontsize=8.5)
    ax.text(7, 14, "5.   = 1 · (A + B) = A + B  (Since A + A' = 1)", color="#4ade80", fontsize=9, fontweight="bold")

    # Arrow to simplified circuit
    ax.annotate("", xy=(56, 27), xytext=(51, 27), arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=3))

    # Right: Simplified Circuit (Single OR Gate)
    ax.text(58, 33, "Input A", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.text(58, 21, "Input B", color="#e2e8f0", fontsize=10, fontweight="bold", ha="right", va="center")
    ax.plot([60, 68], [33, 33], color="#38bdf8", lw=2)
    ax.plot([60, 68], [21, 21], color="#38bdf8", lw=2)

    or_out_x, or_out_y = draw_or(ax, 68, 27, w=14, h=14)
    ax.text(75, 27, "OR", color="#ffffff", fontsize=10, fontweight="bold", ha="center", va="center")

    ax.plot([or_out_x, 90], [or_out_y, or_out_y], color="#4ade80", lw=2.5)
    ax.text(92, or_out_y, "Y = A + B", color="#4ade80", fontsize=11, fontweight="bold", va="center")

    # Bottom summary
    summary_box = patches.FancyBboxPatch((5, 2), 90, 7, boxstyle="round,pad=0.5", facecolor="#0f172a", edgecolor="#334155", lw=1)
    ax.add_patch(summary_box)
    ax.text(50, 5.5, "Hardware Reduction: 4 Gate Inputs (2 AND, 1 NOT, 1 OR) reduced to a single 2-input OR gate!", color="#fcd34d", fontsize=8.5, fontweight="bold", ha="center", va="center")

    out_file = OUT_DIR / "or_gate_simplified.png"
    plt.tight_layout()
    plt.savefig(out_file, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"✅ Generated: {out_file}")


def main():
    print("🎨 Generating publication-quality educational logic diagrams...")
    generate_q1_and_diagram()
    generate_q2_nand_diagram()
    generate_q3_nor_diagram()
    generate_q4_or_simplified_diagram()
    print("✨ Diagrams successfully generated in assets/generated/")


if __name__ == "__main__":
    main()
