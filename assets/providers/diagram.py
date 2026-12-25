"""
Google Sites Automation - Diagram Asset Provider
================================================
Renders system architecture diagrams, flowcharts, and block diagrams using Matplotlib.
"""

from pathlib import Path
from typing import Dict, Any, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from models.enums import AssetKind, AssetStatus
from models.assets import AssetRequest, AssetResult
from assets.providers.base import AssetProvider


class DiagramProvider(AssetProvider):
    @property
    def name(self) -> str:
        return "DiagramProvider (Architecture & Flowchart Engine)"

    def can_handle(self, kind: AssetKind) -> bool:
        return kind == AssetKind.DIAGRAM

    def resolve(self, request: AssetRequest, output_dir: Path) -> AssetResult:
        spec = request.spec
        nodes = spec.get("nodes", [])
        edges = spec.get("edges", [])
        title = spec.get("title", request.purpose or "System Architecture Diagram")

        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"{request.id}.png"

        try:
            fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
            ax.set_facecolor("#f8fafc")
            fig.patch.set_facecolor("#ffffff")
            ax.set_xlim(0, 100)
            ax.set_ylim(0, 60)
            ax.axis("off")

            # Title
            ax.text(50, 55, title, color="#0f172a", fontsize=13, fontweight="bold", ha="center")

            # Layout nodes horizontally
            n_count = max(len(nodes), 1)
            spacing = 80 / (n_count + 1)
            node_coords = {}

            for idx, node in enumerate(nodes):
                nid = node.get("id", f"N{idx}")
                label = node.get("label", nid)
                cx = 10 + (idx + 1) * spacing
                cy = 28

                box = patches.FancyBboxPatch(
                    (cx - 8, cy - 6),
                    16, 12,
                    boxstyle="round,pad=0.3",
                    facecolor="#3b82f6",
                    edgecolor="#1d4ed8",
                    linewidth=1.8,
                )
                ax.add_patch(box)
                ax.text(cx, cy, label, color="#ffffff", fontsize=10, fontweight="bold", ha="center", va="center")
                node_coords[nid] = (cx, cy)

            # Draw Edges
            for edge in edges:
                if len(edge) >= 2:
                    src, dst = edge[0], edge[1]
                    lbl = edge[2] if len(edge) > 2 else ""
                    if src in node_coords and dst in node_coords:
                        x1, y1 = node_coords[src]
                        x2, y2 = node_coords[dst]
                        # Arrow
                        ax.annotate(
                            "",
                            xy=(x2 - 8.5, y2),
                            xytext=(x1 + 8.5, y1),
                            arrowprops=dict(arrowstyle="-|>", color="#0f172a", lw=2, mutation_scale=15),
                        )
                        if lbl:
                            mid_x = (x1 + x2) / 2
                            ax.text(mid_x, y1 + 3, lbl, color="#475569", fontsize=8, ha="center", fontweight="600")

            fig.tight_layout()
            fig.savefig(out_path, format="png", bbox_inches="tight")
            plt.close(fig)

            return AssetResult(
                id=request.id,
                status=AssetStatus.RESOLVED,
                path=str(out_path.resolve()),
                metadata={
                    "nodes_count": len(nodes),
                    "edges_count": len(edges),
                    "title": title,
                },
            )

        except Exception as e:
            plt.close("all")
            return AssetResult(
                id=request.id,
                status=AssetStatus.FAILED,
                error=f"Diagram generation error: {str(e)}",
            )
