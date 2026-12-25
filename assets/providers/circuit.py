"""
Google Sites Automation - Circuit Asset Provider
================================================
Renders semantic circuit specifications into clean schematic/wiring diagram images.
Provides architectural integration hooks for SPICE engines, Schemdraw, and EDA tools.
"""

from pathlib import Path
from typing import Dict, Any, List, Tuple
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult
from assets.providers.base import AssetProvider


class CircuitProvider(AssetProvider):
    """
    Renders structured circuit representations (components, pins, nets/connections)
    into high-resolution schematic images.

    Architecture Note on External Integrations:
    - Current: Built-in deterministic schematic block renderer (pure Python/Matplotlib).
    - Extensible to:
      * 'schemdraw' for electrical symbol-level schematics (resistors, caps, transistors).
      * 'PySpice' / 'Ngspice' for circuit simulation waveforms.
      * 'Wokwi' / 'KiCad CLI' export pipelines for hardware project bundles.
    """

    @property
    def name(self) -> str:
        return "CircuitProvider (Schematic Block Engine)"

    def can_handle(self, kind: AssetKind) -> bool:
        return kind == AssetKind.CIRCUIT

    def resolve(self, request: AssetRequest, output_dir: Path) -> AssetResult:
        spec = request.spec
        components = spec.get("components", [])
        connections = spec.get("connections", [])
        title = spec.get("title", request.purpose or "Circuit Schematic")

        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"{request.id}.png"

        try:
            fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
            ax.set_facecolor("#0f172a")  # Dark engineering blueprint style
            fig.patch.set_facecolor("#020617")

            ax.set_xlim(0, 100)
            ax.set_ylim(0, 70)
            ax.axis("off")

            # Title & Header
            ax.text(50, 65, title.upper(), color="#38bdf8", fontsize=14, fontweight="bold", ha="center", fontfamily="sans-serif")
            ax.text(50, 61, "SEMANTIC CIRCUIT SCHEMATIC & WIRING INTERFACE", color="#94a3b8", fontsize=9, ha="center", fontfamily="sans-serif")

            # Position components horizontally across canvas
            num_comps = max(len(components), 1)
            comp_positions = {}
            col_width = 80 / (num_comps + 1)

            for i, comp in enumerate(components):
                comp_type = comp.get("type", f"COMP_{i+1}")
                comp_id = comp.get("id", f"C{i+1}")
                center_x = 10 + (i + 1) * col_width
                center_y = 35

                w, h = 18, 22
                box = patches.FancyBboxPatch(
                    (center_x - w/2, center_y - h/2),
                    w, h,
                    boxstyle="round,pad=0.5",
                    facecolor="#1e293b",
                    edgecolor="#38bdf8",
                    linewidth=2,
                )
                ax.add_patch(box)

                # Component Label
                ax.text(center_x, center_y + 6, comp_type, color="#f8fafc", fontsize=11, fontweight="bold", ha="center")
                ax.text(center_x, center_y + 2, f"[{comp_id}]", color="#94a3b8", fontsize=9, ha="center")

                # Track pin attachment coordinates
                comp_positions[comp_type] = (center_x, center_y)
                comp_positions[comp_id] = (center_x, center_y)

            # Draw Connections / Nets
            wire_colors = ["#10b981", "#f59e0b", "#ec4899", "#a855f7", "#06b6d4", "#eab308"]
            for idx, conn in enumerate(connections):
                color = wire_colors[idx % len(wire_colors)]
                if len(conn) >= 2:
                    p1_str, p2_str = str(conn[0]), str(conn[1])
                    comp1 = p1_str.split(".")[0]
                    comp2 = p2_str.split(".")[0]

                    if comp1 in comp_positions and comp2 in comp_positions:
                        x1, y1 = comp_positions[comp1]
                        x2, y2 = comp_positions[comp2]
                        # Route with an arc
                        arc_y = 18 - (idx * 3)
                        ax.plot([x1, x1, x2, x2], [y1 - 11, arc_y, arc_y, y2 - 11], color=color, linewidth=2, linestyle="-")
                        # Connection label
                        mid_x = (x1 + x2) / 2
                        ax.text(mid_x, arc_y + 1, f"{p1_str} ➔ {p2_str}", color=color, fontsize=8, ha="center", backgroundcolor="#0f172a")

            # Border
            rect = patches.Rectangle((2, 2), 96, 66, linewidth=1.5, edgecolor="#334155", facecolor="none", linestyle="--")
            ax.add_patch(rect)

            fig.tight_layout()
            fig.savefig(out_path, format="png", bbox_inches="tight")
            plt.close(fig)

            return AssetResult(
                id=request.id,
                status=AssetStatus.RESOLVED,
                path=str(out_path.resolve()),
                metadata={
                    "components_count": len(components),
                    "connections_count": len(connections),
                    "title": title,
                    "native_spec": spec,
                },
            )

        except Exception as e:
            plt.close("all")
            return AssetResult(
                id=request.id,
                status=AssetStatus.FAILED,
                error=f"Circuit generation error: {str(e)}",
            )
